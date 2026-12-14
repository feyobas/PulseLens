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
                if (nodes.isEmpty()) { call.reject("Bağlı saat bulunamadı"); return; }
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

    @PluginMethod
    public void getHeartRates(PluginCall call) {
        call.reject("Android'de nabız geçmişi bu sürümde desteklenmiyor");
    }
}
