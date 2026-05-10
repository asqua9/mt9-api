import sys
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow
from db.database import init_db

def main():
    init_db()
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()