import cv2
import os
import threading
import time
from config import KAMERA_INDEX, KAMERA_GENISLIK, KAMERA_YUKSEKLIK, KAMERA_FPS, CORE_SISTEM_KAMERA

class Kamera:
    def __init__(self):
        self.cap = cv2.VideoCapture(KAMERA_INDEX)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, KAMERA_GENISLIK)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, KAMERA_YUKSEKLIK)
        self.cap.set(cv2.CAP_PROP_FPS, KAMERA_FPS)
        self.frame = None
        self.lock = threading.Lock()
        self.calisiyor = False

    def baslat(self):
        self.calisiyor = True
        threading.Thread(target=self._oku, daemon=True).start()

    def _oku(self):
        # Kamera okuma dongusu Core 0 uzerine sabitlenir
        try:
            os.sched_setaffinity(0, CORE_SISTEM_KAMERA)
        except Exception:
            pass

        while self.calisiyor:
            ret, frame = self.cap.read()
            if ret:
                with self.lock:
                    self.frame = frame
            else:
                time.sleep(0.005)

    def kare_al(self):
        with self.lock:
            return self.frame.copy() if self.frame is not None else None

    def durdur(self):
        self.calisiyor = False
        if self.cap.isOpened():
            self.cap.release()