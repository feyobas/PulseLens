#!/usr/bin/env python3
"""Contract between the Galaxy Watch app and the phone (Wear OS Data Layer), checked from the sources.

The watch module needs the Samsung Health Sensor SDK, which is not in the repository, so CI cannot build it.
The Android emulator test delivers watch payloads through a debug-only harness (SimWatchReceiver) that copies
the watch's request. This test fails if the watch app, the harness and the phone ever disagree on the path,
the DataMap keys, their types, the sample encoding or the sampling rate.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = 'com/feyobas/pulselens'
WATCH = f'android/wear/src/main/java/{J}/wear/MeasureActivity.java'
HARNESS = f'plugins/pulselens-health/android/src/debug/java/{J}/health/SimWatchReceiver.java'
STORE = f'plugins/pulselens-health/android/src/main/java/{J}/health/EcgStore.java'
LISTENER = f'plugins/pulselens-health/android/src/main/java/{J}/health/WatchEcgListenerService.java'
MANIFEST = 'plugins/pulselens-health/android/src/main/AndroidManifest.xml'
src = {k: open(os.path.join(ROOT, k), encoding='utf-8').read() for k in (WATCH, HARNESS, STORE, LISTENER, MANIFEST)}
fails = []


def need(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


def puts(text):
    return {k: t for t, k in re.findall(r'\.put(Asset|Long|Float|String|Int|Double)\("(\w+)"', text)}


def gets(text):
    return {k: t for t, k in re.findall(r'm\.get(Asset|Long|Float|String|Int|Double)\("(\w+)"', text)}


w, h = puts(src[WATCH]), puts(src[HARNESS])
p = gets(src[STORE])
need(w == {'samples': 'Asset', 'start': 'Long', 'fs': 'Float', 'device': 'String'} or set(w) >= {'samples', 'start', 'fs'},
     f'watch app puts the expected keys: {w}')
need(w == h, f'test harness puts exactly what the watch puts: watch {w} harness {h}')
for k, t in w.items():
    need(p.get(k) == t, f'phone reads "{k}" as {t} (reads {p.get(k)})')
need('ByteOrder.LITTLE_ENDIAN' in src[WATCH] and 'putFloat(samples[i])' in src[WATCH], 'watch encodes samples as float32 little-endian')
need('Float32Array' in open(os.path.join(ROOT, 'www/index.html'), encoding='utf-8').read(), 'web app decodes float32 (b64f32)')
m = re.search(r'FS\s*=\s*(\d+)\s*,\s*SECONDS\s*=\s*(\d+)', src[WATCH])
need(bool(m) and m.group(1) == '500', f'watch samples at 500 Hz ({m and m.group(1)})')
for name, text in (('watch', src[WATCH]), ('harness', src[HARNESS])):
    need('PutDataMapRequest.create("/pulselens/ecg/"' in text, f'{name} publishes under /pulselens/ecg/<start>')
need('startsWith("/pulselens/ecg")' in src[LISTENER], 'phone listener accepts /pulselens/ecg paths')
need('android:pathPrefix="/pulselens/ecg"' in src[MANIFEST], 'phone manifest subscribes to /pulselens/ecg')
need('EcgStore.saveItem' in src[LISTENER] and 'fromDataMap(c, m,' in src[STORE] and 'EcgStore.fromDataMap' in src[HARNESS],
     'listener and harness share the same decode path (EcgStore.fromDataMap)')
print(f'\n{len(fails)} problems')
sys.exit(1 if fails else 0)
