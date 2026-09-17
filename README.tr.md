# Plaka Tanima

Flask, OpenCV ve EasyOCR kullanan gercek zamanli bir Turk plakasi tanima sistemi. Canli kamera goruntusunu alir, iki asamali (plaka alani -> karakter alani) bir goruntu isleme hattiyla plakayi tespit eder, tespit edilen plakayi kareler arasinda takip eder ve OCR ile plaka metnini okur. Sonuclar, canli durum gostergesiyle birlikte MJPEG video akisi olarak basit bir web arayuzune iletilir.

## Ozellikler

- Ayri bir okuma thread'i ile canli kamera yakalama
- Iki asamali plaka tespiti: once plakanin dis sinirlayici kutusu, ardindan daha yuksek OCR dogrulugu icin izole edilmis karakter bolgesi
- Her karede yeniden tespit yapmamak icin hafif nesne takibi (MOSSE/KCF)
- Turkce plaka format dogrulayicisi (`^\d{2}[A-Z]{1,3}\d{2,4}$`) ile EasyOCR tabanli metin okuma
- Minimal bir tarayici arayuzunde gosterilen MJPEG video akisi ve JSON durum ucnoktasi
- Kamera, tespit ve OCR is yuklerini ayirmak icin istege bagli CPU cekirdek (affinity) sabitlemesi

## Gereksinimler

- Python 3.10+
- Bagli bir kamera (webcam veya USB kamera)
- Asagidaki Python paketleri (bu depoda su an icin bir kilit dosyasi bulunmuyor):
  - `opencv-python` (ek tracker destegi icin `opencv-contrib-python`)
  - `easyocr`
  - `torch`
  - `flask`
  - `numpy`

Ornek kurulum:

```bash
pip install opencv-python easyocr torch flask numpy
```

> Not: bu depoda henuz bir `requirements.txt` veya `pyproject.toml` dosyasi bulunmamaktadir. Surumleri sabitlemek icin birinin eklenmesi onerilir.

## Kullanim

1. Bir kameranin bagli oldugundan ve indeksinin `config.py` icindeki `KAMERA_INDEX` degeriyle (varsayilan `0`) eslesdiginden emin olun.
2. Uygulamayi baslatin:

   ```bash
   python app.py
   ```

3. Tarayicida `http://localhost:5000` adresini (veya `config.py` icinde tanimlanan host/port) acin.
4. Sayfada tespit kutulariyla birlikte canli kamera goruntusu, bir durum gostergesi ve en son okunan plaka gorunur.

## Yapilandirma

Tum ayarlanabilir parametreler `config.py` dosyasinda yer alir:

- Kamera ayarlari (indeks, cozunurluk, FPS)
- CPU cekirdek atamalari
- OCR sikligi ve guven esigi
- Plaka tespit esikleri (boyut, en-boy orani, alan, parlaklik, solidity)
- Tracker kayip esigi
- Flask host/port
- Kutu cizim renkleri

## Proje Yapisi

```
app.py        # Flask uygulamasi, video akisi ve tespit/OCR worker thread'leri
camera.py     # Kamera yakalama thread'i
detector.py   # Plaka tespiti, perspektif duzeltme, karakter izolasyonu, takip
ocr.py        # OCR on isleme ve metin tanima/dogrulama
config.py     # Tum yapilandirma sabitleri
templates/    # Web arayuzu (index.html)
```

## Lisans

Bu depoda su an bir lisans dosyasi bulunmamaktadir. Bir lisans eklenene kadar tum haklar yazara aittir; kod izin alinmadan kullanilmamali veya dagitilmamalidir. Projeyi paylasmayi veya acik kaynak yapmayi dusunuyorsaniz bir `LICENSE` dosyasi (orn. MIT, Apache-2.0) eklemeniz onerilir.
