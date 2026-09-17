import cv2
import numpy as np
from config import (MIN_PLAKA_GENISLIK, MIN_ORAN, MAX_ORAN,
                    MIN_ALAN, MIN_PARLAKLIK, MIN_SOLIDITY,
                    TRACKER_KAYIP_ESIGI)

def noktalari_sirala(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]

    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def perspektif_duzelt(frame, pts, hedef_g=300, hedef_y=70):
    rect = noktalari_sirala(pts)
    dst = np.array([
        [0, 0],
        [hedef_g - 1, 0],
        [hedef_g - 1, hedef_y - 1],
        [0, hedef_y - 1]
    ], dtype="float32")

    M = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(frame, M, (hedef_g, hedef_y))

def karakter_alani_izole_et(duz_plaka):
    """
    2. DETECTION:
    300x70 boyutundaki plaka gorselinden TR bandini ve kenarliklari atarak
    sadece karakterlerin oldugu tight bounding box'i bulur.
    Donus: (kirpilmis_resim, (rx, ry, rw, rh)) bagil oranlar.
    """
    h_plaka, w_plaka = duz_plaka.shape[:2]
    gray = cv2.cvtColor(duz_plaka, cv2.COLOR_BGR2GRAY)

    # TR mavi bandini (sol %14'luk bolge, yaklasik 42 piksel) analiz disi birak
    tr_sinir_x = int(w_plaka * 0.14)
    karakter_bolgesi_gray = gray[:, tr_sinir_x:]

    # Karakterleri cikarmak icin lokal adaptif esikleme
    th = cv2.adaptiveThreshold(
        karakter_bolgesi_gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 17, 8
    )

    contours, _ = cv2.findContours(th, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    karakter_kutulari = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        
        # Karakter olabilecek boyut ve oran filtreleri
        if 18 <= h <= 55 and 7 <= w <= 48:
            oran = w / float(h)
            if 0.15 <= oran <= 0.90:
                # Plakanin en ust veya en alt kenar cizgisi olmamali
                if y > 4 and (y + h) < (h_plaka - 4):
                    karakter_kutulari.append((x + tr_sinir_x, y, w, h))

    # Yeterli sayida karakter adayi bulunduysa ortak kapsayici kutuyu cikar
    if len(karakter_kutulari) >= 3:
        min_x = max(0, min([b[0] for b in karakter_kutulari]) - 4)
        min_y = max(0, min([b[1] for b in karakter_kutulari]) - 3)
        max_x = min(w_plaka, max([b[0] + b[2] for b in karakter_kutulari]) + 4)
        max_y = min(h_plaka, max([b[1] + b[3] for b in karakter_kutulari]) + 3)
    else:
        # Karakterler net ayrilamadiysa guvenli sabit ic kesim (Fallback)
        min_x = tr_sinir_x + 2
        min_y = 6
        max_x = w_plaka - 6
        max_y = h_plaka - 6

    kw = max_x - min_x
    kh = max_y - min_y

    kirpilmis = duz_plaka[min_y:max_y, min_x:max_x]

    # Ana video karesine geri eslemek uzere bagil oranlar
    rx = min_x / float(w_plaka)
    ry = min_y / float(h_plaka)
    rw = kw / float(w_plaka)
    rh = kh / float(h_plaka)

    return kirpilmis, (rx, ry, rw, rh)

def plaka_bul(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    sobelx = cv2.Sobel(blur, cv2.CV_8U, 1, 0, ksize=3)
    _, th = cv2.threshold(sobelx, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (33, 3))
    morf = cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(morf, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    plakalar = []

    for cnt in contours:
        alan = cv2.contourArea(cnt)
        if alan < MIN_ALAN:
            continue

        x, y, w, h = cv2.boundingRect(cnt)
        if h == 0 or w == 0:
            continue

        oran = w / float(h)
        if not (MIN_ORAN <= oran <= MAX_ORAN):
            continue

        if w < MIN_PLAKA_GENISLIK:
            continue

        kutu_alani = w * h
        solidity = float(alan) / kutu_alani
        if solidity < MIN_SOLIDITY:
            continue

        bolge_gray = gray[y:y+h, x:x+w]
        if np.mean(bolge_gray) < MIN_PARLAKLIK:
            continue

        # 1. Asama: Perspektif Duzeltme
        rect = cv2.minAreaRect(cnt)
        box = cv2.boxPoints(rect)
        duz_plaka = perspektif_duzelt(frame, box.astype("float32"))

        # 2. Asama: Karakter Odakli Hassas Tespit
        karakter_gorseli, ic_oranlar = karakter_alani_izole_et(duz_plaka)

        plakalar.append((x, y, w, h, duz_plaka, karakter_gorseli, ic_oranlar))

    return plakalar

def cift_kutu_ciz(frame, dis_bbox, ic_oranlar, etiket_dis, renk_dis, renk_ic):
    """
    Kamera ekraninda 1. Tespit (Dis Kutu) ve 2. Tespit (Ic Kutu)
    olmak uzere iki katmanli ic ice dikdortgen cizer.
    """
    x, y, w, h = dis_bbox
    rx, ry, rw, rh = ic_oranlar

    # Ic kutu koordinatlarini hesapla
    ix = int(x + rx * w)
    iy = int(y + ry * h)
    iw = int(rw * w)
    ih = int(rh * h)

    # 1. DETECTION (Dis Kutu - Plakanin Tamami)
    cv2.rectangle(frame, (x, y), (x + w, y + h), renk_dis, 2)
    cv2.putText(frame, etiket_dis, (x, y - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, renk_dis, 2)

    # 2. DETECTION (Ic Kutu - Sadece Karakter Bolgesi)
    cv2.rectangle(frame, (ix, iy), (ix + iw, iy + ih), renk_ic, 2)
    cv2.putText(frame, "2. DETECT: Karakterler", (ix, iy + ih + 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, renk_ic, 1)

    return frame

class PlakaTracker:
    def __init__(self):
        self.tracker = None
        self.aktif = False
        self.kayip_sayaci = 0
        self.son_bbox = None

    def _tracker_olustur(self):
        if hasattr(cv2, 'TrackerMOSSE_create'):
            return cv2.TrackerMOSSE_create()
        elif hasattr(cv2, 'legacy') and hasattr(cv2.legacy, 'TrackerMOSSE_create'):
            return cv2.legacy.TrackerMOSSE_create()
        return cv2.TrackerKCF.create()

    def baslat(self, frame, x, y, w, h):
        self.tracker = self._tracker_olustur()
        self.tracker.init(frame, (x, y, w, h))
        self.aktif = True
        self.kayip_sayaci = 0
        self.son_bbox = (x, y, w, h)

    def guncelle(self, frame):
        if not self.aktif or self.tracker is None:
            return False, None

        basari, bbox = self.tracker.update(frame)

        if basari:
            x, y, w, h = [int(v) for v in bbox]
            self.son_bbox = (x, y, w, h)
            self.kayip_sayaci = 0
            return True, (x, y, w, h)
        else:
            self.kayip_sayaci += 1
            if self.kayip_sayaci >= TRACKER_KAYIP_ESIGI:
                self.sifirla()
            return False, None

    def sifirla(self):
        self.tracker = None
        self.aktif = False
        self.kayip_sayaci = 0
        self.son_bbox = None