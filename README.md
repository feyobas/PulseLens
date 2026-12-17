# PulseLens — EKG, HRV ve stres (Android + iOS + Galaxy Watch)

> **Araştırma ve modelin kaynağı:** [github.com/feyobas/ECGData](https://github.com/feyobas/ECGData): orijinal EKG/HRV analizi, stres modelinin eğitim kodu ve sonuçları.


Uygulamanın tamamı `www/index.html`. Saat bağlantısı yerel eklentide: `plugins/pulselens-health`. Tanıtım sayfası `landing/` içinde (`python3 landing/build.py` ile üretilir).

PulseLens bir iyi oluş ve stres farkındalığı aracıdır: sonucu **sakin / biraz gergin / gergin** olarak ve bir güven notuyla gösterir (sayı uzman görünümünde). Ritim bozukluğu aramaz, teşhis koymaz.

**Öne çıkanlar**
- Sinyal kalitesi kontrolü: parazitli, kesintili ya da hareketli kayıtlar reddedilir, kaydedilmez; ters (sağ bilek) EKG kendiliğinden düzeltilir. Örnekleme hızı kaynağa göre okunur (Apple 512 Hz, Samsung 500 Hz).
- Kısa kayıt: 30 sn EKG'de SDNN ve LF/HF düşük güvenli sayılır ve kural skoruna katılmaz; RMSSD kullanılır.
- Ölçüm öncesi kısa hazırlık ekranı ve isteğe bağlı bağlam etiketleri (kahve, spor, az uyku, hastalık, alkol, yoğun gün). Kahve/spor/hastalık/alkol işaretli ölçümler kişisel normali öğrenirken kullanılmaz.
- Geçmişte haftalık özet ve etiketlere/gün saatine göre fark edilen örüntüler.
- Gün boyu kartı: saatin kendi ölçtüğü nabız, dinlenik nabız ve HRV; iPhone'da Sağlık'tan (SDNN), Android'de **Health Connect**'ten (RMSSD) okunur. Kişisel normali besler.
- İlk açılışta saat sorusu; saati olmayanlar için örnek ölçüm, dosya yükleme ve nefes egzersizi yolu.

| Saat | Nasıl çalışır | Gerekenler |
|---|---|---|
| **Apple Watch** | Saatteki EKG uygulamasıyla alınan 30 sn kayıtlar ve nabız geçmişi Sağlık'tan (HealthKit) otomatik okunur. Nabız geçmişi kişisel kalibrasyonu anında yapar. | Apple Developer Program. Mac gerekmez: GitHub Actions derleyip TestFlight'a gönderir ([docs/ios-testflight.md](docs/ios-testflight.md)). Mac varsa Xcode ile de kurulur. |
| **Android + Health Connect** | Saatin gün içinde ölçtüğü nabız, dinlenik nabız ve HRV Health Connect'ten okunur (Galaxy Watch'ta Samsung Health › Ayarlar › Health Connect eşitlemesi açık olmalı). Samsung ortaklık onayı gerekmez. | Android 8 (API 26) ve üstü, Health Connect uygulaması (Android 14+'ta sistemde). |
| **Galaxy Watch4+** | Saatteki **PulseLens EKG** uygulaması 30 sn EKG ölçer (500 Hz), Wear OS veri katmanıyla telefona gönderir; telefon otomatik analiz eder. | Samsung Health Sensor SDK (`.aar`), saatte Health Platform geliştirici modu; Play Store'a koymak için Samsung ortaklık onayı. |

## Mağazalarda yayın
- Sırayla yapılacaklar (hesaplar, ücretler, sözleşmeler, formlar): [docs/yayin-kontrol-listesi.md](docs/yayin-kontrol-listesi.md)
- Hazır mağaza metinleri ve form cevapları: [Google Play](docs/store/play-store.md) · [App Store](docs/store/app-store.md)
- Ekran görüntüleri ve öne çıkan görsel: `store/screenshots/` (`Mağaza ekran görüntüleri` iş akışı uygulamanın kendisinden çeker)
- Gerçek saatle doğrulama: [docs/store/gercek-saat-testi.md](docs/store/gercek-saat-testi.md)
- Gizlilik politikası ve KVKK aydınlatma: sitede `gizlilik.html` / `privacy.html`

## 1) Android telefon + Galaxy Watch
1. Samsung Health Sensor SDK'yı indir: https://developer.samsung.com/health/sensor/process.html → `samsung-health-sensor-api.aar` dosyasını `android/wear/libs/` içine koy. (Dosya yoksa saat modülü atlanır, telefon uygulaması yine derlenir.)
2. `npm install && npx cap sync android && npx cap open android`
3. Android Studio'da önce **app**'i telefona, sonra **wear**'i saate yükle (saatte Ayarlar › Geliştirici seçenekleri › ADB/Wi-Fi hata ayıklama). İki uygulama **aynı bilgisayardan aynı imza anahtarıyla** yüklenmeli; yoksa saat telefona veri gönderemez.
4. Saatte geliştirici modu: Ayarlar › Uygulamalar › **Health Platform** › sürüm satırına art arda dokun → "Dev mode" açılır. (Samsung onayı olmadan SDK yalnızca bu modda çalışır.)
5. Telefonda PulseLens › **Saatte ölçüm başlat** ya da saatte **PulseLens EKG**'yi aç → parmağını üst tuşa koy → 30 sn. Sonuç telefonda kendiliğinden açılır.

## 2) iPhone + Apple Watch
**Mac yoksa:** GitHub Actions uygulamayı derleyip TestFlight'a gönderir; iPhone'a TestFlight uygulamasından kurulur. Adımlar: [docs/ios-testflight.md](docs/ios-testflight.md) (Apple Developer Program üyeliği gerekir).

**Mac varsa:**
1. Mac'te: `npm install && npx cap sync ios && npx cap open ios`
2. Xcode › App hedefi › Signing & Capabilities: Team seç, **HealthKit** yetkisinin göründüğünü kontrol et (entitlement dosyası hazır).
3. iPhone'u bağla, ▶ Run. Uygulamada **EKG'leri getir** → Sağlık izinlerini onayla.
4. Saatinde EKG uygulamasıyla ölçüm aldığında, PulseLens'i açınca en yeni kayıt otomatik analiz edilir.

## Dil / Language

Uygulama Türkçe ve İngilizcedir. Cihazın dili Türkçeyse Türkçe, değilse İngilizce açılır; Profil › Dil'den değiştirilebilir. The app is available in Turkish and English: it follows the device language and can be switched under Profile › Language.

- Kaynak dosya `www/index.html` (Türkçe). İngilizce `www/en.html` buradan üretilir: `python3 tools/i18n/build_en.py`
- Çeviriler `tools/i18n/en_pairs.py` dosyasında. Yeni bir Türkçe metin eklenip çevrilmezse "Çeviri kontrolü (EN)" iş akışı hata verir.
- Saat uygulaması ve sistem mesajları cihaz diline göre Türkçe ya da İngilizce gösterilir.

## GitHub Actions
- `Android derle`: telefon APK'sı (+ `.aar` repoda varsa saat APK'sı). CI'da iki APK aynı debug anahtarıyla imzalanır.
- `iOS derle`: kodun derlendiğini doğrular (imzasız, simülatör).
- `iOS TestFlight`: Apple anahtarları repoda varsa cihaz sürümünü imzalayıp TestFlight'a gönderir (elle ya da `main`'deki her APK sürümünden sonra); yoksa imzasız cihaz derlemesi yapar. Kurulum: `docs/ios-testflight.md`.
- `Web sürümünü yayınla`: `main`'e her gönderimde tanıtım sayfasını köke, uygulamayı `/app/` yoluna koyar.
- `Saat simülasyonu (dosya ve uygulama içi)`: her gönderimde (~3 dk). `tests/sim/watchsim.py` gerçek saat biçimlerinde
  sentetik kayıtlar üretir (Apple Sağlık EKG dışa aktarımı 512 Hz µV, Samsung 500 Hz CSV, Galaxy Watch ham kaydı; hareket,
  gevşek kayış, kırpılma, sağ bilek, kısa kayıt). Kayıtlar uygulamanın dosya yüklemesinden geçer (TR ve EN); gün boyu kart
  ve saat EKG akışı iOS ve Android biçimli köprüyle denenir; saat ↔ telefon mesaj biçiminin iki tarafta aynı olduğu kontrol edilir.
