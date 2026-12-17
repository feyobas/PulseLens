# Gerçek saatle doğrulama protokolü

Simülasyon testleri dosya biçimlerini, kalite kontrolünü ve akışı doğruluyor. Kanıtlayamadıkları üç şey var: gerçek bilekteki gürültü, gerçek saat eşleşmesi ve Apple Watch EKG'sinin HealthKit'ten gelişi. Bu protokol onları ölçer. Mağazaya göndermeden önce en az **3 gün**, mümkünse **7 gün** uygula.

Gerekenler: Apple Watch (Series 4 ve üstü, EKG açık) ve/veya Galaxy Watch4 ve üstü, telefonunda PulseLens'in son sürümü, bir kâğıt ya da tablo ([sonuç şablonu](#sonuç-şablonu)).

## 1. Kurulum kontrolü (bir kez)
| # | Ne yap | Beklenen | Not al |
|---|---|---|---|
| 1.1 | Uygulamayı sıfırdan kur, kurulumu bitir | Onay kutusu işaretlenmeden "Onaylıyorum, devam et" soluk ve basılamaz; işaretleyince etkin | Geçti / Kaldı |
| 1.2 | Sağlık (iPhone) ya da Health Connect (Android) iznini ver | İzin ekranında yalnızca okuma izni istenir: EKG (iPhone), nabız, dinlenik nabız, HRV | |
| 1.3 | Bugün ekranında Gün boyu kartı | 1 dakika içinde dolar; dinlenik nabız ve HRV kendi saat uygulamandakilerle aynı ya da çok yakın | Uygulama: __ / Saat: __ |
| 1.4 | Galaxy: saatte PulseLens EKG kurulu, Health Platform geliştirici modu açık | Telefonda "Saatte ölçüm başlat" saatte uygulamayı açar | |

## 2. Günlük ölçümler (her gün 3 kez)
Her ölçümde 30 sn, otur, kolunu masaya daya, konuşma. Ölçümden sonra sonucu ve saatin kendi değerini yaz.

| Zaman | Durum | Ne bekliyoruz |
|---|---|---|
| Sabah, kalktıktan 10-20 dk sonra, kahveden önce | Dinlenik | Çoğunlukla **Sakin** |
| Öğleden sonra, iş arasında | Günlük | Sakin ya da Biraz gergin |
| Akşam ya da yoğun bir anın hemen ardından | Gergin olabilir | Sabaha göre daha gergin yönde |

Bir günde ayrıca:
- **Nefes testi:** Bir ölçüm al, uygulamadaki 2 dakikalık nefes egzersizini yap, hemen tekrar ölç. Beklenen: ikinci ölçümde nabız düşer, RMSSD artar ya da aynı kalır; seviye aynı ya da daha sakin.
- **Merdiven testi:** 2 kat merdiven çık, hemen ölç (etiket: "Az önce spor"). Beklenen: nabız belirgin yüksek, seviye gergin yönde; bu ölçüm kişisel normali öğrenmede kullanılmaz.

## 3. Karşılaştırma (doğruluk)
Her ölçümde iki sayıyı saatin kendisiyle karşılaştır:
- **Nabız:** PulseLens'in gösterdiği ortalama nabız ile saatin EKG uygulamasının gösterdiği ortalama nabız. Kabul: fark **±3 atım/dk** içinde.
- **Atım sayısı:** Uzman görünümündeki atım sayısı, 30 saniyede nabız / 2 civarında olmalı (ör. 70 atım/dk → yaklaşık 35 atım). Kabul: **±2 atım**.
- **HRV (isteğe bağlı):** Apple Sağlık'taki o günün SDNN ortalaması ya da Samsung Health'teki HRV ile PulseLens'in gün boyu kartındaki değer. Kabul: aynı yönde değişiyorlar mı (artış/azalış). Mutlak değerler farklı yöntemlerle hesaplandığı için birebir aynı olmaz.

## 4. Kalite kontrolü (bilerek kötü kayıt)
| # | Ne yap | Beklenen |
|---|---|---|
| 4.1 | Ölçüm sırasında kolunu sallayarak ölç | "Bu ölçüm güvenilir değil" ekranı; ölçüm kaydedilmez |
| 4.2 | Kayışı gevşek tak, ölç | Reddedilir ya da güven notu düşük çıkar |
| 4.3 | Saati sağ bileğe tak, ölç (Apple'da ayarlardan bilek yönünü değiştirmeden) | Sinyal ters gelse de sonuç çıkar, nabız doğru |
| 4.4 | 10 saniyede parmağını çek (Apple EKG yarıda kalır) | Kısa kayıt uyarısı ya da red |

## 5. Teknik kontroller
- Uygulamayı kapatıp aç: geçmiş duruyor mu? (Onay verdiysen durmalı.)
- Profil › Gizlilik ve verilerim › **Rızamı geri çek ve tüm verilerimi sil**: geçmiş, profil ve kişisel normal silinir.
- Telefon uçak modundayken her şey çalışıyor mu? (Çalışmalı: uygulama internete bağlanmıyor.)
- Galaxy: telefon uygulaması kapalıyken saatte ölç → telefonu açınca sonuç geliyor mu?
- Android 15/16 telefonda üst ve alt kenarlarda metin sistem çubuklarının altında kalıyor mu? (Hedef API 36 ile kenardan kenara görünüm zorunlu; kalmamalı.)

## 6. Ne zaman geçti sayılır
- Nabız karşılaştırmalarının en az **%90**'ı ±3 atım/dk içinde,
- Bilerek bozulan kayıtların hepsi reddedilmiş ya da düşük güvenle işaretlenmiş,
- Sabah dinlenik ölçümlerin çoğu Sakin, merdiven sonrası ölçümler gergin yönde,
- Uygulama hiç çökmemiş.

Kalmayan bir madde olursa sonuç tablosunu ve o ölçümün ekran görüntüsünü bana gönder; birlikte düzeltelim.

## Sonuç şablonu
Kopyala, bir tabloya yapıştır (her ölçüm bir satır):

```
Tarih | Saat | Saat modeli | Durum (sabah/öğle/akşam/nefes önce/nefes sonra/merdiven) | Etiketler | PulseLens seviyesi | Güven | PulseLens nabız | Saatin nabzı | Atım sayısı | RMSSD | Reddedildi mi | Not
```
