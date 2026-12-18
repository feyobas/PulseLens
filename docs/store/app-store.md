# App Store: mağaza bilgileri ve formların cevapları

TestFlight kurulumu (sertifika, API anahtarı, GitHub gizli anahtarları) için: [ios-testflight.md](../ios-testflight.md).
Bu dosya App Store Connect'te yayın sayfasında dolduracağın alanları içerir.

Paket kimliği (Bundle ID): `com.feyobas.pulselens` · Cihaz: **yalnızca iPhone** · Birincil kategori: **Sağlık ve Fitness** · İkincil: **Yaşam Tarzı** (isteğe bağlı)

Gizlilik politikası adresi: `https://feyobas.github.io/PulseLens/gizlilik.html` (İngilizce sayfa için `privacy.html`)
Destek adresi (Support URL): `https://feyobas.github.io/PulseLens/` (sayfanın altında iletişim e-postası var; veri sorumlusu e-postasını doldurunca görünür)

> Kural: Hiçbir metinde "teşhis", "aritmi", "AFib", "kalp hastalığı", "tedavi" gibi tıbbi iddia yok. Apple, sağlık iddiası taşıyan uygulamalardan düzenleyici onay belgesi ister; biz iyi oluş ve stres farkındalığı olarak kalıyoruz.

## 1. Uygulama bilgileri

### Türkçe

**Ad** (30 karakter)
```
PulseLens: Stres ve HRV
```

**Alt başlık** (30 karakter)
```
Saatinden stres seviyen
```

**Tanıtım metni** (170 karakter, inceleme gerektirmeden değiştirilebilir)
```
Apple Watch EKG'n ve nabzınla stres seviyeni sakin, biraz gergin ya da gergin olarak gör. Kendi normalinle kıyasla. Hesap yok, sağlık verilerin iPhone'unda kalır.
```

**Açıklama**
```
PulseLens, Apple Watch'unun kaydettiği verilerden stres seviyeni sade bir dille gösterir: sakin, biraz gergin ya da gergin.

NASIL ÇALIŞIR
• Saatteki EKG uygulamasıyla aldığın 30 saniyelik kayıtları Sağlık'tan okur, her atımı bulur ve atımlar arasındaki sürelerin ne kadar değiştiğine (kalp hızı değişkenliği, HRV) ve nabzına bakar.
• Sonucu senin kendi normalinle karşılaştırır. Saatinin gün boyu ölçtüğü nabız ve HRV sayesinde kişisel normalin baştan hazır olur.
• Gün boyu kartı nabız, dinlenik nabız ve HRV'nden günlük bir özet çıkarır.

ÖLÇÜM KALİTESİ
• Hareketli, parazitli ya da kesintili kayıtları ayırır ve kaydetmez. Neden olduğunu ve nasıl tekrar ölçeceğini söyler.

GEÇMİŞ VE EĞİLİM
• Haftalık özet ve kahve, spor, az uyku gibi bağlam etiketlerine göre fark edilen örüntüler.

HEMEN YAPABİLECEĞİN ŞEYLER
• Gergin çıktığında 2 dakikalık nefes egzersizi ve kısa öneriler.

UZMAN GÖRÜNÜMÜ
• SDNN, RMSSD, pNN50, LF/HF ve toplam güç gibi HRV göstergeleri ve sinyal grafiği.

GİZLİLİK
• Hesap yok, sunucu yok. Sağlık verilerin yalnızca iPhone'unda işlenir ve hiçbir yere gönderilmez. PulseLens Sağlık'a veri yazmaz, yalnızca okur.
• Uygulamada Geçmiş ve Profil ekranlarının altında küçük bir reklam şeridi olabilir. Ölçüm ve sonuç ekranlarında reklam yok. Reklamı kişiselleştirmeden görmeyi ya da hiç görmemeyi sen seçersin; reklam ağı sağlık verilerini hiç görmez.

ÖNEMLİ
PulseLens bir iyi oluş ve stres farkındalığı uygulamasıdır. Tıbbi cihaz değildir, hastalık aramaz, teşhis koymaz ve tedavi önermez. Sağlığınla ilgili bir endişen varsa bir sağlık profesyoneline danış.
```

**Anahtar kelimeler** (100 karakter, virgülle, boşluksuz)
```
stres,hrv,nabız,kalp hızı,ekg,apple watch,nefes,rahatlama,iyi oluş,dinlenik nabız,rmssd
```

### İngilizce (English, U.S.)

**Name:** `PulseLens: Stress and HRV`
**Subtitle:** `Your stress from your watch`

**Promotional text**
```
See your stress level from your Apple Watch ECG and heart rate as calm, a bit tense or tense. Compare with your own normal. No account; your health data stays on your iPhone.
```

