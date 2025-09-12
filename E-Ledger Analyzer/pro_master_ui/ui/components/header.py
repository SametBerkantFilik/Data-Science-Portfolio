from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QHBoxLayout
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt

class HeaderWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("""
            background-color: #f4f6f8;
            padding: 10px 20px;
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.title_label = QLabel("📁 E-Defter Analiz Platformu")
        self.title_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.title_label.setStyleSheet("color: #111827;")

        self.theme_button = QPushButton("🌙 Tema")
        self.theme_button.setCursor(Qt.PointingHandCursor)
        self.theme_button.setFixedHeight(30)
        self.theme_button.setStyleSheet("""
            QPushButton {
                background-color: #e5e7eb;
                border: none;
                padding: 5px 10px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #d1d5db;
            }
        """)

        layout.addWidget(self.title_label)
        layout.addStretch()
        layout.addWidget(self.theme_button)
