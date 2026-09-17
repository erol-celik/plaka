import cv2
import threading
import time
import os
from flask import Flask, Response, render_template, jsonify
from camera import Kamera
from detector import plaka_bul, cift_kutu_ciz, PlakaTracker, karakter_alani_izole_et
from ocr import plaka_oku, turkce_plaka_mi, guvenilir_mi
from config import (FLASK_HOST, FLASK_PORT, OCR_HER_N_KAREDE,
                    KUTU_RENK_DIS_NORMAL, KUTU_RENK_IC_NORMAL,
                    KUTU_RENK_DIS_DOGRULANDI, KUTU_RENK_IC_DOGRULANDI,
                    CORE_SISTEM_KAMERA, CORE_DETECTOR, CORE_OCR)

app = Flask(__name__)

kamera = Kamera()
tracker = PlakaTracker()

durum = {
    "mesaj": "Plaka araniyor...",
    "sinif": "araniyor",
    "plaka": None
}
durum_lock = threading.Lock()

ocr_kuyruk_lock = threading.Lock()
ocr_bekleyen = None

frame_lock = threading.Lock()
son_frame = None

ocr_gorunum_lock = threading.Lock()
son_ocr_gri = None

kare_sayaci = 0
son_plaka = None
aktif_ic_oranlar = (0.15, 0.10, 0.82, 0.80)  # Default fallback oranlari

def durum_guncelle(mesaj, sinif, plaka=None):
    with durum_lock:
        durum["mesaj"] = mesaj
        durum["sinif"] = sinif
        if plaka is not None:
            durum["plaka"] = plaka

def detector_dongusu():
    global kare_sayaci, son_frame, ocr_bekleyen, son_plaka, aktif_ic_oranlar
    
    # Deteksiyon Core 1 uzerinde calisir
    try:
        os.sched_setaffinity(0, CORE_DETECTOR)
    except Exception:
        pass

    while True:
        frame = kamera.kare_al()
        if frame is None:
            time.sleep(0.01)
            continue

        kare_sayaci += 1

        if tracker.aktif:
            basari, bbox = tracker.guncelle(frame)

            if basari:
                x, y, w, h = bbox
                etiket = f"✓ {son_plaka}" if son_plaka else "1. DETECT: Takip"
                renk_dis = KUTU_RENK_DIS_DOGRULANDI if son_plaka else KUTU_RENK_DIS_NORMAL
                renk_ic = KUTU_RENK_IC_DOGRULANDI if son_plaka else KUTU_RENK_IC_NORMAL

                # Ic ice cift dikdortgen ciz
                frame = cift_kutu_ciz(frame, (x, y, w, h), aktif_ic_oranlar, etiket, renk_dis, renk_ic)

                if son_plaka is None and kare_sayaci % OCR_HER_N_KAREDE == 0:
                    bolge = frame[y:y+h, x:x+w]
                    if bolge.size > 0:
                        # Takip edilen bolgeden 2. detection ile karakterleri kes
                        karakter_alani, yeni_oranlar = karakter_alani_izole_et(bolge)
                        aktif_ic_oranlar = yeni_oranlar
                        with ocr_kuyruk_lock:
                            if ocr_bekleyen is None:
                                ocr_bekleyen = karakter_alani.copy()
            else:
                if not tracker.aktif:
                    son_plaka = None
                    durum_guncelle("Plaka araniyor...", "araniyor")

        else:
            plakalar = plaka_bul(frame)

            if plakalar:
                # En buyuk alana sahip plakayi al
                x, y, w, h, duz_plaka, karakter_gorseli, ic_oranlar = max(plakalar, key=lambda p: p[2] * p[3])
                aktif_ic_oranlar = ic_oranlar

                frame = cift_kutu_ciz(frame, (x, y, w, h), aktif_ic_oranlar,
                                      "1. DETECT: Bulundu", KUTU_RENK_DIS_NORMAL, KUTU_RENK_IC_NORMAL)
                
                tracker.baslat(frame, x, y, w, h)
                durum_guncelle("Plaka tespit edildi, karakterler izole ediliyor...", "okunuyor")

                # OCR'a dogrudan 2. Asamada izole edilen karakter alani iletilir
                with ocr_kuyruk_lock:
                    if ocr_bekleyen is None:
                        ocr_bekleyen = karakter_gorseli.copy()
            else:
                durum_guncelle("Plaka araniyor...", "araniyor")

        with frame_lock:
            son_frame = frame.copy()

        time.sleep(0.005)

def ocr_dongusu():
    global ocr_bekleyen, son_plaka, son_ocr_gri
    
    # OCR Core 2 ve 3 uzerinde calisir
    try:
        os.sched_setaffinity(0, CORE_OCR)
    except Exception:
        pass

    while True:
        karakter_bolgesi = None
        with ocr_kuyruk_lock:
            if ocr_bekleyen is not None:
                karakter_bolgesi = ocr_bekleyen
                ocr_bekleyen = None

        if karakter_bolgesi is None:
            time.sleep(0.02)
            continue

        metin, skor, gri_bolge = plaka_oku(karakter_bolgesi)

        # Sag ustte gosterilecek onizleme karesini guncelle
        if gri_bolge is not None:
            with ocr_gorunum_lock:
                son_ocr_gri = gri_bolge.copy()

        if not turkce_plaka_mi(metin):
            continue

        if guvenilir_mi(skor):
            son_plaka = metin
            durum_guncelle(f"✓ DOGRULANDI: {metin} (%{int(skor*100)})", "dogrulandi", plaka=metin)
        else:
            durum_guncelle(f"Okunuyor... {metin} (%{int(skor*100)})", "okunuyor")

def video_akisi():
    while True:
        with frame_lock:
            frame = son_frame.copy() if son_frame is not None else None

        if frame is None:
            time.sleep(0.03)
            continue

        # Sag ust koseye 2. DETECT ile filtrelenen nihai karakter karesini bas
        with ocr_gorunum_lock:
            gri = son_ocr_gri.copy() if son_ocr_gri is not None else None

        if gri is not None and gri.size > 0:
            try:
                tw = 160
                oran = tw / float(gri.shape[1])
                th = int(gri.shape[0] * oran)
                th = max(25, min(th, 65))

                thumb = cv2.resize(gri, (tw, th))
                thumb_bgr = cv2.cvtColor(thumb, cv2.COLOR_GRAY2BGR)

                fh, fw, _ = frame.shape
                y1, y2 = 10, 10 + th
                x1, x2 = fw - tw - 10, fw - 10

                frame[y1:y2, x1:x2] = thumb_bgr
                cv2.rectangle(frame, (x1 - 1, y1 - 1), (x2 + 1, y2 + 1), (255, 255, 0), 1)
                cv2.putText(frame, "2. DETECT GIRDISI", (x1, y1 - 3),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 0), 1)
            except Exception:
                pass

        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               buffer.tobytes() + b'\r\n')
        time.sleep(0.03)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(video_akisi(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/durum')
def durum_endpoint():
    with durum_lock:
        return jsonify(durum)

if __name__ == '__main__':
    # Core 0: Web Server ve OS
    try:
        os.sched_setaffinity(0, CORE_SISTEM_KAMERA)
    except Exception:
        pass

    kamera.baslat()
    t1 = threading.Thread(target=detector_dongusu, daemon=True)
    t1.start()
    t2 = threading.Thread(target=ocr_dongusu, daemon=True)
    t2.start()
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=False, threaded=True)