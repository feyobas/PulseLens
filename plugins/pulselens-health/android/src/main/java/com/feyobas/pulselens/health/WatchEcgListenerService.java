package com.feyobas.pulselens.health;

import com.google.android.gms.wearable.DataEvent;
import com.google.android.gms.wearable.DataEventBuffer;
import com.google.android.gms.wearable.DataItem;
import com.google.android.gms.wearable.WearableListenerService;
import java.util.ArrayList;
import java.util.List;
import org.json.JSONObject;

/** Called by Google Play services when the watch app publishes a new ECG recording. */
public class WatchEcgListenerService extends WearableListenerService {
    @Override
    public void onDataChanged(DataEventBuffer events) {
        List<DataItem> items = new ArrayList<>();
        for (DataEvent e : events) {
            if (e.getType() == DataEvent.TYPE_CHANGED && e.getDataItem().getUri().getPath() != null
                    && e.getDataItem().getUri().getPath().startsWith("/pulselens/ecg")) {
                items.add(e.getDataItem().freeze());
            }
        }
        // onDataChanged runs on a background thread, so blocking calls are fine here
        for (DataItem it : items) {
            try {
                JSONObject meta = EcgStore.saveItem(this, it);
                if (meta != null) PulseLensHealthPlugin.onNewEcg(meta);
            } catch (Exception ignored) { }
        }
    }
}
