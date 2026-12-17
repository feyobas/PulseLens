# Google Play: mağaza bilgileri ve formların cevapları

Bu dosya Play Console'da dolduracağın her alanın hazır metnini ve cevabını içerir. Kopyala, yapıştır.
Sıralı adımlar için önce [yayin-kontrol-listesi.md](../yayin-kontrol-listesi.md) dosyasına bak.

Paket adı: `com.feyobas.pulselens` · Kategori: **Sağlık ve Fitness** · Etiketler: Stres, Nefes, Kalp sağlığı takibi yerine **"Sağlıklı yaşam"** ve **"Stres yönetimi"** benzeri etiketler seç.

Gizlilik politikası adresi: `https://feyobas.github.io/PulseLens/gizlilik.html` (İngilizce: `privacy.html`)

> Kural: Hiçbir metinde "teşhis", "aritmi", "AFib", "kalp hastalığı", "tedavi" gibi tıbbi iddia yok. PulseLens bir iyi oluş ve stres farkındalığı uygulamasıdır. Bu çizgiyi korumak, tıbbi cihaz mevzuatına girmemek için gerekli.

## 1. Mağaza kaydı (Ana mağaza girişi)

### Türkçe (tr-TR, varsayılan dil)

**Uygulama adı** (en çok 30 karakter)
```
PulseLens: Stres ve HRV
```

**Kısa açıklama** (en çok 80 karakter)
```
Saatinin EKG'si ve nabzından stres seviyeni gör, kendi normalinle kıyasla.
```

**Tam açıklama** (en çok 4000 karakter)
```
PulseLens, akıllı saatinin kaydettiği verilerden stres seviyeni sade bir dille gösterir: sakin, biraz gergin ya da gergin.

NASIL ÇALIŞIR
• 30 saniyelik saat EKG'sindeki her atımı bulur, atımlar arasındaki sürelerin ne kadar değiştiğine (kalp hızı değişkenliği, HRV) ve nabzına bakar.
• Sonucu senin kendi normalinle karşılaştırır. Birkaç temiz ölçümden sonra eşikler sana göre ayarlanır.
• Gün boyu kartı, saatinin zaten ölçtüğü nabız, dinlenik nabız ve HRV değerlerini Health Connect üzerinden okur ve günlük bir özet çıkarır.

ÖLÇÜM KALİTESİ
• Hareketli, parazitli ya da kesintili kayıtları ayırır ve kaydetmez. Neden olduğunu ve nasıl tekrar ölçeceğini söyler.
• Sağ bilekte ters gelen sinyali kendiliğinden düzeltir.

GEÇMİŞ VE EĞİLİM
• Haftalık özet: kaç ölçümün sakin, biraz gergin ya da gergin çıktığı.
• Kahve, spor, az uyku gibi bağlam etiketleri ve günün saatine göre fark edilen örüntüler.

HEMEN YAPABİLECEĞİN ŞEYLER
• Gergin çıktığında 2 dakikalık nefes egzersizi ve kısa öneriler.

UZMAN GÖRÜNÜMÜ
• SDNN, RMSSD, pNN50, LF/HF ve toplam güç gibi HRV göstergeleri, sinyal grafiği ve teknik ayrıntılar.

GİZLİLİK
• Hesap yok, reklam yok, sunucu yok. Ölçümlerin yalnızca telefonunda saklanır ve hiçbir yere gönderilmez.
• Verilerini istediğin an uygulamanın içinden silebilirsin.

SAATLER
• Health Connect'e veri yazan saatler (Samsung Health ile Galaxy Watch dahil): gün boyu nabız ve HRV.
• EKG dosyası içe aktarma: Apple Sağlık dışa aktarımı, Samsung ve diğer saatlerin CSV kayıtları.

ÖNEMLİ
PulseLens bir iyi oluş ve stres farkındalığı uygulamasıdır. Tıbbi cihaz değildir, hastalık aramaz, teşhis koymaz ve tedavi önermez. Sağlığınla ilgili bir endişen varsa bir sağlık profesyoneline danış.
```

### İngilizce (en-US)

**App name**
```
PulseLens: Stress and HRV
```

**Short description**
```
See your stress level from your watch ECG and heart rate, against your normal.
```