- `Saat simülasyonu (emülatör ve simülatör)`: yerel kod ya da testler değişince, her pazartesi ve elle (~15–25 dk).
  Android emülatörde Health Connect'e 14 günlük nabız/HRV yazılır, gerçek izin ekranı otomatik onaylanır, kart ve kişisel
  normal kontrol edilir; Galaxy Watch EKG'leri yalnızca debug sürümde bulunan bir alıcıyla telefonun gerçek alma/şifreleme
  yoluna verilir (uygulama açıkken ve kapalıyken). iOS simülatörde bir yardımcı uygulama HealthKit'e veri yazar, UI testi
  Sağlık izin ekranlarını geçip kartı kontrol eder. Simülasyon gerçek izin ekranlarının her sürümünü, gerçek bilek gürültüsünü,
  HealthKit'e EKG yazmayı (Apple izin vermiyor) ve gerçek saat eşleşmesini kanıtlamaz; bunlar için gerçek cihaz testi gerekir.

## Model
`ml/` klasörü: 55 kişinin bilek verisiyle eğitim betikleri ve değerlendirme. Kişisel model AUC 0,77.

Tıbbi cihaz değildir; iyi oluş ve stres farkındalığı aracıdır, teşhis koymaz.

İndir: https://github.com/feyobas/PulseLens/releases/latest/download/PulseLens.apk · Tanıtım: https://feyobas.github.io/PulseLens/ · Web uygulaması: https://feyobas.github.io/PulseLens/app/

Siteyi daha önce kullanan ya da ana ekrana ekleyenler kök adresten uygulamaya kendiliğinden yönlendirilir; tanıtım sayfasını yine görmek için adrese `?site` eklenebilir.
