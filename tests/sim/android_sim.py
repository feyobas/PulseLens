#!/usr/bin/env python3
"""Android emulator simulation test (runs inside reactivecircus/android-emulator-runner).

  1. Health Connect: a test helper app writes 14 days of heart rate, resting heart rate and HRV (RMSSD).
  2. PulseLens: walk through onboarding, tap "Allow" on the all-day card, accept the real Health Connect
     permission screen with UI Automator, and check that the card fills and the personal normal builds.
  3. Galaxy Watch ECGs reach the phone through the Data Layer stand-in (debug-only SimWatchReceiver):
     while the app is open (live event) and while it is closed (picked up on next launch).
     Clean, right-wrist inverted and loose-strap recordings; the clean one must use the personal normal.
  4. Stored recordings are encrypted on disk.

  python3 tests/sim/android_sim.py OUTDIR APP_APK SEED_APK
"""
import json, os, re, subprocess, sys, time, urllib.request, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watchsim
import websocket

OUT, APP_APK, SEED_APK = sys.argv[1], sys.argv[2], sys.argv[3]
PKG, SEED = 'com.feyobas.pulselens', 'com.feyobas.pulselens.hcseed'
os.makedirs(OUT, exist_ok=True)
SIM = os.path.join(OUT, 'recordings')
MAN = {c['name']: c for c in watchsim.build(SIM)}
results, failed = [], []


def check(name, ok, **info):
    results.append({'test': name, 'ok': bool(ok), **info})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(info, ensure_ascii=False, default=str) if info else ''), flush=True)
    if not ok:
        failed.append(name)


def adb(*a, check_rc=False, timeout=120):
    r = subprocess.run(['adb', *a], capture_output=True, text=True, timeout=timeout)
    if check_rc and r.returncode:
        raise SystemExit(f'adb {a} failed: {r.stdout} {r.stderr}')
    return (r.stdout or '') + (r.stderr or '')


def sh(cmd):
    return adb('shell', cmd)


def shot(name):
    with open(f'{OUT}/{name}.png', 'wb') as f:
        f.write(subprocess.run(['adb', 'exec-out', 'screencap', '-p'], capture_output=True).stdout)


def logcat_wait(pattern, sec=90):
    t0 = time.time()
    while time.time() - t0 < sec:
        out = adb('logcat', '-d', '-s', 'PulseLensSim:*')
        m = re.search(pattern, out)
        if m:
            return m.group(0)
        time.sleep(1)
    return None


