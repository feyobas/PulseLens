package com.feyobas.pulselens.health;

import android.util.Base64;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import androidx.activity.result.ActivityResult;
import com.google.android.gms.tasks.Tasks;
import com.google.android.gms.wearable.Node;
import com.google.android.gms.wearable.Wearable;
import java.nio.charset.StandardCharsets;
import java.util.List;
import org.json.JSONObject;

/** Galaxy Watch ECG bridge. JS: Capacitor.registerPlugin('PulseLensHealth') */
@CapacitorPlugin(name = "PulseLensHealth")
public class PulseLensHealthPlugin extends Plugin {
    private static String L(String tr, String en) { return "tr".equals(java.util.Locale.getDefault().getLanguage()) ? tr : en; }
    private static PulseLensHealthPlugin instance;

    @Override
    public void load() { instance = this; }

    static void onNewEcg(JSONObject meta) {
        PulseLensHealthPlugin p = instance;
        if (p == null) return;
        try { p.notifyListeners("watchEcg", JSObject.fromJSONObject(meta), true); } catch (Exception ignored) { }
    }

    @PluginMethod
    public void isAvailable(PluginCall call) {
        JSObject r = new JSObject();
        r.put("platform", "android");
        r.put("available", true);
        r.put("ecg", true);
        String hc = "unavailable";
        try { hc = HealthConnectBridge.status(getContext()); } catch (Throwable ignored) { }
        r.put("heartRate", "available".equals(hc));
        r.put("healthConnect", hc);
        call.resolve(r);
    }

    @PluginMethod
    public void requestAuthorization(PluginCall call) {
        JSObject r = new JSObject();
        r.put("granted", true); // permissions are asked on the watch
        call.resolve(r);
    }

    /** Lists connected watches that have the PulseLens watch app installed (best effort: all connected nodes). */
    @PluginMethod
    public void getWatches(PluginCall call) {
        new Thread(() -> {
            try {
                List<Node> nodes = Tasks.await(Wearable.getNodeClient(getContext()).getConnectedNodes());
                JSArray arr = new JSArray();
                for (Node n : nodes) {
                    JSObject o = new JSObject();
                    o.put("id", n.getId());
                    o.put("name", n.getDisplayName());
                    arr.put(o);
                }
                JSObject r = new JSObject();
                r.put("watches", arr);
                call.resolve(r);
            } catch (Exception e) { call.reject(e.getMessage()); }
        }).start();
    }

    /** Opens the measurement screen on the watch. */
    @PluginMethod
    public void startWatchMeasurement(PluginCall call) {
        new Thread(() -> {
            try {
                List<Node> nodes = Tasks.await(Wearable.getNodeClient(getContext()).getConnectedNodes());
                if (nodes.isEmpty()) { call.reject(L("Bağlı saat bulunamadı", "No connected watch found")); return; }
                for (Node n : nodes) Tasks.await(Wearable.getMessageClient(getContext()).sendMessage(n.getId(), "/pulselens/start", "ecg".getBytes(StandardCharsets.UTF_8)));
                JSObject r = new JSObject();
                r.put("sent", nodes.size());
                call.resolve(r);
            } catch (Exception e) { call.reject(e.getMessage()); }
        }).start();
    }

    @PluginMethod
    public void listEcgs(PluginCall call) {
        new Thread(() -> {
            try {
                try { EcgStore.pullPending(getContext()); } catch (Exception ignored) { }
                JSArray arr = new JSArray();
                for (JSONObject o : EcgStore.list(getContext())) arr.put(o);
                JSObject r = new JSObject();
                r.put("ecgs", arr);
                call.resolve(r);
            } catch (Exception e) { call.reject(e.getMessage()); }
        }).start();
    }

    @PluginMethod
    public void getEcg(PluginCall call) {
        String id = call.getString("id");
        if (id == null) { call.reject("id gerekli"); return; }
        new Thread(() -> {
            try {
                JSObject r = JSObject.fromJSONObject(EcgStore.meta(getContext(), id));
                r.put("samples", Base64.encodeToString(EcgStore.samples(getContext(), id), Base64.NO_WRAP));
                r.put("format", "float32le");
                call.resolve(r);
            } catch (Exception e) { call.reject(e.getMessage()); }
        }).start();
    }

    @PluginMethod
    public void deleteEcg(PluginCall call) {
        String id = call.getString("id");
        JSObject r = new JSObject();
        r.put("deleted", id != null && EcgStore.delete(getContext(), id));
        call.resolve(r);
    }

    // ---- encrypted app state (profile, consent, history) ----
    private java.io.File stateFile() { return new java.io.File(getContext().getFilesDir(), "state.enc"); }

