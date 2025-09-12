from PySide6.QtWidgets import QMainWindow, QTabWidget
from ui.pages.nakit_akim_new_page import NakitAkimNewPage
from ui.pages.main_panel_page import MainPanelPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📊 E-Defter Finansal Analiz Paneli")
        self.setGeometry(200, 100, 1100, 800)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Genel Finans Paneli
        self.main_panel = MainPanelPage()
        self.tabs.addTab(self.main_panel, "📊 Genel Finans")

        # Nakit Akım Yeni Sekme
        self.nakit_akim_page = NakitAkimNewPage()
        self.tabs.addTab(self.nakit_akim_page, "💵 Nakit Akım")