# ---------------------------------------------------------------- WebView over DevTools
class Page:
    def __init__(self):
        self.ws, self.n = None, 0

    def connect(self):
        pid = ''
        for _ in range(30):
            pid = sh(f'pidof {PKG}').strip()
            if pid:
                break
            time.sleep(1)
        adb('forward', '--remove-all')
        adb('forward', 'tcp:9222', f'localabstract:webview_devtools_remote_{pid}')
        for _ in range(40):
            try:
                tabs = json.load(urllib.request.urlopen('http://127.0.0.1:9222/json', timeout=3))
                url = next(t['webSocketDebuggerUrl'] for t in tabs if t.get('type') == 'page' and 'webSocketDebuggerUrl' in t)
                self.ws = websocket.create_connection(url, timeout=30, suppress_origin=True)
                self.wait('window.__pulselens && document.readyState === "complete"', 30)
                return
            except Exception:
                time.sleep(1)
        raise SystemExit('WebView not found')

    def ev(self, expr):
        self.n += 1
        self.ws.send(json.dumps({'id': self.n, 'method': 'Runtime.evaluate', 'params': {'expression': expr, 'returnByValue': True, 'awaitPromise': True}}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.n:
                return r.get('result', {}).get('result', {}).get('value')

    def wait(self, expr, sec=30):
        t0 = time.time()
        while time.time() - t0 < sec:
            try:
                v = self.ev(f'(()=>{{try{{return {expr}}}catch(e){{return null}}}})()')
            except Exception:
                v = None
            if v:
                return v
            time.sleep(0.5)
        return None


RES = """(()=>{const P=window.__pulselens,r=P&&P.S.res,warn=!!document.querySelector('#result .card.warn'),err=(document.querySelector('#err')||{}).textContent||'';
 if(r&&!r.bad)return JSON.stringify({state:'accepted',name:r.name,fs:r.fs,inv:!!r.inv,hr:r.m.hr,rmssd:r.m.rmssd,personal:!!(r.ml&&r.ml.personal),nHist:r.ml?r.ml.nHist:null});
 if(r&&r.bad)return JSON.stringify({state:'rejected',why:r.sqi.why});
 if(warn)return JSON.stringify({state:'rejected',why:[...document.querySelectorAll('#result .card.warn li')].map(l=>l.textContent)});
 if(err)return JSON.stringify({state:'error',err});return null})()"""
CLEAR = """(()=>{const P=window.__pulselens;P.S.res=null;P.S.watch=null;document.querySelector('#result').innerHTML='';const e=document.querySelector('#err');e.textContent='';e.style.display='none';return 1})()"""
PASS = """(()=>{const P=window.__pulselens.passState(),b=window.__pulselens.baseLoad(),c=document.querySelector('#passCard');
 return JSON.stringify({kind:P&&P.kind,src:P&&P.src,today:P&&P.today,rest:P&&P.rest,hrv:P&&P.hrv,baseline:Object.fromEntries(Object.entries(b).map(([k,v])=>[k,v.length])),
 cardShown:!!c&&!c.hidden,cardText:c?c.innerText.slice(0,300):''})})()"""


def judge(case, r, prefix):
    e, name = case['expect'], prefix + case['name']
    if not r:
        return check(name, False, why='no result in 40 s')
    r = json.loads(r)
    if e['accept'] is True:
        ok = r['state'] == 'accepted' and e['hr'][0] <= r['hr'] <= e['hr'][1] and r['inv'] == e['inv'] \
            and abs(r['rmssd'] - e['rmssd']) <= max(4, 0.15 * e['rmssd']) and r['fs'] == case['fs']
        check(name, ok, expect=e, got=r)
    else:
        check(name, r['state'] == 'rejected', expect='rejected by quality check', got=r)
    return r


# ---------------------------------------------------------------- Health Connect permission screen
def ui_nodes():
    sh('uiautomator dump /sdcard/ui.xml')
    xml = adb('exec-out', 'cat', '/sdcard/ui.xml')
    xml = xml[xml.find('<?xml'):] if '<?xml' in xml else xml
    try:
        root = ET.fromstring(xml[:xml.rfind('>') + 1])
    except ET.ParseError:
        return [], ''
    nodes = []
    for n in root.iter('node'):
        b = re.findall(r'\d+', n.get('bounds', ''))
        if len(b) == 4:
            nodes.append({'text': (n.get('text') or n.get('content-desc') or '').strip(), 'pkg': n.get('package', ''),
                          'enabled': n.get('enabled') == 'true', 'checked': n.get('checked') == 'true',
                          'x': (int(b[0]) + int(b[2])) // 2, 'y': (int(b[1]) + int(b[3])) // 2})
    return nodes, xml


def accept_hc_permissions():
    """Taps through Health Connect's own screens. Returns (granted, log of what was seen)."""
    seen, tapped_all = [], False
    for rnd in range(14):
        time.sleep(2)
        nodes, _ = ui_nodes()
        pkgs = {n['pkg'] for n in nodes}
        texts = [n['text'] for n in nodes if n['text']]
        seen.append({'round': rnd, 'packages': sorted(pkgs), 'texts': texts[:25]})
        if rnd == 0:
            shot('3-health-connect-izin-ekrani')
        if not any('health' in p for p in pkgs):
            return rnd > 0, seen          # back in PulseLens
        def tap(rx, need_enabled=True):
            for n in nodes:
                if re.fullmatch(rx, n['text'], re.I) and (n['enabled'] or not need_enabled):
                    sh(f'input tap {n["x"]} {n["y"]}')
                    return n['text']
            return None
        if not tapped_all and tap(r'Allow all|Tümüne izin ver'):
            tapped_all = True
            continue
        if tapped_all and tap(r'Allow|İzin ver'):
            continue
        if tap(r'Get started|Continue|Next|Got it|OK|Başlayın|Devam'):
            continue
        sh('input swipe 540 1600 540 700 300')   # long lists: scroll to reveal the buttons
    return False, seen


def granted_read_perms():
    d = sh(f'dumpsys package {PKG}')
    return {p: bool(re.search(re.escape(p) + r'.*granted=true', d)) for p in
            ('android.permission.health.READ_HEART_RATE', 'android.permission.health.READ_RESTING_HEART_RATE', 'android.permission.health.READ_HEART_RATE_VARIABILITY')}


def push_to_cache(local, name):
    adb('push', local, f'/data/local/tmp/{name}')
    sh(f"cat /data/local/tmp/{name} | run-as {PKG} sh -c 'mkdir -p cache/sim && cat > cache/sim/{name}'")


def send_watch_ecg(case, start=None, stopped=False):
    start = start or int(case['id'])
    name = f'{start}.bin'
    push_to_cache(os.path.join(SIM, case['file']), name)
    adb('logcat', '-c')
    out = sh(f'am broadcast {"-f 32 " if stopped else ""}-n {PKG}/com.feyobas.pulselens.health.SimWatchReceiver '
             f'--es file {name} --el start {start} --ef fs {case["fs"]} --es device SM-R960-sim')
    ok = logcat_wait(r'SIM_WATCH_(OK|ERR).*', 30)
    return start, out, ok


def main():
    adb('install', '-r', APP_APK, check_rc=True)
    adb('install', '-r', SEED_APK, check_rc=True)
    print(sh('getprop ro.build.version.sdk'), sh('pm list packages | grep -i health'), sh('date'))

    # ---- 1. seed Health Connect
    for p in ('WRITE_HEART_RATE', 'WRITE_RESTING_HEART_RATE', 'WRITE_HEART_RATE_VARIABILITY'):
        print(p, sh(f'pm grant {SEED} android.permission.health.{p}').strip() or 'granted')
    adb('logcat', '-c')
    sh(f'am start -W -n {SEED}/.SeedActivity --ei days 14 --ef rest {watchsim.PASSIVE["rest"]} --ef rmssd {watchsim.PASSIVE["rmssd"]} '
       f'--ef hrSed {watchsim.PASSIVE["hr_sed"]} --ef hrAct {watchsim.PASSIVE["hr_act"]}')
    seed = logcat_wait(r'HCSEED_(OK|ERR).*', 120)
    check('health_connect/test_records_written', bool(seed) and 'HCSEED_OK' in seed, log=seed)

    # ---- 2. PulseLens onboarding and the all-day card
    sh(f'am start -W -n {PKG}/.MainActivity')
    time.sleep(6)
    shot('1-acilis')
    pg = Page()
    pg.connect()
    pg.ev("""(()=>{const q=s=>document.querySelector(s);q('[data-go="2"]').click();q('#rz').click();q('#rzOk').click();q('#pBy').value='1995';q('[data-k=sex] [data-v=m]').click();q('#pSkip').click();if(q('#adSheet')&&q('#adSheet').classList.contains('on'))q('#adOff').click();return 1})()""")
    ask = pg.wait("document.querySelector('#pAsk')&&!document.querySelector('#passCard').hidden", 30)
    check('all_day_card/asks_for_health_connect_permission', bool(ask), card=pg.ev("(document.querySelector('#passCard')||{}).innerText"))
    shot('2-gun-boyu-izin-karti')
    pg.ev("document.querySelector('#pAsk').click()")
    ok_ui, seen = accept_hc_permissions()
    perms = granted_read_perms()
    check('health_connect/permission_screen_accepted_by_ui', ok_ui and all(perms.values()), granted=perms)
    json.dump(seen, open(f'{OUT}/health-connect-screens.json', 'w'), indent=1, ensure_ascii=False)
    if not all(perms.values()):          # fall back so the rest of the flow is still tested
        for p in perms:
            sh(f'pm grant {PKG} {p}')
        perms = granted_read_perms()
        print('permissions granted with pm grant instead:', perms)
    pg.connect()
    pg.ev('window.__pulselens.passiveSync(true).then(()=>1)')
    print('native bridge:', pg.ev("""(async()=>{const C=Capacitor,N='PulseLensHealth';let st=null,d=null,err=null;
      try{st=await C.nativePromise(N,'passiveStatus',{});d=await C.nativePromise(N,'getPassive',{since:Date.now()-30*864e5})}catch(e){err=String(e.message||e)}
      return JSON.stringify({st,err,counts:d&&{hr:d.t.length,rest:d.rest.length,hrv:d.hrv.length,kind:d.hrvKind}})})()"""), flush=True)
    filled = pg.wait("(()=>{const P=window.__pulselens.passState();return P&&P.rest&&P.rest.v!=null})()", 40)
    p = json.loads(pg.ev(PASS))
    shot('4-gun-boyu-karti')
    mu = watchsim.PASSIVE
    check('all_day_card/filled_from_health_connect', bool(filled) and p['cardShown'] and p['rest']['v'] is not None and p['hrv']['v'] is not None and p['today'] is not None,
          rest_today=p['rest'] and p['rest']['v'], hrv_today=p['hrv'] and p['hrv']['v'], today=p['today'], src=p['src'], text=p['cardText'])
    check('all_day_card/personal_normal', bool(p['rest']) and p['rest']['typ'] is not None and abs(p['rest']['typ'] - mu['rest']) <= 2
          and p['hrv']['typ'] is not None and abs(p['hrv']['typ'] - mu['rmssd']) <= 4 and p['kind'] == 'rmssd',
          rest_typ=p['rest'] and p['rest']['typ'], hrv_typ=p['hrv'] and p['hrv']['typ'], kind=p['kind'])
    check('all_day_card/calibration_baseline', p['baseline'].get('passive-hr-rest', 0) >= 20, baseline=p['baseline'])

    # ---- 3. Galaxy Watch ECG while the app is open
    for i, name in enumerate(('galaxy_rest_70', 'galaxy_right_wrist_inverted', 'galaxy_loose_strap')):
        c = MAN[name]
        pg.ev(CLEAR)
        start, out, log = send_watch_ecg(c)
        check(f'watch_link/delivered/{name}', bool(log) and 'SIM_WATCH_OK' in log, broadcast=out.strip()[-120:], log=log)
        r = judge(c, pg.wait(RES, 40), 'watch_link/live/')
        shot(f'{5 + i}-saat-ekg-{name}')
        if name == 'galaxy_rest_70':
            check('watch_link/ecg_uses_personal_normal_from_health_connect', bool(r) and r.get('personal') is True and (r.get('nHist') or 0) >= 20,
                  personal=r and r.get('personal'), baseline_values=r and r.get('nHist'))

    # ---- 4. ECG arrives while the app is closed, shows up on next launch
    sh(f'am force-stop {PKG}')
    c = MAN['galaxy_rest_70']
    cold = int(c['id']) + 3600 * 1000
    start, out, log = send_watch_ecg(c, start=cold, stopped=True)
    check('watch_link/delivered_while_app_closed', bool(log) and 'SIM_WATCH_OK' in log, log=log)
    sh(f'am start -W -n {PKG}/.MainActivity')
    time.sleep(5)
    pg = Page()
    pg.connect()
    listed = pg.wait(f"!!document.querySelector('#wList [data-ecg=\"{cold}\"]')", 30)
    r = pg.wait(RES, 30)
    check('watch_link/closed_app_recording_listed_and_opened', bool(listed) and bool(r) and json.loads(r).get('state') == 'accepted', got=r and json.loads(r))
    shot('8-kapaliyken-gelen-ekg')

    # ---- 5. on-disk encryption
    raw = sh(f'run-as {PKG} sh -c "head -c 64 files/ecg/{cold}.json | od -c | head -3"')
    check('storage/watch_recordings_encrypted', '{' not in raw.split('\n')[0] and 'No such file' not in raw, head=raw[:120])

    open(f'{OUT}/logcat.txt', 'w').write(adb('logcat', '-d'))
    fatal = 'FATAL EXCEPTION' in open(f'{OUT}/logcat.txt').read()
    check('no_crash', not fatal)
    json.dump({'passed': sum(r['ok'] for r in results), 'failed': failed, 'results': results}, open(f'{OUT}/android-sim-results.json', 'w'), indent=1, ensure_ascii=False, default=str)
    print(f'\n{sum(r["ok"] for r in results)} passed, {len(failed)} failed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
