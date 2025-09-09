import sys
from PySide6.QtWidgets import QApplication
from main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Stili yükle
    try:
        with open("styles.qss", "r") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("styles.qss bulunamadı. Varsayılan stil kullanılacak.")

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
