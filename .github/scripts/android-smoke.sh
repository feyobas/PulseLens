#!/usr/bin/env bash
# Emulator smoke test: install, inject a fake Galaxy Watch ECG, open it, screenshot, check for crashes.
set -x
PKG=com.feyobas.pulselens
OUT=smoke; mkdir -p $OUT
tap_text () {  # tap the first UI element whose text/desc contains $1
  adb shell uiautomator dump /sdcard/ui.xml >/dev/null; adb pull /sdcard/ui.xml $OUT/ui.xml >/dev/null
  python3 - "$1" <<'PY'
import re,sys,subprocess
s=open('smoke/ui.xml',encoding='utf-8').read();key=sys.argv[1]
for m in re.finditer(r'<node [^>]*?(?:text|content-desc)="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',s):
    if key in m.group(1):
        x=(int(m.group(2))+int(m.group(4)))//2;y=(int(m.group(3))+int(m.group(5)))//2
        print('tap',key,x,y);subprocess.run(['adb','shell','input','tap',str(x),str(y)]);sys.exit(0)
print('NOT FOUND',key);sys.exit(1)
PY
}
adb install -r android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c
adb shell am start -W -n $PKG/.MainActivity; sleep 8
adb exec-out screencap -p > $OUT/1-acilis.png
adb shell am force-stop $PKG
# fake watch recording into the app's private storage (same format the watch app sends)
python3 .github/scripts/make_ecg.py /tmp/ecg
adb shell run-as $PKG mkdir -p files/ecg
for f in /tmp/ecg/*; do b=$(basename $f); adb push $f /data/local/tmp/$b; adb shell "cat /data/local/tmp/$b | run-as $PKG sh -c 'cat > files/ecg/$b'"; done
adb shell run-as $PKG ls -l files/ecg
adb shell am start -W -n $PKG/.MainActivity; sleep 10
adb exec-out screencap -p > $OUT/2-saat-listesi.png
OK=1
tap_text "Analiz et" || OK=0
sleep 8
adb exec-out screencap -p > $OUT/3-sonuc.png
adb shell input swipe 540 1600 540 500 300; sleep 2
adb exec-out screencap -p > $OUT/4-sonuc-asagi.png
adb shell uiautomator dump /sdcard/ui.xml >/dev/null; adb pull /sdcard/ui.xml $OUT/ui-sonuc.xml >/dev/null
adb logcat -d > $OUT/logcat.txt
grep -E "FATAL EXCEPTION|AndroidRuntime" $OUT/logcat.txt && OK=0
grep -E "Capacitor/Console" $OUT/logcat.txt | tail -40
grep -iE "Capacitor.*(error|exception)" $OUT/logcat.txt | tail -20
grep -o 'Galaxy Watch EKG[^"]*' $OUT/ui-sonuc.xml | head -3 || OK=0
grep -q 'Galaxy Watch EKG' $OUT/ui-sonuc.xml || OK=0
echo "SMOKE_OK=$OK"
[ "$OK" = 1 ]
