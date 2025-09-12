from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QCheckBox, QComboBox, QPushButton,
    QMessageBox, QFileDialog, QGroupBox, QGridLayout, QHBoxLayout
)
from PySide6.QtGui import QFont
from core.export_excel import export_to_excel
from core.exporter import export_ve_aktar
from core.hesaplama import ozet_verileri_hazirla
from core.nakit_akim import nakit_akim_tablosu_hesapla


class AktarimPage(QWidget):
    def __init__(self):
        super().__init__()
        self.oran_hesaplayici = None
        self._veriler = None
        self._mizan = None
        self._gelir = None
        self._aktif = None
        self._pasif = None
        self._ozet_gelir = None
        self._ozet_pasif = None
        self._nakit = None

        layout = QVBoxLayout(self)

        title = QLabel("📤 Verileri Aktar")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        layout.addWidget(title)

        note = QLabel("🔔 Not: Değer girilmezse cari yıl verileriyle hesaplama yapılır.")
        note.setStyleSheet("color: #cc0000; font-size: 12px; margin-bottom: 10px;")
        layout.addWidget(note)

        # Oranlar seçimi
        self.oran_group = QGroupBox("📊 Aktarılacak Oranlar")
        oran_layout = QGridLayout()
        self.cb_likidite = QCheckBox("Likidite Oranları")
        self.cb_mali = QCheckBox("Mali Oranlar")
        self.cb_devir = QCheckBox("Devir Hızları")
        self.cb_karlilik = QCheckBox("Karlılık Oranları")
        oran_layout.addWidget(self.cb_likidite, 0, 0)
        oran_layout.addWidget(self.cb_mali, 0, 1)
        oran_layout.addWidget(self.cb_devir, 1, 0)
        oran_layout.addWidget(self.cb_karlilik, 1, 1)
        self.oran_group.setLayout(oran_layout)
        layout.addWidget(self.oran_group)

        # Diğer veriler seçimi
        self.veri_group = QGroupBox("📂 Diğer Veriler")
        veri_layout = QGridLayout()
        self.cb_mizan = QCheckBox("Mizan")
        self.cb_gelir = QCheckBox("Gelir Tablosu")
        self.cb_bilanco = QCheckBox("Bilanço")
        self.cb_ozet = QCheckBox("Özet Veriler")
        self.cb_kayitlar = QCheckBox("Kayıtlar")
        veri_layout.addWidget(self.cb_mizan, 0, 0)
        veri_layout.addWidget(self.cb_gelir, 0, 1)
        veri_layout.addWidget(self.cb_bilanco, 1, 0)
        veri_layout.addWidget(self.cb_ozet, 1, 1)
        veri_layout.addWidget(self.cb_kayitlar, 2, 0)
        self.veri_group.setLayout(veri_layout)
        layout.addWidget(self.veri_group)

        # Tümünü seç / temizle
        btn_layout = QHBoxLayout()
        self.select_all_btn = QPushButton("Tümünü Seç")
        self.clear_all_btn = QPushButton("Temizle")
        self.select_all_btn.clicked.connect(self.select_all)
        self.clear_all_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(self.select_all_btn)
        btn_layout.addWidget(self.clear_all_btn)
        layout.addLayout(btn_layout)

        # Dosya formatı seçimi
        self.format_group = QGroupBox("📁 Aktarım Formatı")
        format_layout = QHBoxLayout()
        self.format_combo = QComboBox()
        self.format_combo.addItems(["Excel", "CSV"])
        format_layout.addWidget(self.format_combo)
        self.format_group.setLayout(format_layout)
        layout.addWidget(self.format_group)

        # Butonlar
        self.export_file_btn = QPushButton("📥 Seçilen Verileri Dosyaya Aktar")
        self.export_file_btn.clicked.connect(self.export_selected_to_file)
        self.export_idea_btn = QPushButton("🧠 Seçilen Verileri IDEA'ya Aktar")
        self.export_idea_btn.clicked.connect(self.export_selected_to_idea)
        layout.addWidget(self.export_file_btn)
        layout.addWidget(self.export_idea_btn)

        layout.addStretch()

    def select_all(self):
        for cb in [self.cb_likidite, self.cb_mali, self.cb_devir, self.cb_karlilik,
                   self.cb_mizan, self.cb_gelir, self.cb_bilanco, self.cb_ozet, self.cb_kayitlar]:
            cb.setChecked(True)

    def clear_all(self):
        for cb in [self.cb_likidite, self.cb_mali, self.cb_devir, self.cb_karlilik,
                   self.cb_mizan, self.cb_gelir, self.cb_bilanco, self.cb_ozet, self.cb_kayitlar]:
            cb.setChecked(False)

    def set_data(self, mizan, gelir, aktif, pasif, ozet_gelir, ozet_pasif, oran_hesaplayici, veriler=None):
        self._mizan = mizan
        self._gelir = gelir
        self._aktif = aktif
        self._pasif = pasif
        self._ozet_gelir = ozet_gelir
        self._ozet_pasif = ozet_pasif
        self.oran_hesaplayici = oran_hesaplayici
        self._veriler = veriler

    def ensure_list(self, data):
        return data if isinstance(data, list) else [data]

    def gather_selected_data(self):
        if self.oran_hesaplayici is None:
            return None, "Oran verileri bulunamadı."

        selected = []

        # Oranlar
        if self.cb_likidite.isChecked():
            selected.append(("Likidite Oranları", self.ensure_list(self.oran_hesaplayici.likidite_oranlari())))
        if self.cb_mali.isChecked():
            selected.append(("Mali Oranlar", self.ensure_list(self.oran_hesaplayici.mali_oranlar())))
        if self.cb_devir.isChecked():
            selected.append(("Devir Hızları", self.ensure_list(self.oran_hesaplayici.devir_hizlari())))
        if self.cb_karlilik.isChecked():
            selected.append(("Karlılık Oranları", self.ensure_list(self.oran_hesaplayici.karlilik_oranlari())))

        # Diğer veriler
        if self.cb_mizan.isChecked():
            selected.append(("Mizan", self.ensure_list(self._mizan)))
        if self.cb_gelir.isChecked():
            selected.append(("Gelir Tablosu", self.ensure_list(self._gelir)))
        if self.cb_bilanco.isChecked():
            aktif_list = [{"Taraf": "Aktif", **a} for a in self.ensure_list(self._aktif)]
            pasif_list = [{"Taraf": "Pasif", **p} for p in self.ensure_list(self._pasif)]
            selected.append(("Bilanço", aktif_list + pasif_list))
        if self.cb_ozet.isChecked():
            gelir_ozet, bil_ozet = ozet_verileri_hazirla(self._mizan)
            selected.append(("Özet Veriler", [{
                "toplamgelir": gelir_ozet["gelir"],
                "toplamgider": gelir_ozet["gider"],
                "netkarzarar": gelir_ozet["net_kar"],
                "aktiftoplam": bil_ozet["aktif"],
                "pasiftoplam": bil_ozet["pasif"],
                "denge": bil_ozet["denge"]
            }]))
        if self.cb_kayitlar.isChecked() and self._veriler:
            selected.append(("Kayıtlar", self.ensure_list(self._veriler)))

        if not selected:
            return None, "Lütfen en az bir veri seçiniz."

        return selected, None

    def export_selected_to_file(self):
        data, err = self.gather_selected_data()
        if err:
            QMessageBox.warning(self, "Uyarı", err)
            return

        klasor = QFileDialog.getExistingDirectory(self, "Klasör Seç")
        if not klasor:
            return

        veri_dict = {ad: veri for ad, veri in data}

        try:
            export_to_excel(veri_dict, klasor)
            QMessageBox.information(self, "Başarılı", "Seçilen veriler başarıyla dışa aktarıldı.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Dışa aktarım sırasında hata oluştu:\n{e}")

    def export_selected_to_idea(self):
        data, err = self.gather_selected_data()
        if err:
            QMessageBox.warning(self, "Uyarı", err)
            return

        try:
            export_ve_aktar(
                self._mizan,
                self._gelir,
                self._aktif,
                self._pasif,
                {**self._ozet_gelir, **self._ozet_pasif},
                oranlar=self.oran_hesaplayici,
                kayitlar=self._veriler
            )
            QMessageBox.information(self, "Başarılı",
                "Seçilen veriler, oranlar ve e-Defter kayıtları IDEA’ya başarıyla aktarıldı.")
        except Exception as e:
            QMessageBox.critical(self, "Hata",
                f"IDEA aktarımı sırasında hata oluştu:\n{e}")