**Description**
```
PulseLens shows your stress level from the data your Apple Watch records, in plain words: calm, a bit tense or tense.

HOW IT WORKS
• Reads the 30-second recordings you take with the ECG app on your watch from Health, finds every beat and looks at how much the time between beats varies (heart rate variability, HRV) and at your heart rate.
• Compares the result with your own normal. Thanks to the heart rate and HRV your watch measures all day, your personal normal is ready from the start.
• The all-day card gives you a daily summary of heart rate, resting heart rate and HRV.

MEASUREMENT QUALITY
• Moving, noisy or broken recordings are flagged and not saved. You see why and how to measure again.

HISTORY AND TRENDS
• Weekly summary and patterns by context tags such as coffee, exercise or short sleep.

THINGS YOU CAN DO RIGHT AWAY
• A 2-minute breathing exercise and short tips when you come out tense.

EXPERT VIEW
• HRV measures such as SDNN, RMSSD, pNN50, LF/HF and total power, and the signal chart.

PRIVACY
• No account, no server. Your health data is processed only on your iPhone and is never sent anywhere. PulseLens only reads from Health and never writes to it.
• A small ad banner may appear at the bottom of the History and Profile screens. There are no ads on the measurement and result screens. You choose non-personalised ads or no ads at all; the ad network never sees your health data.

IMPORTANT
PulseLens is a wellbeing and stress awareness app. It is not a medical device, does not look for any disease, does not diagnose and does not suggest treatment. If you are worried about your health, talk to a healthcare professional.
```

**Keywords**
```
stress,hrv,heart rate,ecg,apple watch,breathing,relax,wellbeing,resting heart rate,rmssd,calm
```

### Ekran görüntüleri
`store/screenshots/appstore/tr/` ve `store/screenshots/appstore/en/`: beşer tane, **1320 x 2868** (6,9 inç iPhone). App Store Connect küçük ekranlar için bunları kendisi küçültür; başka boyut yüklemen gerekmez.

## 2. Uygulama Gizliliği (App Privacy)

> **Reklamlı sürümden itibaren geçerli.** 1.0.23 (17) ve öncesi reklamsız: o sürüm için cevap "Data Not Collected" olarak kalır. Reklamlı ilk derlemeyi incelemeye göndermeden önce bu bölümü App Store Connect'te güncelle. Uygulama Gizliliği uygulamanın tamamı için tek form; güncel sürüm reklamlı olunca cevaplar bunlar olmalı.

Sağlık verileri (EKG, nabız, HRV), profil ve ölçümler hâlâ cihazdan çıkmıyor; aşağıdaki veriler yalnızca **Google Mobile Ads SDK** (AdMob) üzerinden, reklam gösterilirken Google'a gider. Kullanıcı "Reklam istemiyorum" derse SDK hiç başlatılmaz.

