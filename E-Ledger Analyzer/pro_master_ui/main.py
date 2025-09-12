import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from ui.splash_screen import SplashScreen
from ui.main_window import MainWindow
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

def main():
    app = QApplication(sys.argv)

    splash = SplashScreen()
    splash.show()

    # Kalıcı pencere referansı
    global window
    window = MainWindow()

    def show_main():
        splash.close()
        window.show()

    QTimer.singleShot(2500, show_main)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
