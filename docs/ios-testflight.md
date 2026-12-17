# PulseLens'i Mac olmadan iPhone'a kurmak (TestFlight)

iOS sürümü GitHub'ın macOS sunucusunda derlenir, imzalanır ve TestFlight'a gönderilir. Mac gerekmez; her şey tarayıcıdan ve iPhone'dan yapılır.
İş akışı: `.github/workflows/testflight.yml` (Actions sekmesinde **iOS TestFlight**).

Anahtarlar eklenene kadar iş akışı yalnızca imzasız derleme yapar (kod derleniyor mu diye bakar), TestFlight'a bir şey göndermez.

**Yalnızca senin yapabileceğin adımlar** 🔒 ile işaretli: üyelik ve ödeme, Apple sözleşmelerini kabul etmek, App Store Connect'te kayıt ve anahtar oluşturmak, GitHub'a gizli anahtar eklemek.

---

## 1. Apple Developer Program üyeliği 🔒
1. iPhone'da **Apple Developer** uygulamasını indir (App Store'da ücretsiz) ya da tarayıcıda developer.apple.com/programs/enroll aç.
2. iPhone'daki Apple kimliğinle gir, **Bireysel (Individual)** üyelik seç. Ad soyadın kimliğindeki gibi olmalı; uygulama mağazada bu adla görünür.
3. Yıllık ücreti (99 USD, Türkiye'de TL karşılığı) öde. Onay genelde 1–2 gün sürer, onay e-postası gelir.
4. Onaydan sonra developer.apple.com › **Account** sayfasında bekleyen bir sözleşme varsa oku ve kabul et. Ücretsiz uygulama için ücretli uygulama sözleşmesi (banka/vergi) gerekmez.

## 2. Takım kimliğini (Team ID) not al 🔒
developer.apple.com › **Account** › **Membership details** › **Team ID** (10 karakter, örn. `AB12CD34EF`).

## 3. Paket kimliğini HealthKit ile kaydet 🔒
1. developer.apple.com › **Certificates, Identifiers & Profiles** › **Identifiers** › **+**.
2. **App IDs** › **App** › Devam.
3. Description: `PulseLens`, Bundle ID: **Explicit** › `com.feyobas.pulselens`
4. Capabilities listesinde **HealthKit**'i işaretle (Clinical Health Records gerekmez). Kaydet.

> İş akışı bunu kendisi de yapmayı dener, ama elle yapmak HealthKit'in açık olduğundan emin olmanın en kolay yolu.

## 4. App Store Connect'te uygulama kaydı 🔒
1. appstoreconnect.apple.com › **Uygulamalar (Apps)** › **+** › **Yeni Uygulama**.
2. Platform: **iOS**. Ad: `PulseLens` (alınmışsa ör. `PulseLens Stres`). Birincil dil: Türkçe.
3. Paket kimliği: listeden `com.feyobas.pulselens` seç. SKU: `pulselens` (yalnızca sen görürsün).
4. Kullanıcı erişimi: Tam erişim. **Oluştur**.

TestFlight için mağaza açıklaması, ekran görüntüsü ya da inceleme gerekmez; bunlar App Store'da yayınlarken istenir.

## 5. App Store Connect API anahtarı 🔒
1. App Store Connect › **Kullanıcılar ve Erişim (Users and Access)** › **Entegrasyonlar (Integrations)** › **App Store Connect API** › **Takım Anahtarları (Team Keys)**.
2. İlk kez giriyorsan **Erişim İste (Request Access)**'e bas ve koşulları sen kabul et.
3. **+** ile yeni anahtar: ad `GitHub PulseLens`, erişim **Admin**.
   (Admin, sunucunun imza sertifikasını ve profilini kendisi oluşturabilmesi için gerekiyor.)
4. Sayfada görünen **Issuer ID**'yi ve anahtarın **Key ID**'sini not al.
5. **Download API Key** ile `AuthKey_XXXXXXXXXX.p8` dosyasını indir. **Yalnızca bir kez indirilebilir**, güvenli bir yerde sakla, kimseyle paylaşma.

## 6. GitHub'a gizli anahtarları ekle 🔒
github.com/feyobas/PulseLens › **Settings** › **Secrets and variables** › **Actions** › **New repository secret**. Dört tane:

| Ad | Değer |
|---|---|
| `APPLE_TEAM_ID` | 2. adımdaki Team ID |
| `APP_STORE_CONNECT_ISSUER_ID` | 5. adımdaki Issuer ID |
| `APP_STORE_CONNECT_KEY_ID` | 5. adımdaki Key ID |
| `APP_STORE_CONNECT_KEY` | `.p8` dosyasının **içeriği**: dosyayı bir metin düzenleyicide (ya da telefonda Dosyalar uygulamasında) aç, `-----BEGIN PRIVATE KEY-----` satırından `-----END PRIVATE KEY-----` satırına kadar hepsini kopyala yapıştır. Base64 hâli de kabul edilir. |

## 7. İlk yapıyı gönder
- Elle: GitHub › **Actions** › **iOS TestFlight** › **Run workflow** (sürüm alanını boş bırakabilirsin). Yaklaşık 10–20 dakika sürer.
- Otomatik: bundan sonra `main`'e her birleştirmede APK sürümü çıktıktan sonra aynı sürüm numarasıyla iOS yapısı da TestFlight'a gider.

İş bitince Apple yapıyı birkaç dakika ile yarım saat arasında işler.

## 8. Şifreleme sorusu ve test grubu 🔒
1. App Store Connect › PulseLens › **TestFlight**. Yapının yanında **Eksik Uyumluluk (Missing Compliance)** yazıyorsa tıkla ve şifreleme sorusunu yanıtla. PulseLens yalnızca iOS'un kendi şifrelemesini (HTTPS ve cihazdaki kayıtların şifrelenmesi) kullanır; yanıt senin beyanındır.
2. **Dahili Test (Internal Testing)** › **+** ile bir grup aç, kendini (hesap sahibi) ekle, yapıyı gruba ekle.

## 9. iPhone'a kur
1. iPhone'a App Store'dan **TestFlight** uygulamasını kur, aynı Apple kimliğiyle aç.
2. PulseLens görünür › **Yükle**.
3. Uygulamada **EKG'leri getir** › Sağlık izinlerini onayla. Apple Watch'ta EKG uygulamasıyla ölçüm aldığında PulseLens'i açınca kayıt analiz edilir.

TestFlight yapıları 90 gün geçerlidir; yeni bir yapı gelince TestFlight güncellemeyi gösterir.

---

## Sorun çıkarsa
İş akışı sık hataları Türkçe açıklar (Actions › çalıştırma › kırmızı adım):
- **Uygulama kaydı yok:** 4. adım yapılmamış ya da paket kimliği farklı.
- **Sözleşme:** developer.apple.com › Account'ta bekleyen sözleşmeyi kabul et.
- **Yetki yetmiyor:** API anahtarı Admin değil; Admin rolüyle yeni anahtar oluştur, iki ID'yi ve `.p8`'i güncelle.
- **HealthKit yetkisi yok:** 3. adımda HealthKit işaretli değil.
- **Sertifika sınırı:** Certificates listesinde "Created via API" yazan eski sertifikalardan kullanılmayanları iptal et, iş akışını yeniden çalıştır.
