from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel

class EntriesTodayPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Bugünün girişleri listesi burada."))
        self.setLayout(layout)