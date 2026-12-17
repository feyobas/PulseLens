"""Tanıtım sayfasını üretir: landing/index.html (Türkçe) ve landing/en.html (İngilizce).

Çalıştır: python3 landing/build.py   (--check: dosyalar güncel değilse hata verir)
Uygulamanın kendisi www/ içinde; Pages iş akışı onu sitenin /app/ yoluna koyar.
"""
import pathlib, sys

HERE = pathlib.Path(__file__).parent
APK = "https://github.com/feyobas/PulseLens/releases/latest/download/PulseLens.apk"
SRC = "https://github.com/feyobas/PulseLens"

T = {
 "tr": dict(
  lang="tr", other="en.html", otherName="English", app="app/index.html",
  title="PulseLens · Saatinin EKG'sinden stres seviyesi",
  desc="Apple Watch ya da Galaxy Watch EKG'nden stres seviyeni gösterir. Kendi normalini öğrenir, veriler cihazında kalır.",
  h1="Kalbin bugün ne diyor?",
  lead="PulseLens, akıllı saatinin EKG'sinden ve gün boyu ölçtüğü nabızdan stres seviyeni gösterir: <b>sakin</b>, <b>biraz gergin</b> ya da <b>gergin</b>. Senin normalini öğrenir ve ne yapabileceğini söyler.",
  ctaApp="Tarayıcıda aç", ctaApk="Android uygulamasını indir", apkNote="Android 8 ve üstü · APK",
  iosNote="iPhone sürümü şimdilik Xcode ile kuruluyor.",
  shotAlt=["Stres seviyesi sonucu: sakin, biraz gergin, gergin", "Haftalık eğilim ve fark edilen örüntüler", "Parazitli kayıt reddedildi ve tekrar ölçme önerileri"],
  shotCap=["Tek bakışta seviye", "Haftalık eğilim", "Kötü kaydı göstermez"],
  fH="Neler yapar?",
  f=[
   ("Saatinle çalışır", "Apple Watch EKG kayıtlarını Sağlık'tan, Galaxy Watch EKG'sini saat uygulamasından alır. Saatin yoksa göğüs bandı ya da RR dosyası da olur."),
   ("Gün boyu izler", "Saatin kendi ölçtüğü dinlenik nabız ve HRV'yi Sağlık ya da Health Connect'ten okur; her gün EKG çekmen gerekmez."),
   ("Senin normalinle karşılaştırır", "Herkesin kalbi farklıdır. Ölçtükçe senin normalini öğrenir ve sonucu ona göre yorumlar."),
   ("Kötü kaydı ayıklar", "Hareket ya da temas sorunu olan kayıtları güvenilir saymaz, kaydetmez ve nasıl tekrar ölçeceğini söyler."),
   ("Bağlamı hesaba katar", "Kahve, spor, az uyku gibi durumları tek dokunuşla işaretlersin; haftalık örüntüleri buna göre gösterir."),
   ("Verin sende kalır", "Hesap yok, sunucu yok. Tüm analiz telefonunda yapılır, kayıtlar şifreli olarak cihazında saklanır."),
  ],
  hH="Nasıl çalışır?",
  h=[("Ölç", "Saatinle 30 saniyelik EKG al ya da saatinin gün boyu ölçümlerini bekle."),
     ("Gör", "PulseLens nabzından ve kalp atımlarının arasındaki küçük farklardan (HRV) stres seviyeni çıkarır; ikisini de kendi normalinle karşılaştırır."),
     ("Yap", "Gerginsen 2 dakikalık nefes egzersizi gibi kısa öneriler alırsın; haftalık eğilimini izlersin.")],
  wH="Ne değildir?",
  w="PulseLens bir iyi oluş ve stres farkındalığı aracıdır. Tıbbi cihaz değildir; ritim bozukluğu ya da başka bir hastalık aramaz, teşhis koymaz ve tedavi kararı için kullanılmaz. Göğüs ağrısı, çarpıntı ya da bayılma gibi şikâyetlerde doktora başvur.",
  foot="Açık kaynak", footApp="Uygulamayı aç",
 ),
 "en": dict(
  lang="en", other="index.html", otherName="Türkçe", app="app/en.html",
  title="PulseLens · Stress level from your watch ECG",
  desc="Shows your stress level from your Apple Watch or Galaxy Watch ECG. Learns your normal; your data stays on your device.",
  h1="What is your heart saying today?",
  lead="PulseLens shows your stress level from your smartwatch ECG and the heart rate it measures all day: <b>calm</b>, <b>a bit tense</b> or <b>tense</b>. It learns your normal and tells you what you can do.",
  ctaApp="Open in your browser", ctaApk="Download the Android app", apkNote="Android 8 or later · APK",
  iosNote="The iPhone version is installed with Xcode for now.",
  shotAlt=["Stress level result: calm, a bit tense, tense", "Weekly trend and noticed patterns", "A noisy recording rejected with tips to measure again"],
  shotCap=["Your level at a glance", "Weekly trend", "Bad recordings are not shown"],
  fH="What it does",
  f=[
   ("Works with your watch", "Reads Apple Watch ECG recordings from Health and Galaxy Watch ECG from the watch app. No watch? A chest strap or RR file works too."),
   ("Follows you all day", "Reads the resting heart rate and HRV your watch measures on its own from Health or Health Connect, so you don't need an ECG every day."),
   ("Compares with your normal", "Every heart is different. The more you measure, the better it learns your normal and reads results against it."),
   ("Filters bad recordings", "Recordings with movement or poor contact are not trusted or saved, and you get tips to measure again."),
   ("Takes context into account", "Tag coffee, exercise or short sleep with one tap; weekly patterns take them into account."),
   ("Your data stays with you", "No account, no server. All analysis runs on your phone, and records are stored encrypted on your device."),
  ],
  hH="How it works",
  h=[("Measure", "Take a 30-second ECG with your watch, or let your watch's all-day readings come in."),
     ("See", "PulseLens reads your stress level from your heart rate and the small differences between heartbeats (HRV), comparing both with your own normal."),
     ("Act", "If you're tense, you get short tips like a 2-minute breathing exercise, and you can follow your weekly trend.")],
  wH="What it is not",
  w="PulseLens is a wellness and stress-awareness tool. It is not a medical device: it does not look for arrhythmias or any other disease, does not diagnose and is not for treatment decisions. See a doctor if you have chest pain, palpitations or fainting.",
  foot="Open source", footApp="Open the app",
 ),
}

