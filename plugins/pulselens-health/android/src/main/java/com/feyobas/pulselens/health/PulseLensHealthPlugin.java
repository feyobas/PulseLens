package com.feyobas.pulselens.health;

import android.util.Base64;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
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
        r.put("heartRate", false);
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

    @PluginMethod
    public void getHeartRates(PluginCall call) {
        call.reject(L("Android'de nabız geçmişi bu sürümde desteklenmiyor", "Heart-rate history is not supported on Android in this version"));
    }
}
