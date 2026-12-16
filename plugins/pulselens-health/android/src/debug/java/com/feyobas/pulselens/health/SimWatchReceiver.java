package com.feyobas.pulselens.health;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.util.Log;
import com.google.android.gms.wearable.Asset;
import com.google.android.gms.wearable.DataMap;
import com.google.android.gms.wearable.PutDataMapRequest;
import java.io.File;
import java.io.FileInputStream;
import org.json.JSONObject;

/**
 * Debug-build test harness for the Galaxy Watch -> phone ECG path (Wear OS Data Layer).
 *
 * A paired watch emulator is not practical in CI (pairing needs the Wear OS companion app and a Google sign-in),
 * so this receiver stands in for Google Play services: it builds the Data Layer request exactly the way the watch
 * app does (MeasureActivity.finishMeasurement: same path, keys, types and float32 little-endian asset), then hands
 * the DataMap to the same phone code that WatchEcgListenerService uses (EcgStore.fromDataMap + onNewEcg).
 * tests/sim/wear_contract_test.py checks that the watch app still uses these keys and types.
 *
 * adb shell am broadcast -f 32 -n com.feyobas.pulselens/com.feyobas.pulselens.health.SimWatchReceiver \
 *     --es file 1765870041000.bin --el start 1765870041000 --ef fs 500 --es device SM-R960
 * (the .bin must be in the app's cache/sim/ folder). Logs "SIM_WATCH_OK <meta>" or "SIM_WATCH_ERR".
 */
public class SimWatchReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        final PendingResult pr = goAsync();
        final String file = new File(String.valueOf(i.getStringExtra("file"))).getName();
        final long start = i.getLongExtra("start", 0L);
        final float fs = i.getFloatExtra("fs", 500f);
        final String device = i.getStringExtra("device") != null ? i.getStringExtra("device") : "Galaxy Watch (sim)";
        new Thread(() -> {
            try {
                File f = new File(new File(c.getCacheDir(), "sim"), file);
                byte[] bytes = new byte[(int) f.length()];
                try (FileInputStream in = new FileInputStream(f)) {
                    int off = 0, r;
                    while (off < bytes.length && (r = in.read(bytes, off, bytes.length - off)) > 0) off += r;
                }
                // --- same as the watch app ---
                PutDataMapRequest req = PutDataMapRequest.create("/pulselens/ecg/" + start);
                req.getDataMap().putAsset("samples", Asset.createFromBytes(bytes));
                req.getDataMap().putLong("start", start);
                req.getDataMap().putFloat("fs", fs);
                req.getDataMap().putString("device", device);
                // --- same as the phone's listener service ---
                DataMap m = req.getDataMap();
                if (!req.getUri().getPath().startsWith("/pulselens/ecg")) throw new IllegalStateException("path " + req.getUri());
                if (m.getAsset("samples") == null) throw new IllegalStateException("no samples asset");
                // On a real phone the asset bytes come from Wearable.getDataClient().getFdForAsset(); here they are the same bytes.
                JSONObject meta = EcgStore.fromDataMap(c, m, bytes);
                PulseLensHealthPlugin.onNewEcg(meta);
                f.delete();
                Log.i("PulseLensSim", "SIM_WATCH_OK " + meta);
            } catch (Throwable t) {
                Log.e("PulseLensSim", "SIM_WATCH_ERR " + t, t);
            } finally {
                pr.finish();
            }
        }).start();
    }
}