    @PluginMethod
    public void secureLoad(PluginCall call) {
        new Thread(() -> {
            try {
                java.io.File f = stateFile();
                JSObject r = new JSObject();
                if (!f.exists()) { r.put("exists", false); call.resolve(r); return; }
                byte[] b = readAll(f);
                r.put("exists", true);
                r.put("data", new String(SecureBox.decrypt(b), StandardCharsets.UTF_8));
                call.resolve(r);
            } catch (Exception e) { call.reject(L("Şifreli veri okunamadı: ", "Could not read encrypted data: ") + e.getMessage()); }
        }).start();
    }

    @PluginMethod
    public void secureSave(PluginCall call) {
        String data = call.getString("data");
        if (data == null) { call.reject("data gerekli"); return; }
        new Thread(() -> {
            try {
                java.io.File tmp = new java.io.File(getContext().getFilesDir(), "state.enc.tmp");
                try (java.io.FileOutputStream fo = new java.io.FileOutputStream(tmp)) { fo.write(SecureBox.encrypt(data.getBytes(StandardCharsets.UTF_8))); }
                if (!tmp.renameTo(stateFile())) { stateFile().delete(); tmp.renameTo(stateFile()); }
                call.resolve();
            } catch (Exception e) { call.reject(e.getMessage()); }
        }).start();
    }

    private static byte[] readAll(java.io.File f) throws Exception {
        try (java.io.FileInputStream in = new java.io.FileInputStream(f)) {
            byte[] b = new byte[(int) f.length()];
            int off = 0, r;
            while (off < b.length && (r = in.read(b, off, b.length - off)) > 0) off += r;
            return b;
        }
    }

    /** Deletes all personal data kept by the app on this device. */
    @PluginMethod
    public void secureWipe(PluginCall call) {
        stateFile().delete();
        EcgStore.wipe(getContext());
        call.resolve();
    }

    // ---- passive heart rate / resting HR / HRV from Health Connect (Samsung Health syncs Galaxy Watch data there) ----
    private void hcResolve(PluginCall call, JSONObject o, String err) {
        if (err != null) { call.reject(err); return; }
        try { call.resolve(JSObject.fromJSONObject(o)); } catch (Exception e) { call.reject(e.getMessage()); }
    }

    @PluginMethod
    public void passiveStatus(PluginCall call) {
        String st;
        try { st = HealthConnectBridge.status(getContext()); } catch (Throwable t) { st = "unavailable"; }
        if (!"available".equals(st)) { JSObject r = new JSObject(); r.put("status", st); call.resolve(r); return; }
        final String s0 = st;
        HealthConnectBridge.granted(getContext(), (o, err) -> {
            if (err != null) { call.reject(err); return; }
            try { o.put("status", s0); } catch (Exception ignored) { }
            hcResolve(call, o, null);
        });
    }

    @PluginMethod
    public void requestPassive(PluginCall call) {
        String st;
        try { st = HealthConnectBridge.status(getContext()); } catch (Throwable t) { st = "unavailable"; }
        if (!"available".equals(st)) {
            if ("update_required".equals(st)) {
                try {
                    android.content.Intent i = new android.content.Intent(android.content.Intent.ACTION_VIEW, android.net.Uri.parse("market://details?id=com.google.android.apps.healthdata"));
                    i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
                    getContext().startActivity(i);
                } catch (Exception ignored) { }
            }
            call.reject("update_required".equals(st) ? L("Health Connect güncellenmeli", "Health Connect needs an update") : L("Bu telefonda Health Connect yok", "Health Connect is not available on this phone"));
            return;
        }
        startActivityForResult(call, HealthConnectBridge.permissionIntent(getContext()), "passivePermResult");
    }

    @ActivityCallback
    private void passivePermResult(PluginCall call, ActivityResult result) {
        if (call == null) return;
        JSObject r = new JSObject();
        int n = 0;
        try { n = HealthConnectBridge.grantedFromResult(result.getResultCode(), result.getData()); } catch (Throwable ignored) { }
        r.put("granted", n > 0);
        r.put("count", n);
        call.resolve(r);
    }

    @PluginMethod
    public void getPassive(PluginCall call) {
        long since = call.getDouble("since") != null ? call.getDouble("since").longValue() : System.currentTimeMillis() - 30L * 86400000L;
        try {
            if (!"available".equals(HealthConnectBridge.status(getContext()))) { call.reject(L("Bu telefonda Health Connect yok", "Health Connect is not available on this phone")); return; }
        } catch (Throwable t) { call.reject(t.getMessage()); return; }
        HealthConnectBridge.read(getContext(), since, (o, err) -> hcResolve(call, o, err));
    }

    /** Same shape as iOS: t (ms), hr, motion (0 = unknown). */
    @PluginMethod
    public void getHeartRates(PluginCall call) { getPassive(call); }
}
