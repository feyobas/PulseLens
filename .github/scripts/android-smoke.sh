#!/usr/bin/env bash
# Emulator test: install, inject a fake Galaxy Watch ECG, open it in the app via DevTools, screenshot.
set -x
set -o pipefail
PKG=com.feyobas.pulselens
OUT=smoke; mkdir -p $OUT
pip install -q websocket-client
adb install -r android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c
adb shell am start -W -n $PKG/.MainActivity; sleep 8
adb exec-out screencap -p > $OUT/1-acilis.png
adb shell am force-stop $PKG
python3 .github/scripts/make_ecg.py /tmp/ecg
adb shell run-as $PKG mkdir -p files/ecg
for f in /tmp/ecg/*; do b=$(basename $f); adb push $f /data/local/tmp/$b; adb shell "cat /data/local/tmp/$b | run-as $PKG sh -c 'cat > files/ecg/$b'"; done
adb shell run-as $PKG ls -l files/ecg
adb shell am start -W -n $PKG/.MainActivity; sleep 6
PID=$(adb shell pidof $PKG | tr -d '\r'); adb forward tcp:9222 localabstract:webview_devtools_remote_$PID
OK=1
python3 .github/scripts/cdp.py list | tee $OUT/sonuc.txt || OK=0
adb exec-out screencap -p > $OUT/2-saat-listesi.png
python3 .github/scripts/cdp.py open | tee -a $OUT/sonuc.txt || OK=0
sleep 2; adb exec-out screencap -p > $OUT/3-sonuc.png
adb shell input swipe 540 1700 540 600 300; sleep 2; adb exec-out screencap -p > $OUT/4-sonuc-asagi.png
adb shell input swipe 540 1700 540 600 300; sleep 2; adb exec-out screencap -p > $OUT/5-sonuc-asagi2.png
adb shell run-as $PKG ls -l files/ | tee -a $OUT/sonuc.txt
if adb shell run-as $PKG cat files/state.enc | grep -a -q "pulselens.consent"; then echo "DUZ METIN BULUNDU" | tee -a $OUT/sonuc.txt; OK=0; else echo "state.enc sifreli (duz metin yok)" | tee -a $OUT/sonuc.txt; fi
adb logcat -d > $OUT/logcat.txt
grep -E "FATAL EXCEPTION" -A15 $OUT/logcat.txt && OK=0
grep -E "Capacitor/Console" $OUT/logcat.txt | tail -30 | tee -a $OUT/sonuc.txt
echo "SMOKE_OK=$OK" | tee -a $OUT/sonuc.txt
[ "$OK" = 1 ]