**Full description**
```
PulseLens shows your stress level from the data your smartwatch records, in plain words: calm, a bit tense or tense.

HOW IT WORKS
• Finds every beat in a 30-second watch ECG and looks at how much the time between beats varies (heart rate variability, HRV) and at your heart rate.
• Compares the result with your own normal. After a few clean measurements the thresholds adjust to you.
• The all-day card reads the heart rate, resting heart rate and HRV your watch already measures through Health Connect and gives you a daily summary.

MEASUREMENT QUALITY
• Moving, noisy or broken recordings are flagged and not saved. You see why and how to measure again.
• A signal that comes in upside down from the right wrist is corrected automatically.

HISTORY AND TRENDS
• Weekly summary: how many measurements were calm, a bit tense or tense.
• Context tags such as coffee, exercise or short sleep, and patterns by time of day.

THINGS YOU CAN DO RIGHT AWAY
• A 2-minute breathing exercise and short tips when you come out tense.

EXPERT VIEW
• HRV measures such as SDNN, RMSSD, pNN50, LF/HF and total power, the signal chart and technical details.

PRIVACY
• No account, no ads, no server. Your measurements are stored only on your phone and are never sent anywhere.
• You can delete your data at any time from inside the app.

WATCHES
• Watches that write to Health Connect (including Galaxy Watch through Samsung Health): all-day heart rate and HRV.
• ECG file import: Apple Health export, Samsung and other watch CSV recordings.

IMPORTANT
PulseLens is a wellbeing and stress awareness app. It is not a medical device, does not look for any disease, does not diagnose and does not suggest treatment. If you are worried about your health, talk to a healthcare professional.
```

> Galaxy Watch'taki **PulseLens EKG** saat uygulaması Samsung ortaklık onayı olmadan Play'de dağıtılamaz. Bu yüzden metinlerde saatte EKG ölçümünü vaat etmedim; onay gelince "Galaxy Watch4 ve üstünde saatten 30 sn EKG" satırını ekleriz.

### Görseller
Hepsi repoda hazır: `store/screenshots/play/`
- **Uygulama simgesi:** `icon-512.png` (512 x 512)
- **Öne çıkan görsel:** `feature-tr.png` ve `feature-en.png` (1024 x 500)
- **Telefon ekran görüntüleri:** `tr/01..05-*.png` ve `en/01..05-*.png` (1080 x 1920)
- Tablet ve saat ekran görüntüsü gerekmez (uygulamayı tabletlere ayrıca hedeflemiyoruz).

Görüntüler uygulamanın kendisinden, simüle saat verisiyle otomatik çekilir (`Mağaza ekran görüntüleri` iş akışı).

## 2. Uygulama içeriği (App content) formları

### Gizlilik politikası
`https://feyobas.github.io/PulseLens/gizlilik.html`

### Reklamlar
**Hayır**, uygulamada reklam yok.

### Uygulama erişimi
**Tüm işlevler özel erişim gerektirmeden kullanılabilir.** Hesap ya da giriş yok. (İnceleme ekibi saat olmadan da deneyebilir: kurulumdaki saat sorusunda "Saatim yok" seçilince ana ekranda "Örnek ölçüm" ve nefes egzersizi çıkar.)

### İçerik derecelendirmesi (IARC anketi)
- Kategori: **Diğer tüm uygulama türleri** (oyun, sosyal ya da haber değil)
- Şiddet, cinsellik, küfür, uyuşturucu, kumar: **Hayır**
- Kullanıcılar birbiriyle etkileşir mi / içerik paylaşır mı: **Hayır**
- Kullanıcının konumunu paylaşır mı: **Hayır**
- Dijital ürün satın alma: **Hayır**
- Beklenen sonuç: tüm yaşlar için uygun derece (ör. PEGI 3 / Herkes).

### Hedef kitle ve içerik
- Önerim: **18 ve üzeri**. Uygulama 13 yaş altını zaten kabul etmiyor; 18+ seçmek çocuk ve aile politikalarının ek şartlarını devreden çıkarır.
- Uygulama çocuklara hitap ediyor mu: **Hayır**.

### Haber uygulaması
**Hayır.**

### Sağlık uygulamaları beyanı (Health apps declaration)
Sağlık ve Fitness kategorisindeki her uygulama doldurur.
- Uygulamanın sağlık özellikleri: **Stres yönetimi / rahatlama ve zihinsel iyi oluş**, **Fitness ve iyi oluş takibi** (nabız, HRV). Varsa "Sağlık araştırması", "Tıbbi cihaz", "Hastalık yönetimi" gibi seçenekleri **seçme**.
- Uygulama tıbbi cihaz mı ya da bir düzenleyici kurumdan onay aldı mı: **Hayır**.
- Uygulama açıklamasında "tıbbi cihaz değildir" uyarısı var (yukarıdaki metinlerin son paragrafı).

### Health Connect izinleri beyanı
Play Console › Uygulama içeriği › **Health Connect** (ya da "Sağlık izinleri"). Uygulamanın istediği izinler ve gerekçeleri:

