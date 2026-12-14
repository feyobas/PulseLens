package com.feyobas.pulselens.health;

import android.content.Context;
import android.net.Uri;
import com.google.android.gms.tasks.Tasks;
import com.google.android.gms.wearable.Asset;
import com.google.android.gms.wearable.DataClient;
import com.google.android.gms.wearable.DataItem;
import com.google.android.gms.wearable.DataItemBuffer;
import com.google.android.gms.wearable.DataMap;
import com.google.android.gms.wearable.DataMapItem;
import com.google.android.gms.wearable.Wearable;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import org.json.JSONObject;

/** Stores ECG recordings received from the watch as files: ecg/<id>.bin (float32 LE) + ecg/<id>.json */
final class EcgStore {
    private EcgStore() {}

    static File dir(Context c) {
        File d = new File(c.getFilesDir(), "ecg");
        if (!d.exists()) d.mkdirs();
        return d;
    }

    /** Saves one DataItem (path /pulselens/ecg/<id>). Must run off the main thread. Returns metadata or null. */
    static JSONObject saveItem(Context c, DataItem item) throws Exception {
        DataMap m = DataMapItem.fromDataItem(item).getDataMap();
        Asset asset = m.getAsset("samples");
        if (asset == null) return null;
        String id = String.valueOf(m.getLong("start"));
        DataClient dc = Wearable.getDataClient(c);
        InputStream in = Tasks.await(dc.getFdForAsset(asset)).getInputStream();
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        byte[] buf = new byte[16384];
        int r;
        while ((r = in.read(buf)) > 0) bo.write(buf, 0, r);
        in.close();
        try (FileOutputStream fo = new FileOutputStream(new File(dir(c), id + ".bin"))) { fo.write(SecureBox.encrypt(bo.toByteArray())); }
        JSONObject meta = new JSONObject();
        meta.put("id", id);
        meta.put("start", m.getLong("start"));
        meta.put("fs", m.getFloat("fs", 500f));
        meta.put("n", bo.size() / 4);
        meta.put("leadOff", m.getFloat("leadOff", 0f));
        meta.put("source", m.getString("device", "Galaxy Watch"));
        try (FileOutputStream fo = new FileOutputStream(new File(dir(c), id + ".json"))) { fo.write(SecureBox.encrypt(meta.toString().getBytes(StandardCharsets.UTF_8))); }
        Tasks.await(dc.deleteDataItems(item.getUri()));
        return meta;
    }

    /** Pulls any recordings still waiting in the Data Layer. Must run off the main thread. */
    static int pullPending(Context c) throws Exception {
        DataClient dc = Wearable.getDataClient(c);
        DataItemBuffer items = Tasks.await(dc.getDataItems(Uri.parse("wear://*/pulselens/ecg"), DataClient.FILTER_PREFIX));
        List<DataItem> frozen = new ArrayList<>();
        for (DataItem it : items) frozen.add(it.freeze());
        items.release();
        int n = 0;
        for (DataItem it : frozen) if (saveItem(c, it) != null) n++;
        return n;
    }

    static List<JSONObject> list(Context c) throws Exception {
        List<JSONObject> out = new ArrayList<>();
        File[] fs = dir(c).listFiles((d, name) -> name.endsWith(".json"));
        if (fs == null) return out;
        for (File f : fs) out.add(new JSONObject(read(f)));
        out.sort((a, b) -> Long.compare(b.optLong("start"), a.optLong("start")));
        return out;
    }

    static byte[] samples(Context c, String id) throws Exception {
        File f = new File(dir(c), id.replaceAll("[^0-9]", "") + ".bin");
        try (FileInputStream in = new FileInputStream(f)) {
            byte[] b = new byte[(int) f.length()];
            int off = 0, r;
            while (off < b.length && (r = in.read(b, off, b.length - off)) > 0) off += r;
            return SecureBox.open(b);
        }
    }

    static JSONObject meta(Context c, String id) throws Exception {
        return new JSONObject(read(new File(dir(c), id.replaceAll("[^0-9]", "") + ".json")));
    }

    /** Removes every stored recording (used when the user withdraws consent). */
    static void wipe(Context c) {
        File[] fs = dir(c).listFiles();
        if (fs != null) for (File f : fs) f.delete();
    }

    static boolean delete(Context c, String id) {
        String s = id.replaceAll("[^0-9]", "");
        boolean a = new File(dir(c), s + ".bin").delete();
        boolean b = new File(dir(c), s + ".json").delete();
        return a || b;
    }

    private static String read(File f) throws Exception {
        try (FileInputStream in = new FileInputStream(f)) {
            byte[] b = new byte[(int) f.length()];
            int off = 0, r;
            while (off < b.length && (r = in.read(b, off, b.length - off)) > 0) off += r;
            return new String(SecureBox.open(b), StandardCharsets.UTF_8);
        }
    }
}
