#!/usr/bin/env python3
"""Runs the real app (www/) in headless Chromium and feeds it simulated watch data.

  1. File import: Apple Health ECG exports (512 Hz, µV), Galaxy 500 Hz CSVs and hard cases
     (motion, loose strap, clipping, too short) through the app's own file picker.
  2. Native bridge, iOS shape: the HealthKit plugin's exact replies (all-day heart rate with motion
     context, resting heart rate, HRV SDNN, Apple Watch ECG as float32 mV at 512 Hz).
  3. Native bridge, Android shape: Health Connect replies (RMSSD, no motion context, permission flow)
     and a Galaxy Watch ECG arriving through the plugin's watchEcg event.

  python3 tests/sim/web_test.py OUTDIR      (needs: pip install playwright && playwright install chromium)
Exit code 1 if any check fails. Writes OUTDIR/web-results.json and screenshots.
"""
import base64, functools, http.server, json, os, struct, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watchsim
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'sim-results')
SIM = os.path.join(OUT, 'recordings')
os.makedirs(OUT, exist_ok=True)
MAN = watchsim.build(SIM)
results, failed = [], []


def check(name, ok, **info):
    results.append({'test': name, 'ok': bool(ok), **info})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(info, ensure_ascii=False) if info else ''), flush=True)
    if not ok:
        failed.append(name)


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.join(ROOT, 'www'))
    h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


RES_JS = """() => { const P = window.__pulselens, r = P && P.S.res, warn = !!document.querySelector('#result .card.warn'),
  err = (document.querySelector('#err') || {}).textContent || '';
  if (r && !r.bad) return {state: 'accepted', fs: r.fs, inv: !!r.inv, hr: r.m.hr, rmssd: r.m.rmssd, q: r.sqi.q,
     personal: !!(r.ml && r.ml.personal), nHist: r.ml ? r.ml.nHist : null, level: r.fin ? r.fin.score : null,
     hrModel: r.ml ? r.ml.score : null, hrvScore: r.hv ? r.hv.val : null};
  if (r && r.bad) return {state: 'rejected', why: r.sqi.why, fs: r.fs};
  if (warn) return {state: 'rejected', why: [...document.querySelectorAll('#result .card.warn li')].map(l => l.textContent)};
  if (err) return {state: 'error', err};
  return null }"""

CLEAR_JS = """() => { const P = window.__pulselens; P.S.res = null; P.S.watch = null;
  document.querySelector('#result').innerHTML = ''; const e = document.querySelector('#err'); e.textContent = ''; e.style.display = 'none' }"""


def onboard(page):
    page.wait_for_function('() => window.__pulselens && document.querySelector("[data-go=\\"2\\"]")')
    page.click('[data-go="2"]')
    page.check('#rz')
    page.click('#rzOk')
    page.fill('#pBy', '1995')
    page.click('[data-k=sex] [data-v=m]')
    page.click('#pSkip')
    page.wait_for_function('() => !document.querySelector("#onb").classList.contains("on")')


def wait_result(page, sec=40):
    t0 = time.time()
    while time.time() - t0 < sec:
        r = page.evaluate(RES_JS)
        if r:
            return r
        time.sleep(0.25)
    return None


