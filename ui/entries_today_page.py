from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton
from datetime import datetime
from db.models import list_entries_today

class EntriesTodayPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Plaka", "Zaman", "Abone?"])
        self.btn_refresh = QPushButton("Yenile")
        self.btn_refresh.clicked.connect(self.load_data)
        layout.addWidget(self.btn_refresh)
        layout.addWidget(self.table)
        self.setLayout(layout)
        self.load_data()

    def load_data(self):
        today = datetime.now().strftime("%Y-%m-%d")
        rows = list_entries_today(today)
        self.table.setRowCount(0)
        for plate, ts, is_sub in rows:
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(plate))
            self.table.setItem(r, 1, QTableWidgetItem(ts))
            self.table.setItem(r, 2, QTableWidgetItem("Evet" if is_sub else "Hayır"))