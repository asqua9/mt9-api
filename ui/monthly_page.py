from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QLineEdit, QLabel
from datetime import datetime
from db.models import list_entries_month

class MonthlyPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        top = QHBoxLayout()
        self.month_input = QLineEdit(datetime.now().strftime("%Y-%m"))
        self.btn_load = QPushButton("Aylık Listele")
        top.addWidget(QLabel("Ay (YYYY-MM):"))
        top.addWidget(self.month_input)
        top.addWidget(self.btn_load)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Plaka", "Zaman", "Abone?"])

        self.btn_load.clicked.connect(self.load_data)

        layout.addLayout(top)
        layout.addWidget(self.table)
        self.setLayout(layout)
        self.load_data()

    def load_data(self):
        month = self.month_input.text().strip()
        rows = list_entries_month(month)
        self.table.setRowCount(0)
        for plate, ts, is_sub in rows:
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(plate))
            self.table.setItem(r, 1, QTableWidgetItem(ts))
            self.table.setItem(r, 2, QTableWidgetItem("Evet" if is_sub else "Hayır"))