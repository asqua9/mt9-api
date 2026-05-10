from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QLabel, QTableWidget,
    QTableWidgetItem, QMessageBox
)
from db.models import add_subscriber, update_subscriber, delete_subscriber, list_subscribers, get_subscriber

class SubscribersPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        form = QHBoxLayout()
        self.plate = QLineEdit()
        self.name = QLineEdit()
        self.phone = QLineEdit()
        self.note = QLineEdit()
        self.plate.setPlaceholderText("Plaka")
        self.name.setPlaceholderText("İsim")
        self.phone.setPlaceholderText("Telefon")
        self.note.setPlaceholderText("Not")
        form.addWidget(self.plate)
        form.addWidget(self.name)
        form.addWidget(self.phone)
        form.addWidget(self.note)

        btns = QHBoxLayout()
        self.btn_add = QPushButton("Ekle")
        self.btn_update = QPushButton("Düzenle")
        self.btn_delete = QPushButton("Sil")
        self.btn_refresh = QPushButton("Yenile")
        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_update)
        btns.addWidget(self.btn_delete)
        btns.addWidget(self.btn_refresh)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Plaka", "İsim", "Telefon", "Not"])
        self.table.cellClicked.connect(self.on_select)

        layout.addLayout(form)
        layout.addLayout(btns)
        layout.addWidget(self.table)

        self.setLayout(layout)

        self.btn_add.clicked.connect(self.on_add)
        self.btn_update.clicked.connect(self.on_update)
        self.btn_delete.clicked.connect(self.on_delete)
        self.btn_refresh.clicked.connect(self.load_data)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        for row in list_subscribers():
            r = self.table.rowCount()
            self.table.insertRow(r)
            for c, val in enumerate(row):
                self.table.setItem(r, c, QTableWidgetItem(str(val)))

    def on_select(self, row, col):
        plate = self.table.item(row, 0).text()
        data = get_subscriber(plate)
        if data:
            self.plate.setText(data[0])
            self.name.setText(data[1] or "")
            self.phone.setText(data[2] or "")
            self.note.setText(data[3] or "")

    def on_add(self):
        if not self.plate.text().strip():
            QMessageBox.warning(self, "Uyarı", "Plaka zorunludur.")
            return
        add_subscriber(self.plate.text().strip(), self.name.text(), self.phone.text(), self.note.text())
        self.load_data()

    def on_update(self):
        if not self.plate.text().strip():
            QMessageBox.warning(self, "Uyarı", "Plaka zorunludur.")
            return
        update_subscriber(self.plate.text().strip(), self.name.text(), self.phone.text(), self.note.text())
        self.load_data()

    def on_delete(self):
        plate = self.plate.text().strip()
        if not plate:
            QMessageBox.warning(self, "Uyarı", "Silmek için plaka seç.")
            return
        delete_subscriber(plate)
        self.load_data()