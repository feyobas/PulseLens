# PulseLens — EKG, HRV ve stres (Android + iOS + Galaxy Watch)

> **Araştırma ve modelin kaynağı:** [github.com/feyobas/ECGData](https://github.com/feyobas/ECGData): orijinal EKG/HRV analizi, stres modelinin eğitim kodu ve sonuçları.


Uygulamanın tamamı `www/index.html`. Saat bağlantısı yerel eklentide: `plugins/pulselens-health`.

| Saat | Nasıl çalışır | Gerekenler |
|---|---|---|
| **Apple Watch** | Saatteki EKG uygulamasıyla alınan 30 sn kayıtlar ve nabız geçmişi Sağlık'tan (HealthKit) otomatik okunur. Nabız geçmişi kişisel kalibrasyonu anında yapar. | Mac + Xcode. Kendi iPhone'una ücretsiz Apple ID ile yükleyebilirsin; App Store için Apple Developer Program. |
| **Galaxy Watch4+** | Saatteki **PulseLens EKG** uygulaması 30 sn EKG ölçer (500 Hz), Wear OS veri katmanıyla telefona gönderir; telefon otomatik analiz eder. | Samsung Health Sensor SDK (`.aar`), saatte Health Platform geliştirici modu; Play Store'a koymak için Samsung ortaklık onayı. |

## 1) Android telefon + Galaxy Watch
1. Samsung Health Sensor SDK'yı indir: https://developer.samsung.com/health/sensor/process.html → `samsung-health-sensor-api.aar` dosyasını `android/wear/libs/` içine koy. (Dosya yoksa saat modülü atlanır, telefon uygulaması yine derlenir.)
2. `npm install && npx cap sync android && npx cap open android`
3. Android Studio'da önce **app**'i telefona, sonra **wear**'i saate yükle (saatte Ayarlar › Geliştirici seçenekleri › ADB/Wi-Fi hata ayıklama). İki uygulama **aynı bilgisayardan aynı imza anahtarıyla** yüklenmeli; yoksa saat telefona veri gönderemez.
4. Saatte geliştirici modu: Ayarlar › Uygulamalar › **Health Platform** › sürüm satırına art arda dokun → "Dev mode" açılır. (Samsung onayı olmadan SDK yalnızca bu modda çalışır.)
5. Telefonda PulseLens › **Saatte ölçüm başlat** ya da saatte **PulseLens EKG**'yi aç → parmağını üst tuşa koy → 30 sn. Sonuç telefonda kendiliğinden açılır.

## 2) iPhone + Apple Watch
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
- `iOS derle`: kodun derlendiğini doğrular (imzasız, simülatör). Cihaza kurulum Xcode ile yapılır.

## Model
`ml/` klasörü: 55 kişinin bilek verisiyle eğitim betikleri ve değerlendirme. Kişisel model AUC 0,77.

Tıbbi cihaz değildir; araştırma ve eğitim amaçlıdır.

İndir: https://github.com/feyobas/PulseLens/releases/latest/download/PulseLens.apk · Web: https://feyobas.github.io/PulseLens/