**Veri toplanıyor mu?** → **Evet**. Seçilecek türler (Google'ın AdMob için Apple gizlilik rehberine göre):

| Veri türü | Amaç | Kimliğe bağlı mı | İzleme (tracking) için mi |
|---|---|---|---|
| Kimlik › **Cihaz kimliği** (IDFA, yalnızca izin verilirse) | Üçüncü taraf reklam, Analiz | Hayır | **Evet** |
| Kullanım verisi › **Reklam verisi** | Üçüncü taraf reklam, Analiz | Hayır | **Evet** |
| Kullanım verisi › **Ürün etkileşimi** | Üçüncü taraf reklam, Analiz | Hayır | Hayır |
| Konum › **Yaklaşık konum** (IP'den) | Üçüncü taraf reklam, Analiz | Hayır | Hayır |
| Tanılama › **Çökme verisi**, **Performans verisi**, **Diğer tanılama verisi** | Üçüncü taraf reklam, Analiz | Hayır | Hayır |

- "İzleme" cevabı Evet olduğu için uygulama **ATT** (izleme izni) sorar; yalnızca kullanıcı kişiselleştirilmiş reklamı seçtiyse ve yalnızca iOS'ta. İzin verilmezse reklamlar kişiselleştirilmeden gösterilir. İzin metni `Info.plist` › `NSUserTrackingUsageDescription`.
- **Sağlık ve Fitness** veri türü **seçilmez**: HealthKit verisi uygulamadan çıkmıyor ve reklam ağına hiç verilmiyor (Apple yönergesi 5.1.3).
- Hesap olmadığı için "kimliğe bağlı" cevaplarının hepsi Hayır.
- Göndermeden önce Google'ın güncel "Apple App Store privacy details" sayfasına bir kez bak; Google SDK sürümüyle listeyi değiştirebilir.

## 3. Yaş derecelendirmesi
Anketteki her içerik sorusuna (şiddet, cinsellik, küfür, kumar, uyuşturucu, korku) **Yok**.
- **Reklam (Advertising) sorusu:** 1.0.23 (17) için **Hayır** olarak kaldı (o derlemede reklam yok). Reklamlı ilk sürümü incelemeye gönderirken **Evet** yap.
- Reklamlar yaş derecesine uygun tutulur: kod AdMob'a en düşük içerik düzeyini (**G, genel izleyici**) istiyor. AdMob panelinde de hassas kategorileri kapat (kontrol listesine bak). Kullanıcı uygunsuz bir reklamı Profil › Gizlilik › "Uygunsuz bir reklamı bildir" ile e-postayla bildirebilir (yönerge 2.5.18).
- "Tıbbi ya da tedavi bilgisi" sorusu: **Yok**. Uygulama tıbbi bilgi ya da tedavi önerisi vermiyor; nefes egzersizi ve genel iyi oluş önerileri bu kapsamda değil.
- Kullanıcı tarafından oluşturulan içerik, sınırsız web erişimi: **Hayır**.
- Beklenen sonuç: **4+**.

## 4. HealthKit
- Yetenek (capability): HealthKit açık (`App.entitlements`). Klinik kayıtlar (Clinical Health Records) ve arka plan teslimi **kapalı**.
- İzin metni (`Info.plist`, `NSHealthShareUsageDescription`), TR ve EN birlikte:
  *PulseLens reads the ECGs, heart rate, resting heart rate and heart rate variability your Apple Watch records to show your stress level. Everything stays on this iPhone.* / *PulseLens, stres seviyeni göstermek için Apple Watch'un kaydettiği EKG, nabız, dinlenik nabız ve kalp hızı değişkenliğini okur. Hepsi bu iPhone'da kalır.*
- Uygulama Sağlık'a yazmıyor. App Store Connect HealthKit uygulamalarında `NSHealthUpdateUsageDescription` istediği için bu anahtar "yalnızca okur, yazmaz" metniyle duruyor.
- HealthKit verisi reklamda kullanılmaz ve reklam ağına gitmez. Reklam kodu ölçüm verisine hiç dokunmuyor; bunu web testi her derlemede denetliyor.
- `UIRequiredDeviceCapabilities` içinde `healthkit` var: HealthKit olmayan cihazlar (iPad gibi) uygulamayı göremez. Hedef cihaz yalnızca iPhone.

## 5. İnceleme notları (App Review Information › Notes)
Giriş bilgisi gerekmez ("Sign-in required" işaretsiz). Notlar alanına yapıştır:

```
PulseLens is a wellbeing and stress awareness app. It is not a medical device and makes no diagnostic claims.

No account or sign-in. All data stays on the device; there is no server.

HealthKit: the app only READS electrocardiograms, heart rate, resting heart rate and heart rate variability (SDNN) to compute a stress level (calm / a bit tense / tense) compared with the user's own normal. It never writes to Health. HealthKit data is never used for advertising and is never shared with the ad network or anyone else.

Ads: a Google AdMob banner is shown only at the bottom of the History and Profile screens, never on measurement, result or breathing screens. After setup the user chooses non-personalised ads, personalised ads, or no ads at all; this can be changed in Profile > Privacy > Ad choice. The App Tracking Transparency prompt is shown only if the user picks personalised ads. Ads are limited to general-audience content, and Profile > Privacy has "Report an inappropriate ad".

How to review without an Apple Watch: during setup, answer the watch question with "I don't have one". The Today screen then offers "Sample measurement" (a full result from a built-in sample) and the breathing exercise. With an Apple Watch: take an ECG with the watch's ECG app, open PulseLens, tap "Get ECGs" and allow Health access.

The app does not detect or classify heart rhythms; it uses Apple's ECG recordings only as a heartbeat signal to measure the time between beats.
```

## 6. Şifreleme (Export Compliance)
Bu soruyu sen cevaplayacaksın. Bilgi olarak: uygulama kendi şifrelemesini kullanmıyor; yalnızca iOS'un yerleşik şifrelemesi (verinin cihazda güvenli saklanması) var. Bu durumda genelde "standart şifreleme kullanmıyor / muaf" cevabı verilir. Emin değilsen Apple'ın sorudaki açıklamasını oku.

## 7. Fiyat ve bölgeler
Ücretsiz olarak başlamak en kolayı. Ücretli olacaksa önce App Store Connect'te **Ücretli Uygulamalar Sözleşmesi**, banka ve vergi bilgileri tamamlanmalı (kontrol listesine bak).
