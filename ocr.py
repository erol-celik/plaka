import cv2
import easyocr
import re
import torch
from config import OCR_GUVEN_ESIGI, OCR_THRADS

# PyTorch Core 2 ve 3 uzerinde 2 thread calisir
torch.set_num_threads(OCR_THRADS)

reader = easyocr.Reader(['en'], gpu=False)

def on_isle(bolge):
    if bolge is None or bolge.size == 0:
        return None
    gray = cv2.cvtColor(bolge, cv2.COLOR_BGR2GRAY)
    
    # 2. Asamadan gelen karakter boyutunu EasyOCR'in net okuyacagi yukseklige getir
    h, w = gray.shape
    if h < 45 or w < 130:
        oran = 55.0 / max(h, 1)
        gray = cv2.resize(gray, (0, 0), fx=oran, fy=oran, interpolation=cv2.INTER_CUBIC)
    
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    return clahe.apply(gray)

def plaka_oku(karakter_bolge):
    islenmis = on_isle(karakter_bolge)
    if islenmis is None:
        return None, 0.0, None

    sonuclar = reader.readtext(
        islenmis,
        allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
        detail=1,
        paragraph=False
    )
    if not sonuclar:
        return None, 0.0, islenmis

    # Tespit edilen tum karakter parcalarini soldan saga birlestir
    sonuclar_sirali = sorted(sonuclar, key=lambda item: item[0][0][0])
    metin = "".join([res[1] for res in sonuclar_sirali]).strip().replace(" ", "").upper()
    skor = sum([res[2] for res in sonuclar_sirali]) / len(sonuclar_sirali)

    return metin, skor, islenmis

def turkce_plaka_mi(metin):
    if not metin:
        return False
    pattern = r'^\d{2}[A-Z]{1,3}\d{2,4}$'
    return re.match(pattern, metin) is not None

def guvenilir_mi(skor):
    return skor >= OCR_GUVEN_ESIGI