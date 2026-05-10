from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QStackedWidget, QFrame
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import QTimer

import cv2
import os
from datetime import datetime

from core.utils import load_config, save_config
from core.camera import CameraStream
from core.detector import PlateDetector
from core.voter import PlateVoter
from core.arduino import kapi_ac
from db.models import get_subscriber, add_entry

from ui.subscribers_page import SubscribersPage
from ui.entries_today_page import EntriesTodayPage
from ui.monthly_page import MonthlyPage
from ui.settings_page import SettingsPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ALPR Pro")
        self.setMinimumSize(1200, 700)

        # GLOBAL TEXT COLOR (SİYAH)
        self.setStyleSheet("""
            QLabel, QLineEdit, QTableWidget, QTableWidgetItem {
                color: #000000;
            }
        """)

        self.cfg = load_config()
        self.camera_url, self.camera_type = self._get_camera()
        self.cam = CameraStream(self.camera_url, self.camera_type)
        self.detector = PlateDetector(self.cfg)
        self.voter = PlateVoter(
            self.cfg["voting"]["buffer_size"],
            self.cfg["voting"]["min_count"],
            self.cfg["voting"]["min_ratio"],
            self.cfg["voting"]["lock_timeout"]
        )

        # kayıt için
        self.recording = False
        self.writer = None
        self.record_path = self.cfg.get("recordings_path", "recordings")
        os.makedirs(self.record_path, exist_ok=True)

        root = QWidget()
        root_layout = QHBoxLayout()
        root_layout.setContentsMargins(0, 0, 0, 0)
        root.setLayout(root_layout)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("background-color:#F5F7FB;")
        side_layout = QVBoxLayout()
        side_layout.setContentsMargins(12, 12, 12, 12)
        side_layout.setSpacing(10)

        title = QLabel("ALPR Pro")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color:#1E293B;")
        side_layout.addWidget(title)

        self.btn_live = QPushButton("Canlı Görüntü")
        self.btn_subs = QPushButton("Aboneler")
        self.btn_today = QPushButton("Bugünün Girişleri")
        self.btn_monthly = QPushButton("Aylık Girişler")
        self.btn_settings = QPushButton("Ayarlar")

        for b in [self.btn_live, self.btn_subs, self.btn_today, self.btn_monthly, self.btn_settings]:
            b.setStyleSheet("""
                QPushButton {
                    background: #FFFFFF;
                    border: 1px solid #E2E8F0;
                    padding: 10px;
                    text-align: left;
                    border-radius: 8px;
                    color:#1E293B;
                }
                QPushButton:hover { background:#E6F0FF; }
            """)
            side_layout.addWidget(b)

        side_layout.addStretch()
        sidebar.setLayout(side_layout)

        # Content
        content = QFrame()
        content.setStyleSheet("background-color:#FFFFFF;")
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(18, 18, 18, 18)

        header = QLabel("Canlı İzleme")
        header.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        header.setStyleSheet("color:#0F172A;")
        content_layout.addWidget(header)

        self.stack = QStackedWidget()
        self.live_page = self._build_live_page()
        self.subs_page = SubscribersPage()
        self.today_page = EntriesTodayPage()
        self.monthly_page = MonthlyPage()
        self.settings_page = SettingsPage(self.cfg, self.on_settings_changed)

        self.stack.addWidget(self.live_page)
        self.stack.addWidget(self.subs_page)
        self.stack.addWidget(self.today_page)
        self.stack.addWidget(self.monthly_page)
        self.stack.addWidget(self.settings_page)

        content_layout.addWidget(self.stack)
        content.setLayout(content_layout)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(content)
        self.setCentralWidget(root)

        self.btn_live.clicked.connect(lambda: self._switch(0, "Canlı İzleme"))
        self.btn_subs.clicked.connect(lambda: self._switch(1, "Aboneler"))
        self.btn_today.clicked.connect(lambda: self._switch(2, "Bugünün Girişleri"))
        self.btn_monthly.clicked.connect(lambda: self._switch(3, "Aylık Girişler"))
        self.btn_settings.clicked.connect(lambda: self._switch(4, "Ayarlar"))

        self.header = header

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def _build_live_page(self):
        w = QWidget()
        layout = QVBoxLayout()

        self.video_label = QLabel("Kamera bekleniyor...")
        self.video_label.setStyleSheet("background:#F8FAFC; border:1px solid #E2E8F0;")
        layout.addWidget(self.video_label)

        self.btn_record = QPushButton("Kayıt Başlat")
        self.btn_record.setStyleSheet("""
            QPushButton {
                background: #0EA5E9;
                color: white;
                border-radius: 8px;
                padding: 8px 14px;
            }
            QPushButton:hover { background:#0284C7; }
        """)
        self.btn_record.clicked.connect(self.toggle_record)
        layout.addWidget(self.btn_record)

        self.record_status = QLabel("Kayıt: Kapalı")
        layout.addWidget(self.record_status)

        w.setLayout(layout)
        return w

    def toggle_record(self):
        self.recording = not self.recording
        if not self.recording:
            if self.writer:
                try:
                    self.writer.release()
                except Exception:
                    pass
                self.writer = None
            self.btn_record.setText("Kayıt Başlat")
            self.record_status.setText("Kayıt: Kapalı")
        else:
            self.btn_record.setText("Kayıt Durdur")
            self.record_status.setText("Kayıt: Açık")

    def _switch(self, index, title):
        self.stack.setCurrentIndex(index)
        self.header.setText(title)

    def _get_camera(self):
        cams = self.cfg.get("cameras", [])
        active = self.cfg.get("active_camera")
        if not cams:
            return self.cfg.get("rtsp_url", ""), "rtsp"

        selected = None
        for c in cams:
            if c["name"] == active:
                selected = c
                break
        if not selected:
            selected = cams[0]

        if selected.get("type") == "ipwebcam":
            return selected.get("ipwebcam_url", ""), "ipwebcam"
        return selected.get("rtsp_url", ""), "rtsp"

    def on_settings_changed(self, new_cfg):
        self.cfg = new_cfg
        save_config(self.cfg)
        self.camera_url, self.camera_type = self._get_camera()
        self.cam = CameraStream(self.camera_url, self.camera_type)

        self.record_path = self.cfg.get("recordings_path", "recordings")
        os.makedirs(self.record_path, exist_ok=True)

    def update_frame(self):
        frame = self.cam.read()
        if frame is None:
            # siyah ekran + mesaj
            self.video_label.setText("Kamera bağlantısı yok.\nLütfen kamerayı bağlayın.")
            self.video_label.setStyleSheet("background:#000000; color:#FFFFFF; font-size:18px;")
            return

        vehicles, plates = self.detector.process_frame(frame)

        # araç kutuları
        for (x1, y1, x2, y2) in vehicles:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 120, 255), 2)
            cv2.putText(frame, "vehicle", (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 120, 255), 2)

        # plaka kutuları + yazı
        for (x1, y1, x2, y2, text) in plates:
            stable = self.voter.update(x1, y1, x2, y2, text)
            label = stable if stable else text
            color = (0, 170, 0) if stable else (0, 180, 220)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label, (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

            # ✅ Plaka netleştiyse ve kayıtlıysa kapı aç
            if stable and get_subscriber(stable):
                kapi_ac()
                add_entry(stable, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), True)

        # kayıt
        if self.recording:
            if self.writer is None:
                h, w = frame.shape[:2]
                filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".mp4"
                path = os.path.join(self.record_path, filename)
                fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                self.writer = cv2.VideoWriter(path, fourcc, 25, (w, h))
            self.writer.write(frame)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        from PyQt6.QtGui import QImage, QPixmap
        img = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888)
        self.video_label.setPixmap(QPixmap.fromImage(img))