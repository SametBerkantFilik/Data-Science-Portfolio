from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel,
    QHBoxLayout, QStackedWidget, QMainWindow, QToolButton, QApplication
)
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtCore import Qt
import os
print("Logo gerçekten var mı?", os.path.exists("c:/Users/medbu/OneDrive/Masaüstü/edefter_analiz/pro_master_ui/assets/logo.png"))


class SidebarWidget(QWidget):
    def __init__(self, switch_callback):
        super().__init__()
        self.expanded = True
        self.setFixedWidth(240)

        self.setStyleSheet("""
            QWidget#sidebar {
                background-color: #1f2937;
                border-right: 1px solid #374151;
            }
            QLabel#logoLabel {
                color: #3b82f6;
                font-size: 20px;
                font-weight: 700;
            }
            QPushButton {
                background-color: transparent;
                color: #9ca3af;
                padding: 10px 16px;
                border: none;
                text-align: left;
                font-weight: 500;
                font-size: 14px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #374151;
                color: #fff;
            }
            QPushButton:checked {
                background-color: #2563eb;
                color: #fff;
            }
            QLabel.footerLabel {
                color: #6b7280;
                font-size: 12px;
            }
        """)

        self.setObjectName("sidebar")

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(10)

        # Header
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 20, 10, 10)

        logo_icon = QLabel() 
        # Yol ayarlama
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, "..", "..", "assets", "logo.png")
        logo_path = os.path.normpath(logo_path)

        # QPixmap doğrudan dosyadan yükleniyor
        pixmap = QPixmap(logo_path)

        # Kontrol
        print(f"Logo path: {logo_path}")
        if pixmap.isNull():
            print("❌ Logo yüklenemedi!")
        else:
            print("✅ Logo yüklendi!")

        # Ölçekleme
        pixmap = pixmap.scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo_icon.setPixmap(pixmap)
        logo_icon.setFixedSize(32, 32)

        # 2) MED IDEA başlığı
        self.logo = QLabel("MED IDEA")
        self.logo.setObjectName("logoLabel")
        self.logo.setFont(QFont("Segoe UI", 20, QFont.Bold))
        header_layout.addWidget(self.logo)

        header_layout.addStretch()

        # 3) Toggle düğmesi
        self.toggle_btn = QToolButton()
        self.toggle_btn.setText("\u2630")
        self.toggle_btn.setStyleSheet("color: #9ca3af; font-size: 16px;")
        self.toggle_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_btn.clicked.connect(self.toggle_sidebar)
        header_layout.addWidget(self.toggle_btn)

        self.layout.addWidget(header)

        # Menu
        self.buttons = {}
        self.menu_items = [
            ("📁", "XML Yükle", "xml"),
            ("📈", "Excel Mizan", "excel"),
            ("📊", "Mizan", "mizan"),
            ("💰", "Gelir", "gelir"),
            ("📘", "Bilanço", "bilanco"),
            ("📄", "Özet", "ozet"),
            ("📚", "Kayıtlar", "kayitlar"),
            ("📊", "Oranlar", "oranlar"),
            ("📤", "Aktarım", "export"),
        ]


        for icon, label, key in self.menu_items:
            btn = QPushButton(f"{icon}  {label}")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setCheckable(True)
            btn.setToolTip(label)
            btn.clicked.connect(lambda checked, k=key: (self.set_active(k), switch_callback(k)))
            self.layout.addWidget(btn)
            self.buttons[key] = btn

        self.layout.addStretch()

        # Footer
        self.footer = QVBoxLayout()
        self.footer.setContentsMargins(10, 0, 10, 10)
        self.user_label = QLabel("👤 MED IDEA")
        self.user_label.setObjectName("footerLabel")
        self.version_label = QLabel("Versiyon: v1.0.0")
        self.version_label.setObjectName("footerLabel")
        self.logout_btn = QPushButton("🔒 Çıkış")
        self.logout_btn.setCursor(Qt.PointingHandCursor)
        self.logout_btn.clicked.connect(QApplication.instance().quit)

        self.footer.addWidget(self.user_label)
        self.footer.addWidget(self.version_label)
        self.footer.addWidget(self.logout_btn)

        footer_widget = QWidget()
        footer_widget.setLayout(self.footer)
        self.layout.addWidget(footer_widget)

    def set_active(self, key):
        for k, btn in self.buttons.items():
            btn.setChecked(k == key)

    def toggle_sidebar(self):
        self.expanded = not self.expanded
        self.setFixedWidth(240 if self.expanded else 72)
        self.logo.setVisible(self.expanded)
        self.user_label.setVisible(self.expanded)
        self.version_label.setVisible(self.expanded)

        for icon, label, key in self.menu_items:
            if self.expanded:
                self.buttons[key].setText(f"{icon}  {label}")
            else:
                self.buttons[key].setText(f"{icon}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MED IDEA UI")
        self.resize(1000, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        self.stack = QStackedWidget()
        self.sidebar = SidebarWidget(self.switch_page)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stack)

        self.pages = {}
        for key in [item[2] for item in self.sidebar.menu_items]:
            page = QLabel(f"Sayfa: {key}")
            page.setAlignment(Qt.AlignCenter)
            self.stack.addWidget(page)
            self.pages[key] = page

        self.switch_page("xml")

    def switch_page(self, key):
        for i in range(self.stack.count()):
            widget = self.stack.widget(i)
            if widget == self.pages[key]:
                self.stack.setCurrentIndex(i)
                self.sidebar.set_active(key)
                break