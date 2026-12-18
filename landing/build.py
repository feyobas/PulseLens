"""Tanıtım sayfasını üretir: landing/index.html (Türkçe) ve landing/en.html (İngilizce).

Çalıştır: python3 landing/build.py   (--check: dosyalar güncel değilse hata verir)
Uygulamanın kendisi www/ içinde; Pages iş akışı onu sitenin /app/ yoluna koyar.
"""
import pathlib, sys

HERE = pathlib.Path(__file__).parent
APK = "https://github.com/feyobas/PulseLens/releases/latest/download/PulseLens.apk"
SRC = "https://github.com/feyobas/PulseLens"

# Veri sorumlusu bilgileri. Uygulamadaki VS ile aynı olmalı (www/index.html).
CONTROLLER = {
 "tr": dict(ad="Feyyaz Başaran", adres="Muradiye, Manisa", eposta="feyyazbasaran257@gmail.com", tarih="18 Aralık 2026"),
 "en": dict(ad="Feyyaz Başaran", adres="Muradiye, Manisa, Turkey", eposta="feyyazbasaran257@gmail.com", tarih="18 December 2026"),
}

T = {
 "tr": dict(
  lang="tr", other="en.html", otherName="English", app="app/index.html",
  title="PulseLens · Saatinin EKG'sinden stres seviyesi",
  desc="Apple Watch ya da Galaxy Watch EKG'nden stres seviyeni gösterir. Kendi normalini öğrenir, veriler cihazında kalır.",
  h1="Kalbin bugün ne diyor?",
  lead="PulseLens, akıllı saatinin EKG'sinden ve gün boyu ölçtüğü nabızdan stres seviyeni gösterir: <b>sakin</b>, <b>biraz gergin</b> ya da <b>gergin</b>. Senin normalini öğrenir ve ne yapabileceğini söyler.",
  ctaApp="Tarayıcıda aç", ctaApk="Android uygulamasını indir", apkNote="Android 8 ve üstü · APK",
  iosNote="iPhone sürümü hazırlanıyor.",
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
  foot="Açık kaynak", footApp="Uygulamayı aç", footPriv="Gizlilik ve KVKK", privFile="gizlilik.html", contact="İletişim",
 ),
 "en": dict(
  lang="en", other="index.html", otherName="Türkçe", app="app/en.html",
  title="PulseLens · Stress level from your watch ECG",
  desc="Shows your stress level from your Apple Watch or Galaxy Watch ECG. Learns your normal; your data stays on your device.",
  h1="What is your heart saying today?",
  lead="PulseLens shows your stress level from your smartwatch ECG and the heart rate it measures all day: <b>calm</b>, <b>a bit tense</b> or <b>tense</b>. It learns your normal and tells you what you can do.",
  ctaApp="Open in your browser", ctaApk="Download the Android app", apkNote="Android 8 or later · APK",
  iosNote="The iPhone version is on its way.",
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
  foot="Open source", footApp="Open the app", footPriv="Privacy", privFile="privacy.html", contact="Contact",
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
<footer><span>PulseLens</span><a href="{t['app']}">{t['footApp']}</a><a href="{t['privFile']}">{t['footPriv']}</a><a href="{SRC}">{t['foot']}</a><span>{t['contact']}: {CONTROLLER[L]['eposta']}</span></footer>
</div>
</body>
</html>
"""


# Gizlilik politikası ve KVKK aydınlatma metni (mağaza sayfalarında verilen adres).
# Uygulamanın içindeki metinle (www/index.html, aydinlatmaHTML) aynı bilgileri verir.
PRIV = {
 "tr": dict(
  lang="tr", file="gizlilik.html", other="privacy.html", otherName="English",
  title="PulseLens · Gizlilik politikası ve KVKK aydınlatma metni",
  h1="Gizlilik politikası ve KVKK aydınlatma metni",
  intro="Bu metin PulseLens telefon uygulaması (Android ve iPhone), PulseLens Galaxy Watch uygulaması ve PulseLens web sürümü için geçerlidir. 6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) m.10 kapsamındaki aydınlatma yükümlülüğünü de karşılar.",
  eff="Yürürlük", back="Ana sayfa",
  sec=[
   ("Kısaca", "<ul><li>Hesap yok, sunucu yok. Tüm analiz cihazında yapılır.</li><li>Ölçümlerin ve profilin cihazından çıkmaz; geliştiriciye ya da üçüncü kişilere gönderilmez, satılmaz.</li><li>Analitik aracı kullanılmaz. Telefon uygulamasında Geçmiş ve Profil ekranlarında Google AdMob reklamı gösterilebilir; reklam olup olmayacağını ve kişiselleştirilip kişiselleştirilmeyeceğini sen seçersin. Reklam ağı sağlık verilerini ve profilini hiç görmez.</li><li>Sağlık verilerin yalnızca açık rızan varsa cihazında saklanır. Rıza vermeden de kullanabilirsin.</li><li>PulseLens tıbbi cihaz değildir.</li></ul>"),
   ("Veri sorumlusu", "{ad}<br>Adres: {adres}<br>E-posta: {eposta}"),
   ("İşlenen veriler", "<b>Profil:</b> doğum yılı, cinsiyet, kullandığın saat, isteğe bağlı egzersiz alışkanlığı.<br><b>Sağlık verileri (özel nitelikli kişisel veri):</b> EKG kayıtları, nabız, dinlenik nabız, kalp hızı değişkenliği (HRV), bunlardan hesaplanan stres seviyesi ve ölçütler, ölçüme eklediğin bağlam etiketleri (kahve, spor, az uyku, hastalık, alkol, yoğun gün) ve isteğe bağlı ilaç kullanımı bilgisi.<br>Uygulama ad, e-posta, telefon, kişiler ya da fotoğraf istemez. Reklamla ilgili veriler için aşağıdaki Reklamlar bölümüne bak."),
   ("Verilerin nereden geldiği", "<ul><li>Uygulamaya senin girdiğin bilgiler.</li><li><b>iPhone:</b> izin verdiğinde Apple Sağlık'tan (HealthKit) okunan Apple Watch EKG kayıtları, nabız, dinlenik nabız ve HRV (SDNN).</li><li><b>Android:</b> izin verdiğinde Health Connect'ten okunan nabız, dinlenik nabız ve HRV (RMSSD).</li><li><b>Galaxy Watch:</b> PulseLens Galaxy Watch uygulamasının ölçüp telefonuna gönderdiği EKG kayıtları (saat ile telefon arasında, şifreli).</li><li>Seçtiğin dosyalar (EKG, RR ya da nabız dışa aktarımları).</li></ul>PulseLens bu kaynaklara hiçbir veri yazmaz; yalnızca okur."),
   ("Amaç", "Stres ve kalp hızı değişkenliği analizini yapmak, sonuçları yaşına ve kendi geçmişine göre yorumlamak, geçmiş ölçümlerini ve haftalık eğilimini göstermek. Sağlık verilerin ve profilin reklam, pazarlama, profil çıkarma, kredi ya da sigorta değerlendirmesi için kullanılmaz ve satılmaz."),
   ("Hukuki sebep", "Sağlık verilerin KVKK m.6 uyarınca açık rızana dayanılarak işlenir. Profil bilgilerin, uygulamanın sunduğu hizmetin yerine getirilmesi için gerekli olması nedeniyle (KVKK m.5/2-c) işlenir. Açık rıza vermezsen uygulamayı yine kullanabilirsin; o zaman hiçbir ölçüm saklanmaz. Rızanı istediğin zaman Profil › Gizlilik ve verilerim bölümünden geri çekebilirsin."),
   ("Aktarım", "Ölçümlerin ve profilin cihazından çıkmaz: geliştiriciye, üçüncü kişilere veya yurt dışına aktarılmaz. Uygulama analiz için internete bağlanmaz. Telefon uygulamasındaki reklamlar için aşağıdaki Reklamlar bölümüne bak. Web sürümünü tarayıcıda açtığında sayfa GitHub Pages'ten (GitHub Inc., ABD) yüklenir; GitHub bu sırada IP adresi gibi teknik erişim bilgilerini kendi gizlilik politikasına göre işleyebilir. Ölçümlerin bu sırada gönderilmez. Uygulamayı App Store ya da Google Play'den indirdiğinde, mağazalar indirme ve çökme istatistiklerini kendi politikalarına göre işler; bu bilgiler sağlık verisi içermez."),
   ("Reklamlar (yalnızca telefon uygulaması)", "Telefon uygulamasında Geçmiş ve Profil ekranlarının altında Google AdMob (Google Ireland Ltd. / Google LLC) reklamı gösterilebilir. Ölçüm, sonuç ve nefes ekranlarında reklam yoktur; web sürümünde reklam yoktur.<ul><li><b>Seçim senin:</b> kurulumdan sonra kişiselleştirilmemiş reklamı, kişiselleştirilmiş reklamı ya da hiç reklam görmemeyi seçersin. Seçimini Profil › Gizlilik › Reklam tercihi'nden istediğin zaman değiştirirsin. Seçim yapmazsan ya da reddedersen reklam gösterilmez ve reklam kütüphanesi hiç başlatılmaz.</li><li><b>İşlenen veriler:</b> reklam gösterilirken Google, IP adresi ve buna dayalı yaklaşık konum, cihaz ve uygulama bilgileri, reklam etkileşimleri, tanılama bilgileri ve kişiselleştirilmiş reklam seçtiysen reklam kimliği gibi verileri kendi gizlilik politikasına göre işler.</li><li><b>Sağlık verisi yok:</b> EKG, nabız, HRV, stres sonucu, bağlam etiketleri ve profil bilgilerin reklam ağına hiç verilmez ve reklam seçiminde kullanılmaz.</li><li><b>18 yaş altı:</b> doğum yılına göre 18 yaşından küçüksen kişiselleştirilmiş reklam seçeneği gösterilmez.</li><li><b>Hukuki sebep ve aktarım:</b> reklam verileri açık rızana (KVKK m.5/1) dayanılarak işlenir ve Google'ın ABD'deki sunucularına aktarılabilir (KVKK m.9). iPhone'da kişiselleştirilmiş reklam için ayrıca Apple'ın izleme izni sorulur; vermezsen reklamlar kişiselleştirilmeden gösterilir. AB, AEA, Birleşik Krallık ve İsviçre'de Google'ın onay formu da gösterilir.</li><li><b>Uygunsuz reklam:</b> Profil › Gizlilik › Uygunsuz bir reklamı bildir ile bize yazabilirsin.</li></ul>Google'ın verileri nasıl kullandığı: <a href=\"https://policies.google.com/technologies/partner-sites\">policies.google.com/technologies/partner-sites</a>."),
   ("Apple Sağlık ve Health Connect", "Apple Sağlık (HealthKit) ve Health Connect'ten okunan veriler yalnızca yukarıdaki amaçla, cihazında kullanılır; reklam ya da veri madenciliği için kullanılmaz, üçüncü kişilere verilmez ve iCloud'a yazılmaz. PulseLens'in Health Connect'ten aldığı bilgileri kullanması ve başka uygulamalara aktarması, Sınırlı Kullanım şartları dahil <a href=\"https://support.google.com/googleplay/android-developer/answer/12991134\">Health Connect İzinler Politikası</a>'na uygundur. İzinleri Apple Sağlık ya da Health Connect ayarlarından istediğin zaman kapatabilirsin."),
   ("Saklama ve güvenlik", "Telefon uygulamasında veriler yalnızca cihazında şifreli tutulur (Android: cihaz donanım anahtarıyla AES-256; iPhone: Veri Koruması) ve cihaz yedeklerine dahil edilmez. Web sürümünde tarayıcının bu cihazdaki yerel deposunda tutulur. Son 60 analiz saklanır, eskileri kendiliğinden silinir."),
   ("Silme", "Profil › Gizlilik ve verilerim › <i>Rızamı geri çek ve tüm verilerimi sil</i> ile tüm veriler hemen silinir. Uygulamayı silmek de tüm verileri siler. Sunucuda tutulan bir veri ya da hesap olmadığı için başka bir silme talebi gerekmez."),
   ("Hakların (KVKK m.11)", "Verilerinin işlenip işlenmediğini öğrenme, bilgi isteme, amacını ve amaca uygun kullanılıp kullanılmadığını öğrenme, aktarıldığı kişileri bilme, eksik veya yanlış işlenmişse düzeltilmesini, silinmesini veya yok edilmesini isteme, bu işlemlerin aktarıldığı kişilere bildirilmesini isteme, otomatik analiz sonucuna itiraz etme ve zarara uğrarsan giderilmesini talep etme haklarına sahipsin. Görüntüleme, dışa aktarma ve silme işlemlerini uygulamada kendin yapabilirsin. Diğer taleplerini yukarıdaki e-posta adresine yazılı olarak iletebilirsin; en geç 30 gün içinde ücretsiz yanıtlanır. Kişisel Verileri Koruma Kurulu'na şikâyette bulunma hakkın saklıdır."),
   ("Çocuklar", "PulseLens 13 yaşından küçükler için değildir ve bilerek onlardan veri toplamaz."),
   ("Tıbbi cihaz değildir", "PulseLens bir iyi oluş ve stres farkındalığı aracıdır. Ritim bozukluğu ya da başka bir hastalık aramaz, teşhis koymaz ve tedavi kararı için kullanılmaz. Göğüs ağrısı, nefes darlığı, bayılma hissi ya da geçmeyen çarpıntı varsa 112'yi ara."),
   ("Değişiklikler", "Bu metin değişirse güncel hali bu sayfada yayımlanır ve yürürlük tarihi güncellenir. Önemli değişiklikler uygulama içinde de duyurulur."),
  ]),
 "en": dict(
  lang="en", file="privacy.html", other="gizlilik.html", otherName="Türkçe",
  title="PulseLens · Privacy policy",
  h1="Privacy policy",
  intro="This policy applies to the PulseLens phone app (Android and iPhone), the PulseLens Galaxy Watch app and the PulseLens web version.",
  eff="Effective", back="Home",
  sec=[
   ("In short", "<ul><li>No account, no server. All analysis runs on your device.</li><li>Your measurements and profile never leave your device; they are not sent to the developer or third parties, and never sold.</li><li>No analytics tools. The phone app may show Google AdMob ads on the History and Profile screens; you choose whether you see ads and whether they are personalised. The ad network never sees your health data or profile.</li><li>Health data is stored on your device only if you give explicit consent. You can use the app without it.</li><li>PulseLens is not a medical device.</li></ul>"),
   ("Data controller", "{ad}<br>Address: {adres}<br>E-mail: {eposta}"),
   ("Data processed", "<b>Profile:</b> year of birth, sex, the watch you use, optionally your exercise habit.<br><b>Health data (special category):</b> ECG recordings, heart rate, resting heart rate, heart rate variability (HRV), the stress level and measures calculated from them, context tags you add to a measurement (coffee, exercise, short sleep, illness, alcohol, busy day) and, optionally, whether you take medication.<br>The app does not ask for your name, e-mail, phone number, contacts or photos. For data related to ads, see Ads below."),
   ("Where the data comes from", "<ul><li>Information you enter in the app.</li><li><b>iPhone:</b> when you allow it, Apple Watch ECG recordings, heart rate, resting heart rate and HRV (SDNN) read from Apple Health (HealthKit).</li><li><b>Android:</b> when you allow it, heart rate, resting heart rate and HRV (RMSSD) read from Health Connect.</li><li><b>Galaxy Watch:</b> ECG recordings measured by the PulseLens Galaxy Watch app and sent to your phone (encrypted between watch and phone).</li><li>Files you choose (ECG, RR or heart-rate exports).</li></ul>PulseLens never writes data to these sources; it only reads."),
   ("Purpose", "To analyse stress and heart rate variability, interpret results by your age and your own history, and show your past measurements and weekly trend. Your health data and profile are not used for advertising, marketing, profiling, credit or insurance decisions, and they are never sold."),
   ("Legal basis", "Health data is processed only with your explicit consent. Profile information is processed because it is needed to provide the app's features. If you do not give consent you can still use the app; then no measurement is stored. You can withdraw consent at any time under Profile › Privacy and my data."),
   ("Sharing", "Your measurements and profile do not leave your device: they are not transferred to the developer, to third parties or abroad. The app does not connect to the internet for analysis. For ads in the phone app, see Ads below. When you open the web version, the page is loaded from GitHub Pages (GitHub Inc., USA), which may process technical access data such as your IP address under its own privacy policy. Your measurements are not sent. When you install the app from the App Store or Google Play, those stores process download and crash statistics under their own policies; these contain no health data."),
   ("Ads (phone app only)", "The phone app may show Google AdMob (Google Ireland Ltd. / Google LLC) ads at the bottom of the History and Profile screens. There are no ads on the measurement, result and breathing screens, and none in the web version.<ul><li><b>Your choice:</b> after setup you choose non-personalised ads, personalised ads or no ads at all. You can change this any time under Profile › Privacy › Ad choice. If you make no choice or say no, no ads are shown and the ad library is never started.</li><li><b>Data processed:</b> while showing ads, Google processes data such as your IP address and the approximate location based on it, device and app information, ad interactions, diagnostics and, if you chose personalised ads, your advertising ID, under its own privacy policy.</li><li><b>No health data:</b> your ECGs, heart rate, HRV, stress results, context tags and profile are never given to the ad network and are not used to choose ads.</li><li><b>Under 18:</b> if your year of birth shows you are under 18, the personalised option is not offered.</li><li><b>Legal basis and transfer:</b> ad data is processed with your explicit consent and may be transferred to Google's servers in the USA. On iPhone, Apple's tracking permission is also asked for personalised ads; if you decline, ads are shown without personalisation. In the EU, EEA, UK and Switzerland, Google's consent form is shown as well.</li><li><b>Inappropriate ads:</b> use Profile › Privacy › Report an inappropriate ad to write to us.</li></ul>How Google uses data: <a href=\"https://policies.google.com/technologies/partner-sites\">policies.google.com/technologies/partner-sites</a>."),
   ("Apple Health and Health Connect", "Data read from Apple Health (HealthKit) and Health Connect is used only for the purpose above, on your device. It is not used for advertising or data mining, not shared with third parties and not stored in iCloud. PulseLens's use and transfer to any other app of information received from Health Connect will adhere to the <a href=\"https://support.google.com/googleplay/android-developer/answer/12991134\">Health Connect Permissions policy</a>, including the Limited Use requirements. You can turn off access at any time in Apple Health or Health Connect settings."),
   ("Storage and security", "In the phone app, data is kept encrypted on your device only (Android: AES-256 with a hardware-backed device key; iPhone: Data Protection) and is not included in device backups. In the web version it is kept in the browser's local storage on this device. The last 60 analyses are kept and older ones are deleted automatically."),
   ("Deleting your data", "Profile › Privacy and my data › <i>Withdraw consent and delete all my data</i> deletes everything immediately. Deleting the app also deletes all data. There is no account or server-side data, so no other deletion request is needed."),
   ("Your rights", "You have the right to access, correct and delete your data, to know whether and how it is processed and who it is shared with, to object to a result produced by automated analysis, and to claim compensation if you suffer damage. You can view, export and delete your data yourself in the app. Send other requests in writing to the e-mail address above; they are answered free of charge within 30 days. You also have the right to complain to your data protection authority."),
   ("Children", "PulseLens is not intended for children under 13 and does not knowingly collect their data."),
   ("Not a medical device", "PulseLens is a wellness and stress-awareness tool. It does not look for arrhythmias or any other disease, does not diagnose and is not for treatment decisions. If you have chest pain, shortness of breath, feel faint or have palpitations that do not stop, call your local emergency number."),
   ("Changes", "If this policy changes, the current version is published on this page with a new effective date. Important changes are also announced in the app."),
  ]),
}


def privacy_page(L):
    t, c = PRIV[L], CONTROLLER[L]
    body = "".join(f"<section><h2>{h}</h2><div>{p.format(**c)}</div></section>" for h, p in t["sec"])
    home = "./?site" if L == "tr" else "en.html?site"
    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['title']}</title>
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#0e6b6b">
<link rel="icon" href="app/icon-192.png">
<link rel="alternate" hreflang="tr" href="gizlilik.html">
<link rel="alternate" hreflang="en" href="privacy.html">
<style>{CSS}
.doc{{max-width:760px}}.doc section{{padding:14px 0;border-bottom:1px solid var(--line)}}.doc h2{{font-size:21px;margin:0 0 8px}}.doc ul{{margin:6px 0;padding-left:20px}}.doc p,.doc div{{color:var(--ink)}}</style>
</head>
<body>
<div class="w">
<header><a class="brand" href="{home}"><i>{ICON}</i>PulseLens</a><a href="{t['other']}" hreflang="{'en' if L == 'tr' else 'tr'}">{t['otherName']}</a></header>
<main class="doc">
<h1 style="font-size:clamp(28px,5vw,40px)">{t['h1']}</h1>
<p class="note">{t['eff']}: {c['tarih']}</p>
<p>{t['intro']}</p>
{body}
</main>
<footer><a href="{home}">{t['back']}</a><a href="{SRC}">GitHub</a></footer>
</div>
</body>
</html>
"""


def main():
    check = "--check" in sys.argv
    bad = 0
    for L, f, fn in [("tr", "index.html", page), ("en", "en.html", page), ("tr", "gizlilik.html", privacy_page), ("en", "privacy.html", privacy_page)]:
        out, p = fn(L), HERE / f
        if check:
            if not p.exists() or p.read_text(encoding="utf-8") != out:
                print(f"landing/{f} is stale: run python3 landing/build.py"); bad = 1
        else:
            p.write_text(out, encoding="utf-8")
    en = page("en")
    for L in ("tr", "en"):
        for w in ("aritmi tespit", "teşhis eder", "detects arrhythmia", "diagnoses", "clinically proven", "klinik olarak kanıt"):
            if w in page(L) + privacy_page(L):
                print(f"medical claim '{w}' in landing ({L})"); bad = 1
    if "KVKK" in en:
        print("landing/en.html must not mention KVKK"); bad = 1
    sys.exit(bad)


if __name__ == "__main__":
    main()