ICON = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h4l2-5 4 10 2-5h6"/></svg>'

CSS = """
:root{color-scheme:light dark;--bg:#f3f6f6;--card:#fff;--ink:#0f1f1e;--mute:#56696a;--line:#dce6e5;--acc:#0e6b6b;--chip:#e6f0ef;--onacc:#fff;--ok:#1f8a5b;--amber:#b86e00;--red:#d33a3a}
@media (prefers-color-scheme:dark){:root{--bg:#0a1213;--card:#121c1d;--ink:#e8f0ef;--mute:#94a8a7;--line:#213130;--acc:#4cc3b8;--chip:#18292a;--onacc:#04201f;--ok:#46c98c;--amber:#f0a630;--red:#ff6b6b}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--acc)}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.w{max-width:1040px;margin:0 auto;padding:0 20px}
header{display:flex;align-items:center;justify-content:space-between;padding:18px 0}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:20px;color:var(--ink);text-decoration:none}
.brand i{display:grid;place-items:center;width:36px;height:36px;border-radius:10px;background:var(--acc);color:var(--onacc)}
.hero{display:grid;gap:36px;grid-template-columns:1.1fr .9fr;align-items:center;padding:28px 0 48px}
h1{font-size:clamp(34px,6vw,56px);line-height:1.08;margin:0 0 18px;letter-spacing:-.02em}
.lead{font-size:clamp(18px,2.2vw,21px);color:var(--mute);margin:0 0 28px}
.lead b{color:var(--ink)}
.lv{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 28px;padding:0;list-style:none}
.lv li{display:flex;align-items:center;gap:6px;padding:6px 12px;border-radius:999px;background:var(--card);border:1px solid var(--line);font-weight:700;font-size:15px}
.lv svg{width:18px;height:18px}
.cta{display:flex;gap:12px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:12px 22px;border-radius:14px;font-weight:700;text-decoration:none;border:2px solid var(--acc)}
.pri{background:var(--acc);color:var(--onacc)}
.sec{color:var(--acc);background:transparent}
.note{color:var(--mute);font-size:14px;margin:12px 0 0}
.shots{display:flex;gap:16px;justify-content:center}
.shots figure{margin:0;flex:1;max-width:260px;text-align:center}
.shots img{width:100%;height:auto;border-radius:26px;border:6px solid var(--ink);box-shadow:0 18px 40px rgba(0,0,0,.14);display:block;background:var(--card)}
.shots figcaption{font-size:14px;color:var(--mute);margin-top:10px;font-weight:600}
.hero .shots figure:nth-child(n+2){display:none}
.gal{padding:8px 0 40px}
.gal .shots figure:first-child{display:none}
section{padding:40px 0}
h2{font-size:clamp(26px,3.5vw,34px);margin:0 0 22px;letter-spacing:-.01em}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px}
.card h3{margin:0 0 6px;font-size:19px}
.card p{margin:0;color:var(--mute)}
ol.steps{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px;counter-reset:s}
ol.steps li{counter-increment:s}
ol.steps li::before{content:counter(s);display:grid;place-items:center;width:36px;height:36px;border-radius:50%;background:var(--chip);color:var(--acc);font-weight:800;margin-bottom:10px}
.warn{border-left:5px solid var(--amber)}
footer{border-top:1px solid var(--line);padding:24px 0 40px;color:var(--mute);font-size:15px;display:flex;gap:18px;flex-wrap:wrap}
@media (max-width:820px){.hero{grid-template-columns:1fr}.grid,ol.steps{grid-template-columns:1fr}.hero .shots figure:first-child{max-width:240px}}
@media (max-width:520px){.gal .shots{flex-direction:column;align-items:center}.gal .shots figure{max-width:260px;width:100%}}
"""

