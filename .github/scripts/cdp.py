# Drives the app's WebView over Chrome DevTools Protocol (debug builds only).
import json, sys, time, urllib.request, websocket
def page():
    for _ in range(30):
        try:
            tabs = json.load(urllib.request.urlopen('http://127.0.0.1:9222/json'))
            for t in tabs:
                if t.get('type') == 'page' and 'webSocketDebuggerUrl' in t: return t['webSocketDebuggerUrl']
        except Exception as e: pass
        time.sleep(1)
    raise SystemExit('WebView bulunamadi')
ws = websocket.create_connection(page(), timeout=30, suppress_origin=True); n = [0]
def ev(expr):
    n[0] += 1; ws.send(json.dumps({'id': n[0], 'method': 'Runtime.evaluate', 'params': {'expression': expr, 'returnByValue': True, 'awaitPromise': True}}))
    while True:
        r = json.loads(ws.recv())
        if r.get('id') == n[0]: return r.get('result', {}).get('result', {}).get('value')
def wait(expr, sec=30):
    for _ in range(sec * 2):
        v = ev(expr)
        if v: return v
        time.sleep(.5)
    return None
step = sys.argv[1]
if step == 'list':
    print('PLUGIN:', ev("JSON.stringify((window.Capacitor&&Capacitor.PluginHeaders||[]).map(h=>h.name))"))
    print('JS_HATALARI:', ev("JSON.stringify(window.__errs||[])"))
    # walk through onboarding like a user: consent + profile
    print('KURULUM:', ev("(()=>{const q=s=>document.querySelector(s);q('[data-go=\"2\"]').click();q('#rz').click();q('#rzOk').click();q('#pBy').value='1995';q('[data-k=sex] [data-v=m]').click();q('#pSave').click();return q('#onb').className||'kapandi'})()"))
    k = wait("(()=>{const c=document.querySelector('#watchCard');return c&&!c.hidden&&document.querySelector('#wList [data-ecg]')?c.innerText:null})()")
    print('KART:', k)
    if not k: sys.exit(1)
elif step == 'open':
    ev("document.querySelector('#wList [data-ecg]').click()")
    r = wait("(()=>{const r=window.__pulselens&&__pulselens.S.res;return r?JSON.stringify({ad:r.name,fs:r.fs,atim:r.m.beats,nabiz:Math.round(r.m.hr),rmssd:Math.round(r.m.rmssd),stres:r.ml&&r.ml.score,mod:r.ml&&(r.ml.personal?'kisisel':'genel'),kural:r.sc.val}):null})()", 40)
    print('SONUC:', r); print('HATA:', ev("document.querySelector('#err').innerText")); print('JS_HATALARI:', ev("JSON.stringify(window.__errs||[])"))
    if not r: sys.exit(1)
    time.sleep(2)
    sec = ev("Capacitor.nativePromise('PulseLensHealth','secureLoad',{}).then(r=>{const d=JSON.parse(r.data||'{}');return JSON.stringify({sifreli_dosya:r.exists,riza:!!d['pulselens.consent'],profil:d['pulselens.profile'],analiz_sayisi:JSON.parse(d['pulselens.history.v1']||'[]').length})})")
    print('SIFRELI_DEPO:', sec)
    if not sec or '"analiz_sayisi":0' in sec: sys.exit(1)
