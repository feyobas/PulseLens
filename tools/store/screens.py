#!/usr/bin/env python3
"""Store screenshots and the website pictures, taken from the real app (www/) in headless Chromium.

The app runs with the same simulated watch data as the simulation tests (tests/sim): an iOS-shaped
bridge (HealthKit replies, Apple Watch ECG) for the App Store set and an Android-shaped bridge
(Health Connect, Galaxy Watch ECG) for the Play set. Nothing here is a mock-up drawn by hand:
every phone screen is the app's own rendering of a simulated recording.

  python3 tools/store/screens.py OUTDIR      (needs: pip install playwright pillow && playwright install chromium)

Writes:
  OUTDIR/appstore/{tr,en}/01..05-*.png    1320 x 2868  (iPhone 6.9" display, the size App Store Connect asks for)
  OUTDIR/play/{tr,en}/01..05-*.png        1080 x 1920  (Play phone screenshots, 9:16)
  OUTDIR/play/feature-{tr,en}.png         1024 x 500   (Play feature graphic)
  OUTDIR/play/icon-512.png                512 x 512    (Play app icon)
  OUTDIR/raw/...                          the plain app screens the framed pictures were made from
  OUTDIR/screens.json                     what each screen showed (level, heart rate), for a quick check
  landing/img/{tr,en}-{result,history,quality}.webp   780 x 1538, the website's phone pictures
"""
import base64, functools, html, http.server, io, json, os, random, struct, sys, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'sim'))
import watchsim  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'store-out')
SIM = os.path.join(OUT, 'recordings')
os.makedirs(OUT, exist_ok=True)
MAN = watchsim.build(SIM)
CASE = {c['name']: c for c in MAN}
LANDING = os.path.join(ROOT, 'landing', 'img')

# Captions: short, wellness wording only (no diagnosis, no disease names).
CAP = {
    'tr': {
        'today': ('Gün boyu nabız ve HRV', 'Saatinin topladığı veriden günlük özet'),
        'result': ('Stres seviyen tek bakışta', '30 saniyelik saat EKG’sinden: sakin, biraz gergin, gergin'),
        'history': ('Haftalık eğilim', 'Kendi normaline göre nasıl gittiğini gör'),
        'quality': ('Kötü kaydı göstermez', 'Parazitli ölçümü kaydetmez, nasıl tekrar ölçeceğini söyler'),
        'breath': ('2 dakikalık nefes egzersizi', 'Gergin çıktığında hemen yapabileceğin bir adım'),
        'feature': ('Stres ve iyi oluş, akıllı saatinden', 'Apple Watch ve Galaxy Watch · Veriler telefonunda kalır'),
        'foot': 'Tıbbi cihaz değildir.',
    },
    'en': {
        'today': ('All-day heart rate and HRV', 'A daily summary from what your watch already records'),
        'result': ('Your stress level at a glance', 'From a 30-second watch ECG: calm, a bit tense, tense'),
        'history': ('Weekly trend', 'See how you are doing against your own normal'),
        'quality': ('Bad recordings are not shown', 'Noisy measurements are not saved; you get tips to measure again'),
        'breath': ('A 2-minute breathing exercise', 'One thing you can do right away when you feel tense'),
        'feature': ('Stress and wellbeing from your smartwatch', 'Apple Watch and Galaxy Watch · Your data stays on your phone'),
        'foot': 'Not a medical device.',
    },
}
ORDER = ['result', 'today', 'history', 'quality', 'breath']