| İzin | Neden gerekli (forma yapıştır) |
|---|---|
| `READ_HEART_RATE` (Nabız) | Saatin gün içinde ölçtüğü nabzı okuyup günlük stres özetini ve kullanıcının kişisel normalini hesaplamak için. |
| `READ_RESTING_HEART_RATE` (Dinlenik nabız) | Dinlenik nabzın kişinin kendi normaline göre yükselip yükselmediğini göstermek için; stres ve toparlanma özetinin parçası. |
| `READ_HEART_RATE_VARIABILITY` (HRV, RMSSD) | Kalp hızı değişkenliği stres ve toparlanmanın temel göstergesi; günlük özet ve kişisel eşikler için. |

İngilizce gerekçeler:
- Heart rate: *Reads the heart rate the watch records during the day to build the daily stress summary and the user's personal normal.*
- Resting heart rate: *Shows whether resting heart rate is above the user's own normal, as part of the stress and recovery summary.*
- Heart rate variability: *HRV is the main measure of stress and recovery; used for the daily summary and personal thresholds.*

Diğer cevaplar:
- Uygulama Health Connect'e **veri yazmıyor**, yalnızca okuyor.
- Arka planda okuma (`READ_HEALTH_DATA_IN_BACKGROUND`) ve 30 günden eski geçmiş (`READ_HEALTH_DATA_HISTORY`) **istenmiyor**.
- Veriler cihazdan çıkmıyor, reklam ya da satış için kullanılmıyor, üçüncü kişiyle paylaşılmıyor. Gizlilik politikasında Health Connect için "Sınırlı Kullanım" bölümü var.
- Uygulamada izin gerekçesi ekranı var (Health Connect'in "izin kullanımını göster" bağlantısı gizlilik politikasına götürür).

### Veri güvenliği (Data safety)
Uygulama hiçbir veriyi cihazdan dışarı göndermiyor (sunucu yok, analiz aracı yok, reklam SDK'sı yok, çökme raporu servisi yok). Bu yüzden cevaplar:

1. **Uygulamanız gerekli kullanıcı veri türlerinden herhangi birini topluyor ya da paylaşıyor mu?** → **Hayır**
   (Google'ın tanımına göre yalnızca cihazda işlenen ve cihazdan çıkmayan veri "toplanan veri" sayılmaz.)
2. Bu cevapla form "Veri toplanmıyor, paylaşılmıyor" özetini gösterir. Şifreleme ve silme talebi soruları bu durumda sorulmaz.
3. İsteğe bağlı rozet: "Bağımsız güvenlik incelemesi" **yok**, işaretleme.

> Bir gün çökme raporu, analiz ya da bulut yedeği eklenirse bu form ve gizlilik politikası birlikte güncellenmeli.

### Devlet uygulaması, finans, VPN, Kovid
Hepsi **Hayır**.

## 3. İmzalama ve sürüm dosyası

- Play'e yüklenen dosya **AAB**: `PulseLens-play.aab`. `main`'e her birleştirmede `APK derle ve yayınla` iş akışı GitHub Releases'e koyar (imza anahtarı repoda kayıtlıysa).
- Sürüm kodu (versionCode) iş akışının çalışma numarasıdır, her sürümde kendiliğinden artar; Play aynı kodu iki kez kabul etmez.
- **Play Uygulama İmzalama** (Play App Signing) açık olacak. İlk yüklemede Play senden bir anahtar seçmeni ister:
  - Önerim: **"Google bir anahtar oluştursun"** ve mevcut keystore'umuz **yükleme anahtarı** (upload key) olarak kalsın.
  - Not: Play'den kurulan uygulama Google'ın anahtarıyla imzalanır. GitHub'dan APK ile kurulmuş bir sürümün üzerine Play sürümü kurulamaz; önce eskisini kaldırmak gerekir (veriler telefonda olduğu için kaldırınca silinir; gerekirse uygulamadaki dışa aktarımı kullan).
- Hedef API düzeyi **36** (Ağustos 2026'dan beri yeni uygulamalar için zorunlu alt sınır 35'in üstü).

## 4. Test kanalı şartı (yeni kişisel hesaplar)
Kasım 2023'ten sonra açılan **kişisel** geliştirici hesaplarında, üretime çıkmadan önce **kapalı testte en az 12 test kullanıcısının 14 gün boyunca** uygulamaya katılmış olması gerekir. Sonra Play Console "Üretim erişimi için başvur" düğmesini açar. Plan:
1. Kapalı test kanalı oluştur, test kullanıcılarının Gmail adreslerini listeye ekle.
2. Katılım bağlantısını gönder; her biri bağlantıyla katılıp uygulamayı kursun.
3. 14 gün dolunca üretim erişimi başvurusundaki kısa soruları cevapla (test sürecinde ne öğrendin, ne düzelttin).
