from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget, QMessageBox, QFileDialog
)
from ui.components.sidebar import SidebarWidget
from ui.pages.mizan_page import MizanPage
from ui.pages.kayitlar_page import KayitlarPage
from ui.pages.ozet_page import OzetPage
from ui.pages.gelir_page import GelirTablosuPage
from ui.pages.bilanco_page import BilancoPage
from ui.pages.oranlar_page import OranlarPage
from ui.pages.aktarim_page import AktarimPage
from core.parser import parse_e_defter
from core.hesaplama import mizan_uret_excel
from pro_master_ui.core.hesaplama import (
    mizan_uret, gelir_tablosu_hesapla, bilanco_hesapla,
    ozet_verileri_hazirla, FinansalOranlar
)

import pandas as pd

class MainPanelPage(QWidget):
    def __init__(self):
        super().__init__()

        self._mizan = []
        self._onceki_mizan = []
        self._gelir = []
        self._gelir_rakamlar = {}
        self.oran_hesaplayici = None

        main_layout = QVBoxLayout(self)

        # Content area (Sidebar + Pages)
        content_layout = QHBoxLayout()
        self.sidebar = SidebarWidget(self.switch_page)
        content_layout.addWidget(self.sidebar)

        self.pages = QStackedWidget()
        content_layout.addWidget(self.pages)

        container = QWidget()
        container.setLayout(content_layout)
        main_layout.addWidget(container)

        # Sayfalar
        self.page_mizan = MizanPage()
        self.page_kayitlar = KayitlarPage()
        self.page_ozet = OzetPage()
        self.page_gelir = GelirTablosuPage()
        self.page_bilanco = BilancoPage()
        self.page_oran = OranlarPage()
        self.page_aktarim = AktarimPage()

        for page in [
            self.page_mizan, self.page_kayitlar, self.page_ozet,
            self.page_gelir, self.page_bilanco,
            self.page_oran, self.page_aktarim
        ]:
            self.pages.addWidget(page)

        self.page_oran.hesapla_button.clicked.connect(
            lambda: self.page_oran.bagimsiz_oranlari_hesapla(self._mizan)
        )

        self.switch_page("mizan")

    def switch_page(self, key):
        page_map = {
            "mizan": self.page_mizan,
            "kayitlar": self.page_kayitlar,
            "ozet": self.page_ozet,
            "gelir": self.page_gelir,
            "bilanco": self.page_bilanco,
            "oranlar": self.page_oran,
            "export": self.page_aktarim
        }

        if key == "xml":
            self.load_mizan()
        elif key == "onceki_xml":
            self.load_onceki_mizan()
        elif key == "excel":
            self.load_excel_mizan()
        else:
            page = page_map.get(key)
            if page:
                self.pages.setCurrentWidget(page)
                self.sidebar.set_active(key)

    def load_mizan(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Mizan Dosyasını Seç (.xml)", "", "XML Files (*.xml)"
        )
        if not file_path:
            return
        try:
            veriler = parse_e_defter(file_path)
            self._mizan = mizan_uret(veriler, gruplu=True)
            self._hesapla_ve_setle(veriler)
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Mizan yüklenirken hata oluştu:\n{str(e)}")

    def load_onceki_mizan(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Önceki Mizan Dosyasını Seç (.xml / .xlsx)", "",
            "XML Files (*.xml);;Excel Files (*.xlsx *.xls)"
        )
        if not file_path:
            return
        try:
            if file_path.endswith(".xml"):
                veriler = parse_e_defter(file_path)
                self._onceki_mizan = mizan_uret(veriler, gruplu=True)
            else:
                df = pd.read_excel(file_path).fillna(0)
                self._onceki_mizan = mizan_uret_excel(df)
            QMessageBox.information(self, "Başarılı", "Önceki dönem mizan başarıyla yüklendi.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Önceki mizan yüklenirken hata oluştu:\n{str(e)}")

    def load_excel_mizan(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Mizan Dosyasını Seç (.xlsx)", "", "Excel Files (*.xlsx *.xls)"
        )
        if not file_path:
            return
        try:
            df = pd.read_excel(file_path).fillna(0)
            veriler = df.to_dict(orient="records")
            self._mizan = mizan_uret_excel(df)
            self._hesapla_ve_setle(veriler)
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Excel mizan yüklenirken hata oluştu:\n{str(e)}")

    def _hesapla_ve_setle(self, veriler):
        self._gelir, self._gelir_rakamlar = gelir_tablosu_hesapla(self._mizan)
        aktif, pasif = bilanco_hesapla(self._mizan)
        ozet_gelir, ozet_pasif = ozet_verileri_hazirla(self._mizan)
        self.oran_hesaplayici = FinansalOranlar(self._mizan, self._gelir, self._gelir_rakamlar)

        self.page_mizan.set_data(self._mizan)
        self.page_kayitlar.set_data(veriler)
        self.page_ozet.set_data(ozet_gelir, ozet_pasif)
        self.page_gelir.set_data(self._gelir)
        self.page_bilanco.set_data(aktif, pasif)

        onceki_stok, onceki_alacak, onceki_borc = self.page_oran.get_onceki_yil_degerleri()
        self.oran_hesaplayici.set_onceki_yil_degerleri(onceki_stok, onceki_alacak, onceki_borc)

        self.page_oran.set_data(
            self.oran_hesaplayici.likidite_oranlari(),
            self.oran_hesaplayici.mali_oranlar(),
            self.oran_hesaplayici.devir_hizlari(),
            self.oran_hesaplayici.karlilik_oranlari(),
            self.oran_hesaplayici
        )

        self.page_aktarim.set_data(
            mizan=self._mizan,
            gelir=self._gelir,
            aktif=aktif,
            pasif=pasif,
            ozet_gelir=ozet_gelir,
            ozet_pasif=ozet_pasif,
            oran_hesaplayici=self.oran_hesaplayici,
            veriler=veriler
        )

        QMessageBox.information(self, "Başarılı", "Veriler başarıyla yüklendi ve hesaplandı.")
        self.pages.setCurrentWidget(self.page_mizan)
        self.sidebar.set_active("mizan")