MOCK = r"""
(cfg) => {
  const H = [];
  let granted = cfg.granted;
  window.__mock = {fire: (ev, d) => H.filter(h => h.ev === ev).forEach(h => h.cb(d))};
  const store = {data: null};
  const reply = {
    secureLoad: () => store.data ? {exists: true, data: store.data} : {exists: false},
    secureSave: o => { store.data = o.data; return {} },
    secureWipe: () => { store.data = null; return {} },
    isAvailable: () => ({platform: cfg.os, available: true, ecg: true, heartRate: true}),
    requestAuthorization: () => ({granted: true}),
    requestPassive: () => { granted = true; return {granted: true, count: 3} },
    passiveStatus: () => cfg.os === 'ios' ? {status: 'available'} : {status: 'available', heartRate: granted, resting: granted, hrv: granted},
    getPassive: () => cfg.passive,
    getHeartRates: () => ({t: cfg.passive.t, hr: cfg.passive.hr, motion: cfg.passive.motion}),
    listEcgs: () => ({ecgs: cfg.ecgs.map(e => e.meta)}),
    getEcg: o => { const e = cfg.ecgs.find(x => x.meta.id === o.id); return {...e.meta, samples: e.b64, format: 'float32le'} },
    startWatchMeasurement: () => ({}), getWatches: () => ({watches: []}), deleteEcg: () => ({deleted: true}),
  };
  window.Capacitor = {
    isNativePlatform: () => true, getPlatform: () => cfg.os,
    PluginHeaders: [{name: 'PulseLensHealth', methods: Object.keys(reply).map(name => ({name, rtype: 'promise'}))}],
    nativePromise: (p, m, o) => new Promise((res, rej) => setTimeout(() => { try { res(reply[m](o || {})) } catch (e) { rej(e) } }, 20)),
    nativeCallback: (p, m, o, cb) => { H.push({ev: o.eventName, cb}); return String(H.length) },
  };
}
"""

RES_JS = """() => { const P = window.__pulselens, r = P && P.S.res, warn = !!document.querySelector('#result .card.warn');
  if (r && !r.bad) return {state: 'accepted', hr: Math.round(r.m.hr), level: r.fin ? Math.round(r.fin.score) : null, personal: !!(r.ml && r.ml.personal)};
  if ((r && r.bad) || warn) return {state: 'rejected'};
  return null }"""

CLEAR_JS = """() => { const P = window.__pulselens; P.S.res = null; P.S.watch = null;
  const r = document.querySelector('#result'); r.innerHTML = ''; r.hidden = true; document.body.classList.remove('res-on') }"""

# Past measurements for the history screen: (days ago, hour, stress level 0-100, context tags).
# This week calmer than last week; coffee and busy days a little tenser. The newest entry is the real result.
PAST = [(0.8, 8, 24, []), (1.6, 19, 38, ['is']), (2.7, 8, 21, []), (3.6, 20, 47, ['kahve']), (4.7, 9, 27, []),
        (5.8, 13, 33, ['kahve']), (7.4, 20, 58, ['is']), (8.5, 9, 36, []), (9.6, 21, 66, ['kahve', 'is']),
        (10.5, 8, 40, []), (11.4, 19, 55, ['kahve']), (12.6, 8, 31, [])]

SEED_JS = """(past) => { const P = window.__pulselens, KEY = 'pulselens.history.v1';
  const h = JSON.parse(P.ST.get(KEY) || '[]'), t = h[0]; if (!t) return 0;
  const out = [], now = Date.now();
  for (const [dd, hour, score, tags] of past) { const d = new Date(now - dd * 864e5); d.setHours(hour, Math.round(dd * 37) % 60, 0, 0);
    const k = +d; out.push({...t, id: k, rid: t.rid + '|' + k, date: k, score, ml: score, hr: Math.round(58 + score * .34),
      rmssd: Math.round((64 - score * .5) * 10) / 10, sdnn: Math.round((72 - score * .5) * 10) / 10, tags}) }
  out.sort((a, b) => b.date - a.date); P.ST.set(KEY, JSON.stringify(out)); return out.length }"""


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.join(ROOT, 'www'))
    h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


def f32b64(x):
    return base64.b64encode(struct.pack('<%df' % len(x), *x)).decode()


def apple_mv(case):
    v = []
    for l in open(os.path.join(SIM, case['file']), encoding='utf-8').read().splitlines():
        try:
            v.append(float(l.strip().strip('"').replace(',', '.')) / 1000)
        except ValueError:
            pass
    return v


