# Kamera Ayarlari
KAMERA_INDEX = 0
KAMERA_GENISLIK = 640
KAMERA_YUKSEKLIK = 480
KAMERA_FPS = 30

# CPU Cekirdek Atamalari (Affinity)
CORE_SISTEM_KAMERA = {0}
CORE_DETECTOR = {1}
CORE_OCR = {2, 3}

# OCR Ayarlari
OCR_HER_N_KAREDE = 4
OCR_GUVEN_ESIGI = 0.65
OCR_THRADS = 2

# 1. Tespit (Genel Plaka Alani) Kalibrasyonu
MIN_PLAKA_GENISLIK = 110
MIN_ORAN = 3.0
MAX_ORAN = 6.0
MIN_ALAN = 2200
MIN_PARLAKLIK = 60
MIN_SOLIDITY = 0.45

# Tracker
TRACKER_KAYIP_ESIGI = 30

# Flask Sunucusu
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000

# Cift Kutu Renkleri (BGR Formati)
KUTU_RENK_DIS_NORMAL = (0, 165, 255)       # Turuncu (1. Tespit: Genel Plaka)
KUTU_RENK_IC_NORMAL = (255, 255, 0)        # Camgobegi / Cyan (2. Tespit: Karakter Alani)
KUTU_RENK_DIS_DOGRULANDI = (0, 220, 0)     # Yesil (Onaylandiginda Dis Kutu)
KUTU_RENK_IC_DOGRULANDI = (0, 255, 255)    # Sari (Onaylandiginda Ic Kutu)