LVI = {
 'ok': '<svg viewBox="0 0 24 24" fill="none" stroke="var(--ok)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.6 2.6L16 9.8"/></svg>',
 'amber': '<svg viewBox="0 0 24 24" fill="none" stroke="var(--amber)" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12h8"/></svg>',
 'red': '<svg viewBox="0 0 24 24" fill="none" stroke="var(--red)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 2.5 20h19z"/><path d="M12 10v4M12 17.2v.1"/></svg>',
}
LVT = {"tr": ["Sakin", "Biraz gergin", "Gergin"], "en": ["Calm", "A bit tense", "Tense"]}

# Uygulamayı ana ekrana eklemiş ya da daha önce kullanmış birini doğrudan uygulamaya gönder.
# (Uygulama eskiden sitenin kök adresindeydi; eski kısayollar burada açılır.)
REDIRECT = """<script>(()=>{const q=new URLSearchParams(location.search);if(q.has('site'))return;let used=false;try{used=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;for(let i=0;!used&&i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k.startsWith('pulselens.'))used=true}}catch(e){}let l=null;try{l=localStorage.getItem('pulselens-lang')}catch(e){}const w=l||(/^tr\\b/i.test(navigator.language||'')?'tr':'en'),f=w==='en'?'en.html':'index.html';if(used)location.replace('app/'+f+location.search+location.hash);else if(w!==document.documentElement.lang)location.replace(f)})();</script>"""


def page(L):
    t = T[L]
    shots = "".join(
        f'<figure><img src="img/{L}-{n}.webp" width="780" height="1538" loading="{"eager" if i == 0 else "lazy"}" alt="{t["shotAlt"][i]}"><figcaption>{t["shotCap"][i]}</figcaption></figure>'
        for i, n in enumerate(["result", "history", "quality"]))
    lv = "".join(f"<li>{LVI[k]}{LVT[L][i]}</li>" for i, k in enumerate(["ok", "amber", "red"]))
    feats = "".join(f'<div class="card"><h3>{h}</h3><p>{p}</p></div>' for h, p in t["f"])
    steps = "".join(f'<li class="card"><h3>{h}</h3><p>{p}</p></li>' for h, p in t["h"])
    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{REDIRECT}
<title>{t['title']}</title>
<meta name="description" content="{t['desc']}">
<meta property="og:title" content="{t['title']}">
<meta property="og:description" content="{t['desc']}">
<meta property="og:image" content="img/{L}-result.webp">
<meta name="theme-color" content="#0e6b6b">
<link rel="icon" href="app/icon-192.png">
<link rel="apple-touch-icon" href="app/apple-touch-icon.png">
<link rel="alternate" hreflang="tr" href="index.html">
<link rel="alternate" hreflang="en" href="en.html">
<style>{CSS}</style>
</head>
<body>
<div class="w">
<header><a class="brand" href="./{'' if L == 'tr' else 'en.html'}?site"><i>{ICON}</i>PulseLens</a><a href="{t['other']}?site" hreflang="{'en' if L == 'tr' else 'tr'}" onclick="try{{localStorage.setItem('pulselens-lang','{'en' if L == 'tr' else 'tr'}')}}catch(e){{}}">{t['otherName']}</a></header>
<main>
<div class="hero">
<div>
<h1>{t['h1']}</h1>
<p class="lead">{t['lead']}</p>
<ul class="lv" aria-label="{'Seviyeler' if L == 'tr' else 'Levels'}">{lv}</ul>
<div class="cta"><a class="btn pri" href="{t['app']}">{t['ctaApp']}</a><a class="btn sec" href="{APK}">{t['ctaApk']}</a></div>
<p class="note">{t['apkNote']} · {t['iosNote']}</p>
</div>
<div class="shots">{shots}</div>
</div>
<div class="gal"><div class="shots">{shots}</div></div>
<section><h2>{t['fH']}</h2><div class="grid">{feats}</div></section>
<section><h2>{t['hH']}</h2><ol class="steps">{steps}</ol></section>
<section><div class="card warn"><h3>{t['wH']}</h3><p>{t['w']}</p></div></section>
</main>
<footer><span>PulseLens</span><a href="{t['app']}">{t['footApp']}</a><a href="{SRC}">{t['foot']}</a></footer>
</div>
</body>
</html>
"""


def main():
    check = "--check" in sys.argv
    bad = 0
    for L, f in [("tr", "index.html"), ("en", "en.html")]:
        out, p = page(L), HERE / f
        if check:
            if not p.exists() or p.read_text(encoding="utf-8") != out:
                print(f"landing/{f} is stale: run python3 landing/build.py"); bad = 1
        else:
            p.write_text(out, encoding="utf-8")
    en = page("en")
    if "KVKK" in en:
        print("landing/en.html must not mention KVKK"); bad = 1
    sys.exit(bad)


if __name__ == "__main__":
    main()
