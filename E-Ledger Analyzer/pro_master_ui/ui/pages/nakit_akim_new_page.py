from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog, QTableWidget, QTableWidgetItem, QMessageBox
from PySide6.QtGui import QFont
from core.nakit_akim import nakit_akim_tablosu_hesapla
import pandas as pd
from core.exporter import import_xml_to_idea  # Bunu zaten yazdığın fonksiyon olarak çağırıyoruz

class NakitAkimNewPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        title = QLabel("💵 Nakit Akım Tablosu (Bağımsız Sekme)")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        layout.addWidget(title)

        self._nakit = None

        self.load_cari_btn = QPushButton("📂 Cari Dönem Dosyasını Yükle")
        self.load_onceki_btn = QPushButton("📂 Önceki Dönem Dosyasını Yükle")
        self.hesapla_btn = QPushButton("⚡ Nakit Akım Hesapla")
        self.export_excel_btn = QPushButton("💾 Excel'e Aktar")
        self.export_idea_btn = QPushButton("🧠 IDEA'ya Aktar")

        layout.addWidget(self.load_cari_btn)
        layout.addWidget(self.load_onceki_btn)
        layout.addWidget(self.hesapla_btn)
        layout.addWidget(self.export_excel_btn)
        layout.addWidget(self.export_idea_btn)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Açıklama", "Tutar"])
        layout.addWidget(self.table)

        self.load_cari_btn.clicked.connect(self.load_cari)
        self.load_onceki_btn.clicked.connect(self.load_onceki)
        self.hesapla_btn.clicked.connect(self.hesapla)
        self.export_excel_btn.clicked.connect(self.export_excel)
        self.export_idea_btn.clicked.connect(self.export_idea)

        self._cari = []
        self._onceki = []
        self._tablo_data = None

    def load_cari(self):
        path, _ = QFileDialog.getOpenFileName(self, "Cari Dönem Mizan", "", "XML Files (*.xml);;Excel Files (*.xlsx *.xls)")
        if not path:
            return
        from core.parser import parse_e_defter
        from core.hesaplama import mizan_uret, mizan_uret_excel
        if path.endswith(".xml"):
            data = parse_e_defter(path)
            self._cari = mizan_uret(data, gruplu=True)
        else:
            df = pd.read_excel(path)
            self._cari = mizan_uret_excel(df)

    def load_onceki(self):
        path, _ = QFileDialog.getOpenFileName(self, "Önceki Dönem Mizan", "", "XML Files (*.xml);;Excel Files (*.xlsx *.xls)")
        if not path:
            return
        from core.parser import parse_e_defter
        from core.hesaplama import mizan_uret, mizan_uret_excel
        if path.endswith(".xml"):
            data = parse_e_defter(path)
            self._onceki = mizan_uret(data, gruplu=True)
        else:
            df = pd.read_excel(path)
            self._onceki = mizan_uret_excel(df)

    def hesapla(self):
        if not self._cari or not self._onceki:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce cari ve önceki dönem dosyalarını yükleyin.")
            return

        tablo = nakit_akim_tablosu_hesapla(self._cari, self._onceki)
        self._tablo_data = [{"Açıklama": k, "Tutar": float(v)} for k, v in tablo.items()]

        self.table.setRowCount(0)
        for i, (k, v) in enumerate(tablo.items()):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(k))
            self.table.setItem(i, 1, QTableWidgetItem("{:,.2f}".format(v)))

    def export_excel(self):
        if not self._tablo_data:
            QMessageBox.warning(self, "Uyarı", "Önce hesaplama yapın.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Excel Dosyası Kaydet", "", "Excel Files (*.xlsx)")
        if not path:
            return
        try:
            df = pd.DataFrame(self._tablo_data)
            df.to_excel(path, index=False)
            QMessageBox.information(self, "Başarılı", f"Excel dosyası başarıyla oluşturuldu:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Excel aktarım hatası:\n{e}")

    def export_idea(self):
        if not self._tablo_data:
            QMessageBox.warning(self, "Uyarı", "Önce hesaplama yapın.")
            return
        # Geçici XML dosyası oluştur
        import tempfile
        tmp_xml = tempfile.NamedTemporaryFile(delete=False, suffix=".xml")
        tmp_xml.close()
        try:
            df = pd.DataFrame(self._tablo_data)
            df.to_xml(tmp_xml.name, index=False, encoding="utf-8")
            # IDEA'ya gönder
            import_xml_to_idea(tmp_xml.name, "NakitAkimTablosu")
            QMessageBox.information(self, "Başarılı", "Nakit Akım Tablosu IDEA'ya başarıyla aktarıldı.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"IDEA aktarımı hatası:\n{e}")
