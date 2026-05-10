import cv2
import time
import requests
import numpy as np

class CameraStream:
    def __init__(self, url, cam_type="rtsp"):
        self.url = url
        self.cam_type = cam_type
        self.cap = None
        self.last_fail = 0

        # ipwebcam için snapshot url üret
        if self.cam_type == "ipwebcam":
            if self.url.endswith("/video"):
                self.snapshot_url = self.url.replace("/video", "/shot.jpg")
            else:
                self.snapshot_url = self.url

    def open(self):
        try:
            if self.cap:
                self.cap.release()
            if self.cam_type == "ipwebcam":
                self.cap = None  # snapshot modunda VideoCapture yok
            else:
                self.cap = cv2.VideoCapture(self.url, cv2.CAP_FFMPEG)
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        except Exception:
            self.cap = None

    def read(self):
        # IP Webcam snapshot
        if self.cam_type == "ipwebcam":
            try:
                r = requests.get(self.snapshot_url, timeout=2)
                if r.status_code != 200:
                    return None
                img_array = np.asarray(bytearray(r.content), dtype=np.uint8)
                frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                return frame
            except Exception:
                return None

        # RTSP
        if not self.cap or not self.cap.isOpened():
            now = time.time()
            if now - self.last_fail > 2:
                self.last_fail = now
                self.open()
            return None

        try:
            ret, frame = self.cap.read()
            if not ret or frame is None:
                time.sleep(0.5)
                return None
            return frame
        except Exception:
            return None

    def release(self):
        try:
            if self.cap:
                self.cap.release()
        except Exception:
            pass