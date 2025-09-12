from PySide6.QtWidgets import QDialog, QLabel, QVBoxLayout, QProgressBar
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

class SplashScreen(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setFixedSize(640, 400)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        logo = QLabel()
        logo.setPixmap(QPixmap("assets/logo.png").scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(logo)

        title = QLabel("MED IDEA")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #344995;")
        layout.addWidget(title)

        subtitle = QLabel("E-Defter Analiz Platformu")
        subtitle.setStyleSheet("font-size: 16px; color: #555;")
        layout.addWidget(subtitle)

        progress = QProgressBar()
        progress.setRange(0, 0)  # Sonsuz yükleme efekti
        progress.setFixedWidth(300)
        layout.addWidget(progress)

        self.setLayout(layout)