def judge(case, r, prefix):
    e = case['expect']
    name = f"{prefix}{case['name']}"
    if r is None:
        return check(name, False, why='no result')
    if e['accept'] is True:
        ok = r['state'] == 'accepted' and e['hr'][0] <= r['hr'] <= e['hr'][1] and r['inv'] == e['inv'] \
            and abs(r['rmssd'] - e['rmssd']) <= max(4, 0.15 * e['rmssd']) and (r['fs'] in (None, case['fs']))\
            and isinstance(r.get('level'), (int, float)) and 0 <= r['level'] <= 100 and r.get('hrvScore') is not None
        check(name, ok, expect=e, got={k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
    elif e['accept'] is False:
        check(name, r['state'] == 'rejected', expect='rejected by quality check', got=r)
    else:
        check(name, r['state'] == 'error', expect='error message', got=r)


def f32b64(x):
    return base64.b64encode(struct.pack('<%df' % len(x), *x)).decode()


def load_galaxy(case):
    raw = open(os.path.join(SIM, case['file']), 'rb').read()
    return list(struct.unpack('<%df' % (len(raw) // 4), raw))


def apple_mv(case):
    """Apple export file -> the float32 mV samples the HealthKit plugin would hand to the web view."""
    v = []
    for l in open(os.path.join(SIM, case['file']), encoding='utf-8').read().splitlines():
        l = l.strip().strip('"')
        try:
            v.append(float(l.replace(',', '.')) / 1000)
        except ValueError:
            pass        # header lines
    return v


MOCK = r"""
(cfg) => {
  const H = [], calls = [];
  let granted = cfg.granted;
  window.__mock = {calls, fire: (ev, d) => H.filter(h => h.ev === ev).forEach(h => h.cb(d)), grant: () => { granted = true }};
  const store = {data: null};
  const reply = {
    secureLoad: () => store.data ? {exists: true, data: store.data} : {exists: false},
    secureSave: o => { store.data = o.data; return {} },
    secureWipe: () => { store.data = null; return {} },
    isAvailable: () => ({platform: cfg.os, available: true, ecg: true, heartRate: true}),
    requestAuthorization: () => ({granted: true}),
    // same shapes as PulseLensHealthPlugin.java / HealthConnectBridge.granted() return on Android
    requestPassive: () => { granted = true; return {granted: true, count: 3} },
    passiveStatus: () => cfg.os === 'ios' ? {status: 'available'} : {status: 'available', heartRate: granted, resting: granted, hrv: granted},
    getPassive: () => cfg.passive,
    getHeartRates: () => ({t: cfg.passive.t, hr: cfg.passive.hr, motion: cfg.passive.motion}),
    listEcgs: () => ({ecgs: cfg.ecgs.map(e => e.meta)}),
    getEcg: o => { const e = cfg.ecgs.find(x => x.meta.id === o.id); return {...e.meta, samples: e.b64, format: 'float32le'} },
    startWatchMeasurement: () => ({}), getWatches: () => ({watches: []}), deleteEcg: () => ({deleted: true}),
  };
  // AdMob (only when cfg.ads is set): records every call with its arguments so the test can check
  // that no health data ever reaches the ad plugin.
  const ad = cfg.ads, adCalls = [];
  let att = 'notDetermined';
  const adReply = {
    initialize: () => ({}), showBanner: () => ({}), hideBanner: () => ({}), resumeBanner: () => ({}), removeBanner: () => ({}),
    requestConsentInfo: () => ({status: 'NOT_REQUIRED', canRequestAds: true, privacyOptionsRequirementStatus: 'NOT_REQUIRED'}),
    showConsentForm: () => ({status: 'OBTAINED', canRequestAds: true, privacyOptionsRequirementStatus: 'REQUIRED'}),
    trackingAuthorizationStatus: () => ({status: att}),
    requestTrackingAuthorization: () => { att = ad.att; return {} },
    showPrivacyOptionsForm: () => ({}),
  };
  window.__mock.adCalls = adCalls;
  const headers = [{name: 'PulseLensHealth', methods: Object.keys(reply).map(name => ({name, rtype: 'promise'}))}];
  if (ad) headers.push({name: 'AdMob', methods: Object.keys(adReply).map(name => ({name, rtype: 'promise'}))});
  window.Capacitor = {
    isNativePlatform: () => true, getPlatform: () => cfg.os,
    PluginHeaders: headers,
    nativePromise: (p, m, o) => {
      if (p === 'AdMob') { adCalls.push({m, o: o || {}}); return new Promise(res => setTimeout(() => res(adReply[m] ? adReply[m](o || {}) : {}), 10)) }
      calls.push(m); return new Promise((res, rej) => setTimeout(() => {
      try { res(reply[m](o || {})) } catch (e) { rej(e) } }, 20)) },
    nativeCallback: (p, m, o, cb) => { if (p === 'AdMob') adCalls.push({m: 'addListener', o}); H.push({ev: o.eventName, cb}); return String(H.length) },
  };
}
"""

PASS_JS = """() => { const P = window.__pulselens.passState(), b = window.__pulselens.baseLoad(),
  card = document.querySelector('#passCard');
  return P ? {kind: P.kind, src: P.src, today: P.today, rest: P.rest, hrv: P.hrv, baseline: Object.fromEntries(Object.entries(b).map(([k, v]) => [k, v.length])),
    cardShown: card && !card.hidden, cardText: card ? card.innerText.slice(0, 400) : ''} : {cardShown: card && !card.hidden, cardText: card ? card.innerText.slice(0, 400) : ''} }"""


def passive_checks(page, prefix, kind, base_key):
    page.wait_for_function('() => { const P = window.__pulselens.passState(); return P && P.rest && P.rest.v != null }', timeout=20000)
    p = page.evaluate(PASS_JS)
    mu = watchsim.PASSIVE
    check(prefix + 'passive_card_filled', p['cardShown'] and p['rest']['v'] is not None and p['hrv']['v'] is not None and p['today'] is not None,
          rest_today=p['rest']['v'], hrv_today=p['hrv']['v'], today_level=p['today'])
    check(prefix + 'passive_personal_normal', p['rest']['typ'] is not None and abs(p['rest']['typ'] - mu['rest']) <= 2
          and p['hrv']['typ'] is not None and abs(p['hrv']['typ'] - mu[kind]) <= 4 and p['kind'] == kind,
          rest_typ=p['rest']['typ'], hrv_typ=p['hrv']['typ'], kind=p['kind'])
    check(prefix + 'passive_calibration_baseline', p['baseline'].get(base_key, 0) >= 20, baseline=p['baseline'])
    return p


AD_STATE = '() => window.__pulselens.adState()'
AD_CALLS = '() => window.__mock.adCalls.map(c => c.m)'
# Every key the app may ever send to the ad plugin. Anything else (a measurement, a profile field) fails the test.
AD_KEYS = {'adId', 'adSize', 'position', 'margin', 'npa', 'isTesting', 'maxAdContentRating', 'tagForUnderAgeOfConsent', 'eventName'}


def ad_calls(page, name):
    return [c for c in page.evaluate('() => window.__mock.adCalls') if c['m'] == name]


def ads_checks(br, base, os_name, choice, att, by, prefix):
    """Ad module: asked after setup, shown only on History and Profile, never with health data."""
    now = int(time.time() * 1000)
    cfg = {"os": os_name, "granted": True, "passive": watchsim.passive(now, kind="sdnn" if os_name == 'ios' else "rmssd"), "ecgs": [], "ads": {"att": att}}
    ctx = br.new_context(locale='tr-TR', timezone_id='UTC', viewport={'width': 412, 'height': 900})
    page = ctx.new_page()
    page.on('pageerror', lambda e: results.append({'test': 'js_error_ads', 'ok': False, 'err': str(e)}))
    page.add_init_script(script=f'({MOCK})({json.dumps(cfg)})')
    page.goto(base + '/index.html')
    page.wait_for_function('() => window.__pulselens && document.querySelector("[data-go=\\"2\\"]")')
    page.click('[data-go="2"]'); page.check('#rz'); page.click('#rzOk')
    page.fill('#pBy', str(by)); page.click('[data-s="3"] [data-go="4"]'); page.click('#pSave')
    page.wait_for_selector('#adSheet.on', timeout=10000)
    check(prefix + 'asked_after_setup', True)
    check(prefix + 'no_ad_before_choice', not ad_calls(page, 'showBanner') and not ad_calls(page, 'initialize'))
    minor = time.gmtime().tm_year - by < 18
    check(prefix + 'personalised_option_' + ('hidden_under_18' if minor else 'shown'), page.is_hidden('#adPers') == minor)
    page.click({'npa': '#adNpa', 'pers': '#adPers' if not minor else '#adNpa', 'off': '#adOff'}[choice])
    page.wait_for_function('() => !document.querySelector("#adSheet").classList.contains("on")')
    if choice == 'off':
        page.click('#nav [data-v="gecmis"]'); page.wait_for_timeout(600)
        check(prefix + 'off_means_no_ads', not ad_calls(page, 'initialize') and not ad_calls(page, 'showBanner'), calls=page.evaluate(AD_CALLS))
        ctx.close(); return
    page.wait_for_function('() => window.__pulselens.adState().ready', timeout=10000)
    # Today screen: no banner
    page.wait_for_timeout(300)
    check(prefix + 'no_banner_on_today', not ad_calls(page, 'showBanner'), calls=page.evaluate(AD_CALLS))
    # a measurement on Today, then History: banner shows, with no data from the measurement
    page.evaluate('() => window.__pulselens.analyze(window.__pulselens.synth("stress"))')
    wait_result(page)
    page.click('#nav [data-v="gecmis"]')
    page.wait_for_function('() => window.__mock.adCalls.some(c => c.m === "showBanner")', timeout=10000)
    sb = ad_calls(page, 'showBanner')[0]['o']
    want_npa = not (choice == 'pers' and not minor and (os_name == 'android' or att == 'authorized'))
    check(prefix + 'banner_on_history', sb.get('adSize') == 'ADAPTIVE_BANNER' and sb.get('position') == 'BOTTOM_CENTER', opts=sb)
    check(prefix + 'test_ids_mark_testing', sb.get('isTesting') is True and sb.get('adId', '').startswith('ca-app-pub-3940256099942544/'), opts=sb)
    check(prefix + ('non_personalised' if want_npa else 'personalised'), sb.get('npa') is want_npa, npa=sb.get('npa'))
    asked_att = bool(ad_calls(page, 'requestTrackingAuthorization'))
    check(prefix + 'tracking_prompt_' + ('asked' if (os_name == 'ios' and choice == 'pers' and not minor) else 'not_asked'),
          asked_att == (os_name == 'ios' and choice == 'pers' and not minor))
    page.evaluate('() => window.__mock.fire("bannerAdSizeChanged", {width: 412, height: 60})')
    page.wait_for_timeout(100)
    lay = page.evaluate('() => ({on: document.body.classList.contains("ad-on"), navBottom: getComputedStyle(document.querySelector("nav")).bottom})')
    check(prefix + 'nav_moves_above_banner', lay['on'] and lay['navBottom'] == '60px', **lay)
    page.screenshot(path=f'{OUT}/{prefix.strip("/").replace("/", "-")}-history.png')
    # Measure button opens the prep sheet over History: banner hides
    page.click('#nav [data-v="olc"]')
    page.wait_for_timeout(600)
    prep_on = page.evaluate('() => ["#prep","#webm","#breath"].some(s => document.querySelector(s).classList.contains("on"))')
    if prep_on:
        check(prefix + 'banner_hidden_over_measuring', page.evaluate(AD_STATE)['shown'] is False and bool(ad_calls(page, 'hideBanner')))
        page.evaluate('() => ["#prep","#webm","#breath"].forEach(s => document.querySelector(s).classList.remove("on"))')
    page.click('#nav [data-v="analiz"]')
    page.wait_for_function('() => !window.__pulselens.adState().shown', timeout=5000)
    page.wait_for_timeout(200)
    check(prefix + 'banner_hidden_on_today', not page.evaluate('() => document.body.classList.contains("ad-on")') and bool(ad_calls(page, 'hideBanner')))
    page.click('#nav [data-v="bilgi"]')
    page.wait_for_function('() => window.__mock.adCalls.some(c => c.m === "resumeBanner")', timeout=5000)
    check(prefix + 'banner_on_profile', True)
    check(prefix + 'profile_has_ad_rows', bool(page.query_selector('#pvAds')) and bool(page.query_selector('#pvAdReport')))
    # nothing from health data ever reaches the ad plugin
    allc = page.evaluate('() => window.__mock.adCalls')
    keys = set(k for c in allc for k in c['o'].keys())
    blob = json.dumps(allc).lower()
    leak = [w for w in ('rmssd', 'sdnn', 'pnn50', 'ecg', 'ekg', 'stress', 'stres', 'hrv', 'heart', 'nabız', 'birth', 'by', 'sex', 'med') if w in keys or ('"' + w) in blob]
    check(prefix + 'no_health_data_to_ads', keys <= AD_KEYS and not leak, keys=sorted(keys), leak=leak)
    check(prefix + 'ad_content_rating_general', any(c['o'].get('maxAdContentRating') == 'General' for c in ad_calls(page, 'initialize')))
    ctx.close()


def run():
    port = serve()
    base = f'http://127.0.0.1:{port}'
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        # ---------------- 1. file import, Turkish and English UI
        for loc, url, pre in (('tr-TR', '/index.html', 'import_tr/'), ('en-US', '/en.html', 'import_en/')):
            ctx = br.new_context(locale=loc, timezone_id='UTC', viewport={'width': 412, 'height': 900})
            page = ctx.new_page()
            page.on('pageerror', lambda e: results.append({'test': 'js_error', 'ok': False, 'err': str(e)}))
            page.goto(base + url)
            onboard(page)
            cases = [c for c in MAN if c['kind'] in ('apple', 'samsung')]
            if pre == 'import_en/':
                cases = [c for c in cases if c['name'] in ('apple_rest_68', 'apple_motion', 'samsung_rest_64')]
            for c in cases:
                page.evaluate(CLEAR_JS)
                page.set_input_files('#file', os.path.join(SIM, c['file']))
                judge(c, wait_result(page), pre)
                if c['name'] in ('apple_rest_68', 'apple_motion', 'apple_right_wrist_inverted'):
                    page.screenshot(path=f'{OUT}/{pre.strip("/")}-{c["name"]}.png', full_page=True)
            ctx.close()

        # ---------------- 2. iOS bridge (HealthKit shapes)
        now = int(time.time() * 1000)
        a_ok = next(c for c in MAN if c['name'] == 'apple_rest_68')
        a_bad = next(c for c in MAN if c['name'] == 'apple_motion')
        ecgs = [{'meta': {'id': '6F1C2A0E-1111-4C4B-9A55-000000000001', 'start': now - 3600e3, 'fs': 512, 'n': 15360, 'avgHR': 68, 'source': 'Apple Watch'}, 'b64': f32b64(apple_mv(a_ok))},
                {'meta': {'id': '6F1C2A0E-1111-4C4B-9A55-000000000002', 'start': now - 7200e3, 'fs': 512, 'n': 15360, 'avgHR': 80, 'source': 'Apple Watch'}, 'b64': f32b64(apple_mv(a_bad))}]
        ctx = br.new_context(locale='tr-TR', timezone_id='UTC', viewport={'width': 412, 'height': 900})
        page = ctx.new_page()
        page.on('pageerror', lambda e: results.append({'test': 'js_error_ios', 'ok': False, 'err': str(e)}))
        page.add_init_script(script=f'({MOCK})({json.dumps({"os": "ios", "granted": False, "passive": watchsim.passive(now, kind="sdnn"), "ecgs": ecgs})})')
        page.goto(base + '/index.html')
        onboard(page)
        page.wait_for_selector('#pAsk', timeout=20000)          # all-day card asks for Health access first
        check('ios/passive_asks_permission', True)
        page.click('#pAsk')
        passive_checks(page, 'ios/', 'sdnn', 'apple-hr-rest')
        page.screenshot(path=f'{OUT}/ios-gun-boyu.png', full_page=True)
        page.click('#wSync')
        page.wait_for_selector('#wList [data-ecg]', timeout=20000)
        page.evaluate(CLEAR_JS)
        page.click(f'#wList [data-ecg="{ecgs[0]["meta"]["id"]}"]')
        r = wait_result(page)
        judge(a_ok, r, 'ios/healthkit_ecg/')
        check('ios/ecg_uses_personal_normal_from_all_day_data', bool(r) and r.get('personal') is True and (r.get('nHist') or 0) >= 20,
              personal=r and r.get('personal'), baseline_values=r and r.get('nHist'))
        page.screenshot(path=f'{OUT}/ios-ekg-sonuc.png', full_page=True)
        page.evaluate(CLEAR_JS)
        page.evaluate('() => { document.querySelector("#result").hidden = true; window.__pulselens.S.res = null }')
        page.evaluate(f'() => document.querySelector(\'[data-ecg="{ecgs[1]["meta"]["id"]}"]\') ? document.querySelector(\'[data-ecg="{ecgs[1]["meta"]["id"]}"]\').click() : null')
        r = wait_result(page)
        judge(a_bad, r, 'ios/healthkit_ecg/')
        ctx.close()

        # ---------------- 3. Android bridge (Health Connect + Galaxy Watch event)
        g_ok = next(c for c in MAN if c['name'] == 'galaxy_rest_70')
        g_inv = next(c for c in MAN if c['name'] == 'galaxy_right_wrist_inverted')
        g_bad = next(c for c in MAN if c['name'] == 'galaxy_loose_strap')
        gal = lambda c: {'meta': {'id': c['id'], 'start': int(c['id']), 'fs': 500.0, 'n': 15000, 'leadOff': 0, 'source': 'SM-R960 (test)'}, 'b64': f32b64(load_galaxy(c))}
        ecgs = [gal(g_ok), gal(g_inv), gal(g_bad)]
        ctx = br.new_context(locale='tr-TR', timezone_id='UTC', viewport={'width': 412, 'height': 900})
        page = ctx.new_page()
        page.on('pageerror', lambda e: results.append({'test': 'js_error_android', 'ok': False, 'err': str(e)}))
        page.add_init_script(script=f'({MOCK})({json.dumps({"os": "android", "granted": False, "passive": watchsim.passive(now, kind="rmssd"), "ecgs": ecgs})})')
        page.goto(base + '/index.html')
        onboard(page)
        page.wait_for_selector('#pAsk', timeout=20000)
        check('android/passive_asks_permission', True)
        page.click('#pAsk')
        passive_checks(page, 'android/', 'rmssd', 'passive-hr-rest')
        page.screenshot(path=f'{OUT}/android-gun-boyu.png', full_page=True)
        for c, e in ((g_ok, ecgs[0]), (g_inv, ecgs[1]), (g_bad, ecgs[2])):
            page.evaluate(CLEAR_JS)
            page.evaluate(f'() => window.__mock.fire("watchEcg", {json.dumps(e["meta"])})')   # what WatchEcgListenerService triggers
            r = wait_result(page)
            judge(c, r, 'android/watch_event/')
            if c is g_ok:
                check('android/ecg_uses_personal_normal_from_all_day_data', bool(r) and r.get('personal') is True, personal=r and r.get('personal'))
        ctx.close()

        # ---------------- 4. ads (AdMob mock): choice, placement, no health data
        ads_checks(br, base, 'android', 'npa', 'denied', 1995, 'ads/android_npa/')
        ads_checks(br, base, 'android', 'pers', 'denied', 1995, 'ads/android_pers/')
        ads_checks(br, base, 'ios', 'pers', 'authorized', 1995, 'ads/ios_pers_allowed/')
        ads_checks(br, base, 'ios', 'pers', 'denied', 1995, 'ads/ios_pers_denied/')
        ads_checks(br, base, 'ios', 'pers', 'authorized', time.gmtime().tm_year - 16, 'ads/ios_under18/')
        ads_checks(br, base, 'android', 'off', 'denied', 1995, 'ads/android_off/')
        br.close()

    bad_js = [r for r in results if r['test'].startswith('js_error')]
    for b in bad_js:
        failed.append(b['test'])
        print('FAIL', b)
    json.dump({'passed': sum(r['ok'] for r in results), 'failed': failed, 'results': results}, open(f'{OUT}/web-results.json', 'w'), indent=1, ensure_ascii=False)
    print(f'\n{sum(r["ok"] for r in results)} passed, {len(failed)} failed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(run())
