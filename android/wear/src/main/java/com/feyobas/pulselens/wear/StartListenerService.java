package com.feyobas.pulselens.wear;

import android.content.Intent;
import com.google.android.gms.wearable.MessageEvent;
import com.google.android.gms.wearable.WearableListenerService;

/** Phone app asks the watch to open the ECG screen. */
public class StartListenerService extends WearableListenerService {
    @Override
    public void onMessageReceived(MessageEvent e) {
        if ("/pulselens/start".equals(e.getPath())) {
            Intent i = new Intent(this, MeasureActivity.class);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
            try { startActivity(i); } catch (Exception ignored) { }
        }
    }
}
