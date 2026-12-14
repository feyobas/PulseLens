package com.feyobas.pulselens.wear;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import com.google.android.gms.wearable.Asset;
import com.google.android.gms.wearable.PutDataMapRequest;
import com.google.android.gms.wearable.PutDataRequest;
import com.google.android.gms.wearable.Wearable;
import com.samsung.android.service.health.tracking.ConnectionListener;
import com.samsung.android.service.health.tracking.HealthTracker;
import com.samsung.android.service.health.tracking.HealthTrackerException;
import com.samsung.android.service.health.tracking.HealthTrackingService;
import com.samsung.android.service.health.tracking.data.DataPoint;
import com.samsung.android.service.health.tracking.data.HealthTrackerType;
import com.samsung.android.service.health.tracking.data.ValueKey;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayList;
import java.util.List;

/** 30-second single-lead ECG on Galaxy Watch4+ (500 Hz), sent to the phone app. */
public class MeasureActivity extends Activity implements ConnectionListener {
    private static final int FS = 500, SECONDS = 30, TARGET = FS * SECONDS;
    private static final String PERM_NEW = "com.samsung.android.hardware.sensormanager.permission.READ_ADDITIONAL_HEALTH_DATA";
    private static final int RED = Color.rgb(255, 90, 108);

    private final Handler ui = new Handler(Looper.getMainLooper());
    private HealthTrackingService service;
    private HealthTracker tracker;
    private TextView title, info;
    private Button button;
    private float[] samples = new float[TARGET];
    private int count = 0, offRun = 0;
    private long startMs = 0;
    private boolean running = false;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(24, 24, 24, 24);
        root.setBackgroundColor(Color.rgb(11, 15, 20));
        title = text(20, true);
        title.setText("PulseLens EKG");
        title.setTextColor(RED);
        info = text(14, false);
        info.setText("Kolunu masaya daya, saatin üst tuşuna parmağını hafifçe koy.");
        button = new Button(this);
        button.setText("Ölç");
        button.setAllCaps(false);
        button.setOnClickListener(v -> startMeasurement());
        root.addView(title);
        root.addView(info);
        root.addView(button);
        setContentView(root);
    }

    private TextView text(int sp, boolean bold) {
        TextView t = new TextView(this);
        t.setTextSize(sp);
        t.setTextColor(Color.WHITE);
        t.setGravity(Gravity.CENTER);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setPadding(0, 6, 0, 6);
        return t;
    }

    private String[] neededPermissions() {
        List<String> p = new ArrayList<>();
        if (Build.VERSION.SDK_INT >= 36) p.add(PERM_NEW); else p.add(Manifest.permission.BODY_SENSORS);
        List<String> missing = new ArrayList<>();
        for (String s : p) if (checkSelfPermission(s) != PackageManager.PERMISSION_GRANTED) missing.add(s);
        return missing.toArray(new String[0]);
    }

    private void startMeasurement() {
        if (running) return;
        String[] miss = neededPermissions();
        if (miss.length > 0) { requestPermissions(miss, 1); return; }
        info.setText("Sensöre bağlanılıyor…");
        button.setEnabled(false);
        service = new HealthTrackingService(this, getApplicationContext());
        service.connectService();
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] res) {
        super.onRequestPermissionsResult(code, perms, res);
        if (neededPermissions().length == 0) startMeasurement();
        else info.setText("Sensör izni gerekli. Ayarlar > Uygulamalar > PulseLens EKG > İzinler.");
    }

    @Override
    public void onConnectionSuccess() {
        try {
            tracker = service.getHealthTracker(HealthTrackerType.ECG_ON_DEMAND);
            count = 0; offRun = 0; startMs = 0; running = true;
            tracker.setEventListener(listener);
            ui.post(() -> info.setText("Parmağını üst tuşa koy ve 30 saniye kıpırdama."));
        } catch (Exception e) {
            fail("EKG başlatılamadı: " + e.getMessage());
        }
    }

    @Override
    public void onConnectionEnded() { }

    @Override
    public void onConnectionFailed(HealthTrackerException e) {
        if (e.hasResolution()) { e.resolve(this); }
        fail("Health Platform bağlantısı kurulamadı (kod " + e.getErrorCode() + "). Galaxy Watch4 veya üstü gerekir.");
    }

    private final HealthTracker.TrackerEventListener listener = new HealthTracker.TrackerEventListener() {
        @Override
        public void onDataReceived(List<DataPoint> list) {
            if (!running) return;
            for (DataPoint dp : list) {
                Integer lead = dp.getValue(ValueKey.EcgSet.LEAD_OFF);
                Float mv = dp.getValue(ValueKey.EcgSet.ECG_MV);
                if (lead == null || mv == null) continue;
                if (lead != 0) { // finger not on the key
                    offRun++;
                    if (count > 0 && offRun > FS) { count = 0; startMs = 0; } // lifted for > 1 s: restart
                    continue;
                }
                offRun = 0;
                if (count == 0) startMs = System.currentTimeMillis();
                if (count < TARGET) samples[count++] = mv;
            }
            final int c = count;
            ui.post(() -> {
                if (!running) return;
                if (c == 0) info.setText("Parmağını üst tuşa koy…");
                else info.setText("Ölçülüyor… " + Math.max(0, SECONDS - c / FS) + " sn");
            });
            if (count >= TARGET) ui.post(MeasureActivity.this::finishMeasurement);
        }

        @Override
        public void onFlushCompleted() { }

        @Override
        public void onError(HealthTracker.TrackerError error) {
            String n = String.valueOf(error);
            if (n.contains("POLICY")) fail("Samsung izni yok: Health Platform geliştirici modunu aç (README).");
            else if (n.contains("PERMISSION")) fail("Sensör izni reddedildi.");
            else fail("Sensör hatası: " + n);
        }
    };

    private void stopTracker() {
        running = false;
        try { if (tracker != null) tracker.unsetEventListener(); } catch (Exception ignored) { }
        try { if (service != null) service.disconnectService(); } catch (Exception ignored) { }
        tracker = null; service = null;
    }

    private void finishMeasurement() {
        if (!running) return;
        stopTracker();
        info.setText("Telefona gönderiliyor…");
        ByteBuffer bb = ByteBuffer.allocate(TARGET * 4).order(ByteOrder.LITTLE_ENDIAN);
        for (int i = 0; i < TARGET; i++) bb.putFloat(samples[i]);
        PutDataMapRequest req = PutDataMapRequest.create("/pulselens/ecg/" + startMs);
        req.getDataMap().putAsset("samples", Asset.createFromBytes(bb.array()));
        req.getDataMap().putLong("start", startMs);
        req.getDataMap().putFloat("fs", FS);
        req.getDataMap().putString("device", Build.MODEL);
        PutDataRequest pr = req.asPutDataRequest().setUrgent();
        Wearable.getDataClient(this).putDataItem(pr)
            .addOnSuccessListener(x -> { info.setText("Gönderildi ✓ Sonuç telefondaki PulseLens'te."); button.setEnabled(true); button.setText("Tekrar ölç"); })
            .addOnFailureListener(e -> { info.setText("Gönderilemedi: " + e.getMessage()); button.setEnabled(true); });
    }

    private void fail(String msg) {
        stopTracker();
        ui.post(() -> { info.setText(msg); button.setEnabled(true); });
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (running) { stopTracker(); info.setText("Ölçüm durduruldu."); button.setEnabled(true); }
    }
}
