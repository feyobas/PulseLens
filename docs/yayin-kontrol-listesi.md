# Yayın kontrol listesi: yalnızca senin yapabileceğin adımlar

Kod, metinler, gizlilik sayfaları, ekran görüntüleri ve derleme hazır. Aşağıdakiler hesap açmak, para ödemek, sözleşme kabul etmek ya da senin adına beyan vermek gerektirdiği için senin. Sırayla git; her adımın yanında neye bakacağın yazıyor.

Hazır metinler ve form cevapları:
- Google Play: [store/play-store.md](store/play-store.md)
- App Store: [store/app-store.md](store/app-store.md)
- iPhone derlemesi ve TestFlight: [ios-testflight.md](ios-testflight.md)
- Gerçek saat testi: [store/gercek-saat-testi.md](store/gercek-saat-testi.md)
- Görseller: `store/screenshots/` (App Store 1320 x 2868, Play 1080 x 1920, öne çıkan görsel 1024 x 500, simge 512 x 512)

## A. Önce (iki mağaza için ortak)

1. ~~**Veri sorumlusu bilgilerini doldur.**~~ Yapıldı (17 Aralık 2026): ad soyad, e-posta, adres (Muradiye, Manisa) ve yürürlük tarihi uygulamadaki aydınlatma metnine ve sitedeki gizlilik sayfalarına işlendi. Açık adresi sonradan eklemek istersen `www/index.html` içindeki `VS` ve `landing/build.py` içindeki `CONTROLLER` değişir.
2. **VERBİS sorusu.** Yurt içinde yerleşik gerçek kişi veri sorumlularında VERBİS kaydı yükümlülüğü çalışan sayısı ve bilanço eşiklerine bağlı; ayrıca sağlık verisi özel nitelikli kişisel veri. Uygulama veriyi senin sunucuna hiç göndermediği için yükümlülüğün doğmama ihtimali yüksek, ama bunu bir hukukçuya ya da mali müşavirine bir kez sormanı öneririm. Kesin hüküm veremem.
3. **Gerçek saat testi.** [store/gercek-saat-testi.md](store/gercek-saat-testi.md): en az 3 gün. Sonuç tablosunu bana gönder.
4. **Ana dala birleştirme.** Bu dalı onayladığında `main`'e birleştiririm; site, APK ve Play için AAB yeni sürümle çıkar.

## B. Google Play

5. **Play Console geliştirici hesabı aç.** play.google.com/console › Kişisel hesap. **25 ABD doları** tek seferlik ücret. Kimlik doğrulaması (fotoğraflı kimlik) ve telefon doğrulaması ister; birkaç gün sürebilir.
6. **Geliştirici dağıtım sözleşmesini** ve hesap açılışındaki beyanları sen kabul edeceksin.
7. **Uygulama oluştur:** ad "PulseLens: Stres ve HRV", varsayılan dil Türkçe, uygulama, ücretsiz. Bu adımdaki politika beyan kutuları senin.
8. **Uygulama içeriği formları:** gizlilik politikası, reklamlar, uygulama erişimi, içerik derecelendirmesi, hedef kitle, sağlık uygulamaları beyanı, Health Connect izinleri, veri güvenliği. Her birinin cevabı [store/play-store.md](store/play-store.md) içinde.
9. **Mağaza kaydı:** metinler ve görseller aynı dosyada ve `store/screenshots/play/` içinde.
10. **İlk AAB'yi yükle:** GitHub › Releases › son sürüm › `PulseLens-play.aab`. Yüklerken **Play Uygulama İmzalama**'yı kabul et (önerim: "Google anahtar oluştursun"; bizim keystore yükleme anahtarı olarak kalır).
11. **Kapalı test (zorunlu):** yeni kişisel hesaplarda **12 test kullanıcısı, 14 gün**. Test kullanıcılarının Gmail adreslerini sen toplayıp eklersin.
12. **14 gün sonra üretim erişimine başvur**, kısa soruları cevapla, incelemeye gönder. İnceleme genelde birkaç gün sürer; Health Connect izinli uygulamalarda daha uzun sürebilir.
13. **Galaxy Watch saat uygulaması (sonra):** saatte EKG ölçen PulseLens EKG uygulamasını Play'e koymak için Samsung Health Sensor SDK **ortaklık onayı** gerekiyor (developer.samsung.com üzerinden başvuru). Onay gelene kadar telefon uygulaması Health Connect ile gün boyu nabız ve HRV'yi okur, EKG dosyası içe aktarır.

## C. App Store

