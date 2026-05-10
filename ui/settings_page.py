from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QFileDialog, QStackedWidget
)

class SettingsPage(QWidget):
    def __init__(self, cfg, on_save):
        super().__init__()
        self.cfg = cfg
        self.on_save = on_save

        self.setStyleSheet("""
            QLabel, QLineEdit, QComboBox, QPushButton {
                color: #000000;
            }
        """)

        layout = QVBoxLayout()

        # Kamera listesi
        row0 = QHBoxLayout()
        row0.addWidget(QLabel("Kayıtlı Kameralar:"))
        self.camera_list = QComboBox()
        self._load_cameras()
        self.camera_list.currentIndexChanged.connect(self.on_camera_selected)
        row0.addWidget(self.camera_list)

        # Kamera adı
        row_name = QHBoxLayout()
        row_name.addWidget(QLabel("Kamera Adı:"))
        self.name_input = QLineEdit()
        row_name.addWidget(self.name_input)

        # Kamera türü
        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Kamera Türü:"))
        self.type_box = QComboBox()
        self.type_box.addItems(["rtsp", "ipwebcam"])
        self.type_box.currentTextChanged.connect(self._toggle_type_fields)
        row1.addWidget(self.type_box)

        # RTSP alanları
        rtsp_widget = QWidget()
        rtsp_layout = QHBoxLayout()
        rtsp_layout.addWidget(QLabel("RTSP URL:"))
        self.rtsp_input = QLineEdit()
        rtsp_layout.addWidget(self.rtsp_input)
        rtsp_widget.setLayout(rtsp_layout)

        # IP Webcam alanları
        ip_widget = QWidget()
        ip_layout = QHBoxLayout()
        ip_layout.addWidget(QLabel("IP Webcam URL:"))
        self.ip_input = QLineEdit()
        ip_layout.addWidget(self.ip_input)
        ip_widget.setLayout(ip_layout)

        # stack
        self.type_stack = QStackedWidget()
        self.type_stack.addWidget(rtsp_widget)
        self.type_stack.addWidget(ip_widget)

        # Kayıt klasörü
        row4 = QHBoxLayout()
        row4.addWidget(QLabel("Kayıt Klasörü:"))
        self.record_input = QLineEdit(self.cfg.get("recordings_path", "recordings"))
        self.btn_browse = QPushButton("Seç")
        self.btn_browse.clicked.connect(self.browse_folder)
        row4.addWidget(self.record_input)
        row4.addWidget(self.btn_browse)

        # Kaydet butonu
        self.btn_save = QPushButton("Kaydet ve Uygula")
        self.btn_save.clicked.connect(self.save)

        layout.addLayout(row0)
        layout.addLayout(row_name)
        layout.addLayout(row1)
        layout.addWidget(self.type_stack)
        layout.addLayout(row4)
        layout.addWidget(self.btn_save)
        layout.addStretch()
        self.setLayout(layout)

        self._load_selected_camera()

    def _load_cameras(self):
        self.camera_list.clear()
        cams = self.cfg.get("cameras", [])
        for c in cams:
            self.camera_list.addItem(c["name"])

    def _load_selected_camera(self):
        active = self.cfg.get("active_camera")
        cams = self.cfg.get("cameras", [])
        if cams:
            idx = 0
            if active:
                for i, c in enumerate(cams):
                    if c["name"] == active:
                        idx = i
                        break
            self.camera_list.setCurrentIndex(idx)
            self._fill_from_camera(cams[idx])

    def _fill_from_camera(self, cam):
        self.name_input.setText(cam.get("name", ""))
        self.type_box.setCurrentText(cam.get("type", "rtsp"))
        self.rtsp_input.setText(cam.get("rtsp_url", ""))
        self.ip_input.setText(cam.get("ipwebcam_url", ""))
        self._toggle_type_fields(self.type_box.currentText())

    def on_camera_selected(self):
        cams = self.cfg.get("cameras", [])
        idx = self.camera_list.currentIndex()
        if 0 <= idx < len(cams):
            self._fill_from_camera(cams[idx])

    def _toggle_type_fields(self, cam_type):
        if cam_type == "rtsp":
            self.type_stack.setCurrentIndex(0)
        else:
            self.type_stack.setCurrentIndex(1)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Kayıt Klasörü Seç")
        if folder:
            self.record_input.setText(folder)

    def save(self):
        cam = {
            "name": self.name_input.text().strip() or "Kamera",
            "type": self.type_box.currentText(),
            "rtsp_url": self.rtsp_input.text().strip(),
            "ipwebcam_url": self.ip_input.text().strip()
        }

        cams = self.cfg.get("cameras", [])
        # aynı isim varsa güncelle, yoksa ekle
        found = False
        for i, c in enumerate(cams):
            if c["name"] == cam["name"]:
                cams[i] = cam
                found = True
                break
        if not found:
            cams.append(cam)

        self.cfg["cameras"] = cams
        self.cfg["active_camera"] = cam["name"]
        self.cfg["recordings_path"] = self.record_input.text().strip()

        self._load_cameras()
        self.on_save(self.cfg)