# Plaka Tanıma

[English](README.md) · **Türkçe**

Flask, OpenCV ve EasyOCR kullanan gerçek zamanlı bir Türk plakası tanıma sistemi. Canlı kamera görüntüsünü alır, plakayı iki aşamada (plaka alanı, ardından karakter alanı) bulur, kareler arasında takip eder ve metnini OCR ile okur. Raspberry Pi üzerinde çalışması için yazıldı. Sonuç, basit bir web sayfasında canlı video ve durum göstergesiyle görünür.

![Çizim bir araçta uydurma plaka: bulunan plaka ve karakter alanı çerçevelenmiş](docs/detect.png)

## Özellikler

- Ayrı bir thread ile canlı kamera okuma
- İki aşamalı tespit: önce plakanın dış çerçevesi, sonra OCR'ın daha doğru okuması için ayrılmış karakter alanı
- Her karede yeniden arama yapmamak için hafif nesne takibi (MOSSE/KCF)
- EasyOCR ile okuma ve Türk plaka formatı denetimi (`^\d{2}[A-Z]{1,3}\d{2,4}$`)
- Tarayıcıda MJPEG video akışı ve JSON durum uç noktası
- İsteğe bağlı CPU çekirdeği sabitleme (yalnız Linux): kamera, tespit ve OCR ayrı çekirdeklerde çalışabilir

## Kurulum

Python 3.10+ ve bağlı bir kamera gerekir.

```bash
git clone https://github.com/erol-celik/plaka.git
cd plaka
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Kullanım

1. Kamera numarasının `config.py` içindeki `KAMERA_INDEX` değeriyle (varsayılan `0`) eşleştiğinden emin ol.
2. Uygulamayı başlat:

   ```bash
   python app.py
   ```

3. Tarayıcıda `http://localhost:5000` adresini aç (adres ve port `config.py` içinde değişir).

## Ayarlar

Hepsi `config.py` dosyasında: kamera (numara, çözünürlük, FPS), CPU çekirdekleri, OCR sıklığı ve güven eşiği, plaka tespit eşikleri, takip kaybı eşiği, Flask adresi ve portu, çerçeve renkleri.

## Proje yapısı

```
app.py        # Flask uygulaması, video akışı, tespit ve OCR thread'leri
camera.py     # Kamera thread'i
detector.py   # Plaka tespiti, perspektif düzeltme, karakter alanı, takip
ocr.py        # OCR ön işleme, okuma ve doğrulama
config.py     # Bütün ayarlar
templates/    # Web sayfası (index.html)
```

## Lisans

Tüm hakları saklıdır.
