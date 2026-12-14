# Stres modeli — eğitim betikleri

Veri setleri (repoya dahil değil, lisansları kendi sayfalarında):
```bash
mkdir -p /home/claude/data && cd /home/claude/data
git clone --depth 1 https://github.com/italha-d/Stress-Predict-Dataset   # Empatica E4, 35 kişi
git clone --depth 1 https://github.com/paulvincenz/VitaStress            # Corsano CardioWatch, 21 kişi
```
Çalıştırma sırası (`D` yolunu load.py içinde değiştirebilirsin):
```bash
pip install pandas numpy scikit-learn openpyxl
python load.py     # atımları ve etiketleri yükler (hiperventilasyon ve fiziksel egzersiz hariç)
python windows.py  # 60 sn pencere, 10 sn adım
python train.py    # genel / kişisel, LR / GB karşılaştırması (kişiye göre çapraz doğrulama)
python export.py   # nihai model → model.json (katsayılar www/index.html içindeki ML sabitinde)
```
Sonuç (55 kişi, 8.395 pencere): kişisel model AUC 0,766 · kişi içi AUC 0,814 · genel model 0,612 · orijinal kural skoru 0,498.