def galaxy(case):
    raw = open(os.path.join(SIM, case['file']), 'rb').read()
    return list(struct.unpack('<%df' % (len(raw) // 4), raw))


def calm_ecg(fs):
    """A relaxed 30 s recording (heart rate about 58, high variability), in mV, made with the same signal model."""
    rng = random.Random(58)
    x, _ = watchsim.ecg(rng, fs, 30, 58, lf=0.04, hf=0.07, jitter=0.01)
    return watchsim.add_wander_noise(rng, x, fs, wander=0.05, white=0.008)


def ecgs_for(os_, now):
    if os_ == 'ios':
        bad = CASE['apple_motion']
        good = {'meta': {'id': '6F1C2A0E-1111-4C4B-9A55-000000000001', 'start': now - 600e3, 'fs': 512, 'n': 15360, 'avgHR': 58, 'source': 'Apple Watch'},
                'b64': f32b64(calm_ecg(512))}
        return good, {'meta': {'id': '6F1C2A0E-1111-4C4B-9A55-000000000002', 'start': now - 7200e3, 'fs': 512, 'n': 15360, 'avgHR': 80, 'source': 'Apple Watch'},
                      'b64': f32b64(apple_mv(bad))}
    bad = CASE['galaxy_loose_strap']
    gid = str(now - 600000)
    good = {'meta': {'id': gid, 'start': int(gid), 'fs': 500.0, 'n': 15000, 'leadOff': 0, 'source': 'Galaxy Watch'}, 'b64': f32b64(calm_ecg(500))}
    return good, {'meta': {'id': bad['id'], 'start': int(bad['id']), 'fs': 500.0, 'n': 15000, 'leadOff': 0, 'source': 'Galaxy Watch'}, 'b64': f32b64(galaxy(bad))}


def calm_today(p, now):
    """The simulated all-day data with a relaxed day today: no workout bursts, slightly lower heart rate, higher HRV."""
    today0 = now - now % 86400000
    p = json.loads(json.dumps(p))
    p['hr'] = [round(min(h, watchsim.PASSIVE['hr_sed'] + 4) - 3, 1) if t >= today0 else h for t, h in zip(p['t'], p['hr'])]
    p['motion'] = [min(m, 1) if t >= today0 else m for t, m in zip(p['t'], p['motion'])]
    p['rest'] = [v - 2 if t >= today0 else v for t, v in zip(p['restT'], p['rest'])]
    p['hrv'] = [round(v + 6, 1) if t >= today0 else v for t, v in zip(p['hrvT'], p['hrv'])]
    return p


def onboard(page):
    page.wait_for_function('() => window.__pulselens && document.querySelector("[data-go=\\"2\\"]")')
    page.click('[data-go="2"]')
    page.check('#rz')
    page.click('#rzOk')
    page.fill('#pBy', '1994')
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
    raise RuntimeError('no result from the app')


def open_ecg(page, os_, e):
    page.evaluate(CLEAR_JS)
    if os_ == 'ios':
        page.evaluate('() => { const b = document.querySelector("#wSync"); if (b) b.click() }')
        page.wait_for_selector(f'[data-ecg="{e["meta"]["id"]}"]', timeout=20000, state='attached')
        page.evaluate(f'() => document.querySelector(\'[data-ecg="{e["meta"]["id"]}"]\').click()')
    else:
        page.evaluate(f'() => window.__mock.fire("watchEcg", {json.dumps(e["meta"])})')
    r = wait_result(page)
    page.wait_for_timeout(600)
    page.evaluate('() => scrollTo(0, 0)')
    page.wait_for_timeout(300)
    return r


def shot(page, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    page.screenshot(path=path)


def landing_shot(page, name):
    """Website picture: same screen without the tab bar, 390 x 769 at 2x."""
    page.add_style_tag(content='nav{display:none!important}body{padding-bottom:0!important}')
    page.set_viewport_size({'width': 390, 'height': 769})
    page.wait_for_timeout(400)
    page.evaluate('() => scrollTo(0, 0)')
    png = page.screenshot()
    im = Image.open(io.BytesIO(png)).convert('RGB').resize((780, 1538), Image.LANCZOS)
    im.save(os.path.join(LANDING, name + '.webp'), 'WEBP', quality=82, method=6)
    page.set_viewport_size({'width': 390, 'height': 844})
    page.evaluate('() => document.querySelectorAll("style").forEach(s => { if (s.textContent.startsWith("nav{display:none")) s.remove() })')
    page.wait_for_timeout(300)


def run_app(br, base, lang, os_, info):
    now = int(time.time() * 1000)
    good, bad = ecgs_for(os_, now)
    raw = os.path.join(OUT, 'raw', os_, lang)
    ctx = br.new_context(locale='tr-TR' if lang == 'tr' else 'en-US', timezone_id='Europe/Istanbul',
                         viewport={'width': 390, 'height': 844}, device_scale_factor=3)
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    passive = calm_today(watchsim.passive(now, kind='sdnn' if os_ == 'ios' else 'rmssd'), now)
    page.add_init_script(script=f'({MOCK})({json.dumps({"os": os_, "granted": False, "passive": passive, "ecgs": [good, bad]})})')
    page.add_init_script(script="document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '#toast{display:none!important}'; document.head.appendChild(s) })")
    page.goto(base + ('/index.html' if lang == 'tr' else '/en.html'))
    onboard(page)
    page.wait_for_selector('#pAsk', timeout=20000)
    page.click('#pAsk')
    page.wait_for_function('() => { const P = window.__pulselens.passState(); return P && P.rest && P.rest.v != null }', timeout=20000)
    page.wait_for_timeout(600)
    page.evaluate('() => scrollTo(0, 0)')
    shot(page, f'{raw}/today.png')

    open_ecg(page, os_, good)                     # first measurement: template for the past entries
    n = page.evaluate(SEED_JS, PAST)
    info[f'{os_}/{lang}/history_entries'] = n
    r = open_ecg(page, os_, good)                 # same recording again, now with two weeks of history behind it
    info[f'{os_}/{lang}/result'] = r
    shot(page, f'{raw}/result.png')
    if os_ == 'android':
        landing_shot(page, f'{lang}-result')

    page.evaluate('() => document.querySelector(\'#nav [data-v="gecmis"]\').click()')
    page.wait_for_timeout(900)
    page.evaluate('() => scrollTo(0, 0)')
    shot(page, f'{raw}/history.png')
    if os_ == 'android':
        landing_shot(page, f'{lang}-history')

    page.evaluate('() => document.querySelector(\'#nav [data-v="analiz"]\').click()')
    r = open_ecg(page, os_, bad)
    info[f'{os_}/{lang}/quality'] = r
    shot(page, f'{raw}/quality.png')
    if os_ == 'android':
        landing_shot(page, f'{lang}-quality')

    page.evaluate(f"""() => {{ const o = document.querySelector('#breath'); o.classList.add('on');
      document.querySelector('#bt').textContent = {json.dumps('Nefes al' if lang == 'tr' else 'Breathe in')};
      const c = document.querySelector('#bc'); c.style.transitionDuration = '0s'; c.style.transform = 'scale(.85)' }}""")
    page.wait_for_timeout(500)
    shot(page, f'{raw}/breath.png')
    info[f'{os_}/{lang}/js_errors'] = errors
    ctx.close()
    return raw


FRAME = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}html,body{margin:0;width:%(w)dpx;height:%(h)dpx;overflow:hidden}
body{background:linear-gradient(170deg,#0e6b6b 0%%,#0b4f57 62%%,#083c44 100%%);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#fff;
 display:flex;flex-direction:column;align-items:center;padding:%(pt)dpx 22px 0}
h1{margin:0;font-size:%(f1)dpx;line-height:1.12;font-weight:800;text-align:center;letter-spacing:-.01em}
p{margin:%(gap)dpx 0 0;font-size:%(f2)dpx;line-height:1.3;opacity:.86;text-align:center;max-width:%(pw)dpx}
.ph{margin-top:%(mt)dpx;width:%(iw)dpx;border-radius:%(r)dpx;overflow:hidden;box-shadow:0 18px 40px rgb(0 0 0/.35),0 0 0 %(bw)dpx #0f1c1f}
.ph img{display:block;width:100%%}
</style></head><body><h1>%(t)s</h1><p>%(s)s</p><div class="ph"><img src="data:image/png;base64,%(img)s"></div></body></html>"""

FEATURE = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}html,body{margin:0;width:1024px;height:500px;overflow:hidden}
body{background:linear-gradient(120deg,#0e6b6b,#083c44);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#fff;display:flex;align-items:center;padding:0 0 0 64px;gap:40px}
.t{flex:1;min-width:0}.b{display:flex;align-items:center;gap:16px;margin-bottom:22px}.b img{width:72px;height:72px;border-radius:16px}
.b span{font-size:44px;font-weight:800}h1{margin:0;font-size:38px;line-height:1.15;font-weight:800}p{margin:14px 0 0;font-size:21px;opacity:.86}
.ph{flex:none;align-self:flex-start;margin-top:48px;width:290px;border-radius:26px 26px 0 0;overflow:hidden;box-shadow:0 0 0 6px #0f1c1f,0 18px 40px rgb(0 0 0/.4)}
.ph img{display:block;width:100%%}.ft{position:absolute;left:64px;bottom:22px;font-size:15px;opacity:.7}
</style></head><body><div class="t"><div class="b"><img src="data:image/png;base64,%(icon)s"><span>PulseLens</span></div><h1>%(t)s</h1><p>%(s)s</p></div>
<div class="ph"><img src="data:image/png;base64,%(img)s"></div><div class="ft">%(foot)s</div></body></html>"""


def b64file(p):
    return base64.b64encode(open(p, 'rb').read()).decode()


def frame(br, raw_png, title, sub, w, h, scale, out, phone_w):
    """Caption on top, the app screen below, fully inside the picture (nothing cut off)."""
    css_w, css_h = w // scale, h // scale
    big = css_h > 900
    vals = dict(w=css_w, h=css_h, pt=54 if big else 26, f1=34 if big else 25, f2=18 if big else 14, gap=10 if big else 6,
                pw=css_w - 50, mt=30 if big else 16, iw=phone_w, r=30 if big else 20, bw=7 if big else 5,
                t=html.escape(title), s=html.escape(sub), img=b64file(raw_png))
    pg = br.new_page(viewport={'width': css_w, 'height': css_h}, device_scale_factor=scale)
    pg.set_content(FRAME % vals)
    pg.wait_for_timeout(250)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pg.screenshot(path=out)
    pg.close()
    im = Image.open(out)
    assert im.size == (w, h), (out, im.size)
    if im.mode != 'RGB':                      # store pictures: no transparency
        im.convert('RGB').save(out)


def main():
    port = serve()
    base = f'http://127.0.0.1:{port}'
    info = {}
    os.makedirs(LANDING, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        raws = {}
        for os_ in ('ios', 'android'):
            for lang in ('tr', 'en'):
                raws[(os_, lang)] = run_app(br, base, lang, os_, info)
        for lang in ('tr', 'en'):
            for i, k in enumerate(ORDER, 1):
                t, s = CAP[lang][k]
                # App Store, iPhone 6.9": 1320 x 2868 (440 x 956 at 3x). Phone screen 330 wide = 714 tall.
                frame(br, f'{raws[("ios", lang)]}/{k}.png', t, s, 1320, 2868, 3, f'{OUT}/appstore/{lang}/{i:02d}-{k}.png', 330)
                # Play phone: 1080 x 1920 (360 x 640 at 3x). Phone screen 228 wide = 493 tall.
                frame(br, f'{raws[("android", lang)]}/{k}.png', t, s, 1080, 1920, 3, f'{OUT}/play/{lang}/{i:02d}-{k}.png', 228)
            t, s = CAP[lang]['feature']
            pg = br.new_page(viewport={'width': 1024, 'height': 500}, device_scale_factor=1)
            pg.set_content(FEATURE % dict(icon=b64file(os.path.join(ROOT, 'www', 'icon-512.png')), img=b64file(f'{raws[("android", lang)]}/result.png'),
                                          t=html.escape(t), s=html.escape(s), foot=html.escape(CAP[lang]['foot'])))
            pg.wait_for_timeout(250)
            fp = f'{OUT}/play/feature-{lang}.png'
            pg.screenshot(path=fp)
            Image.open(fp).convert('RGB').save(fp)
            pg.close()
        br.close()
    Image.open(os.path.join(ROOT, 'www', 'icon-512.png')).convert('RGBA').resize((512, 512)).save(f'{OUT}/play/icon-512.png')
    json.dump(info, open(f'{OUT}/screens.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(info, indent=1, ensure_ascii=False))
    bad = [k for k, v in info.items() if k.endswith('js_errors') and v]
    bad += [k for k, v in info.items() if k.endswith('/result') and (not v or v.get('state') != 'accepted' or (v.get('level') or 100) >= 35)]
    bad += [k for k, v in info.items() if k.endswith('/quality') and (not v or v.get('state') != 'rejected')]
    if bad:
        print('PROBLEM:', bad)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