14. **Apple Developer Program onayı:** ödeme yapıldı, onay e-postası bekleniyor (en çok 48 saat).
15. Onay gelince [ios-testflight.md](ios-testflight.md) adımlarını izle: paket kimliği ve HealthKit, App Store Connect kaydı, API anahtarı, GitHub gizli anahtarları. İlk TestFlight derlemesini iş akışı gönderir.
16. **Sözleşmeler:** App Store Connect › İş (Business) › **Ücretsiz Uygulamalar Sözleşmesi** otomatik geçerli. Ücretli uygulama ya da uygulama içi satın alma düşünüyorsan **Ücretli Uygulamalar Sözleşmesi**, banka hesabı ve vergi formları (W-8BEN dahil) senin.
17. **TestFlight'ta gerçek iPhone + Apple Watch ile dene** (gerçek saat testinin iPhone tarafı).
18. **App Store sayfasını doldur:** metinler, anahtar kelimeler, ekran görüntüleri (`store/screenshots/appstore/`), App Privacy (reklamlı sürümde değişir, 28. adıma bak), yaş derecesi, inceleme notları. Hepsi [store/app-store.md](store/app-store.md) içinde.
19. **Şifreleme (export compliance) sorusu:** cevabı sen vereceksin; bilgi notu app-store.md içinde.
20. **İncelemeye gönder.**

## D. Reklam (AdMob)

Uygulamada şimdi Google'ın **test reklamları** var. Gerçek reklam ve gelir için aşağıdakiler senin; hesap açmak ve sözleşme kabul etmek sana ait.

21. **AdMob hesabı aç:** admob.google.com › Google hesabınla giriş › ülke Türkiye, saat dilimi, para birimi TRY. AdMob şartlarını sen kabul edersin. Ödeme için adres doğrulaması (posta ile PIN) ve vergi bilgisi sonradan istenir.
22. **İki uygulama ekle:** Uygulamalar › Uygulama ekle › Android (`com.feyobas.pulselens`, "Play'de listelenmiş mi" sorusuna şimdilik Hayır) ve iOS (aynı paket kimliği). Her biri bir **uygulama kimliği** verir (`ca-app-pub-...~...`).
23. **Her uygulamaya bir reklam birimi ekle:** Reklam birimi ekle › **Banner** › ad "Alt şerit". Her biri bir **reklam birimi kimliği** verir (`ca-app-pub-.../...`).
24. **Dört kimliği bana gönder** (2 uygulama kimliği, 2 reklam birimi kimliği). Ben koda işlerim, test reklamları gerçek reklamlarla değişir. Kimlikler gizli değil ama hesabına bağlı.
25. **Engelleme ayarları:** AdMob › Engelleme kontrolleri › **Hassas kategoriler**: kumar, flört, alkol, ilaç ve takviyeler, kilo verme, din, siyaset, cinsel içerik gibi kategorileri kapat. İçerik derecesi üst sınırını **G** yap. Sağlık uygulamasında güven için önemli.
26. **Gizlilik ve mesajlaşma:** AdMob › Gizlilik ve mesajlaşma › **AB/AEA ve Birleşik Krallık (GDPR) mesajı** oluştur ve yayınla (gizlilik politikası adresi: `https://feyobas.github.io/PulseLens/privacy.html`). Uygulama bu formu yalnızca o bölgelerdeki kullanıcılara gösterir. iOS için **IDFA açıklama mesajı** isteğe bağlı; kapalı kalabilir, uygulamanın kendi izin ekranı var.
27. **app-ads.txt (isteğe bağlı, gelir için önerilir):** AdMob verdiği satırı göndermen yeter; site köküne ben eklerim. Mağaza kaydındaki geliştirici web sitesi `https://feyobas.github.io/PulseLens/` olmalı.
28. **Mağaza formları:** Play'de Reklamlar = Evet, Reklam kimliği ve Veri güvenliği; App Store'da Uygulama Gizliliği ve yaş derecesindeki Reklam sorusu. Cevaplar [store/play-store.md](store/play-store.md) ve [store/app-store.md](store/app-store.md) içinde. 1.0.23 (17) reklamsız olduğu için onun cevapları değişmez.
29. **KVKK yurt dışı aktarım:** Reklam açıkken IP, yaklaşık konum ve cihaz bilgisi ABD'deki Google sunucularına gider. Uygulama bunu açık rızaya bağlıyor (rıza yoksa reklam yok). 2024 değişikliğinden sonra yurt dışı aktarımda açık rızanın ancak arızi durumlarda yeterli sayılması tartışmalı; düzenli aktarım için standart sözleşme gerekip gerekmediğini VERBİS sorusuyla birlikte bir hukukçuya sormanı öneririm. Kesin hüküm veremem.

## E. Para kazanma düşünülürse (sonra)

30. Ücretli sürüm ya da abonelik için: Play'de **ödeme profili**, App Store'da **Ücretli Uygulamalar Sözleşmesi**, ikisinde de banka ve vergi bilgileri. Türkiye'de bu gelirin vergilendirmesi (şahıs şirketi, serbest meslek ya da istisna) için bir **mali müşavire** danış.
