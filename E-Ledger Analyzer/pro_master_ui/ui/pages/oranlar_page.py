from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QLineEdit, QGroupBox, QGridLayout, QPushButton, QMessageBox
)


from decimal import Decimal, InvalidOperation
from pro_master_ui.core.hesaplama import FinansalOranlar


class OranlarPage(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout(self)

        self.label = QLabel("\U0001F4BC Finansal Oranlar Analizi")
        self.label.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 20px;")
        main_layout.addWidget(self.label)

        # Önceki yıl değer giriş alanları
        input_group = QGroupBox("\U0001F4C4 Önceki Yıl Verileri")
        input_layout = QGridLayout()

        self.onceki_stok_entry = QLineEdit()
        self.onceki_alacak_entry = QLineEdit()
        self.onceki_borc_entry = QLineEdit()

        self.onceki_stok_entry.setPlaceholderText("Önceki Yıl Stok")
        self.onceki_alacak_entry.setPlaceholderText("Önceki Yıl Alacak")
        self.onceki_borc_entry.setPlaceholderText("Önceki Yıl Ticari Borç")

        input_layout.addWidget(QLabel("\U0001F4E6 Stok:"), 0, 0)
        input_layout.addWidget(self.onceki_stok_entry, 0, 1)
        input_layout.addWidget(QLabel("\U0001F4B3 Alacak:"), 1, 0)
        input_layout.addWidget(self.onceki_alacak_entry, 1, 1)
        input_layout.addWidget(QLabel("\U0001F4B0 Borç:"), 2, 0)
        input_layout.addWidget(self.onceki_borc_entry, 2, 1)

        input_group.setLayout(input_layout)
        main_layout.addWidget(input_group)

        # ⚠️ Bilgilendirme notu
        not_label = QLabel("⚠️ Lütfen önceki yıl verilerini doğru şekilde giriniz. Eğer bir alan boş bırakılırsa, ilgili hesaplama yalnızca cari yıl verileriyle yapılır.")
        not_label.setStyleSheet("""
            color: #856404;
            background-color: #fff3cd;
            border: 1px solid #ffeeba;
            border-radius: 5px;
            padding: 8px;
            font-size: 13px;
        """)
        main_layout.addWidget(not_label)

        # Grid yerleşimli oran tabloları
        grid_group = QGroupBox("\U0001F4CA Finansal Oranlar")
        grid_layout = QGridLayout()
        grid_group.setLayout(grid_layout)

        self.oran_gruplari = {
            "\U0001F4B8 Likidite Oranları": QTableWidget(),
            "\U0001F4C8 Mali Oranlar": QTableWidget(),
            "\U0001F4CA Devir Hızları": QTableWidget(),
            "\U0001F4C9 Karlılık Oranları": QTableWidget()
        }

        positions = [(0, 0), (0, 1), (1, 0), (1, 1)]
        for pos, (grup_adi, tablo) in zip(positions, self.oran_gruplari.items()):
            grup_kutu = QGroupBox(grup_adi)
            tablo.setColumnCount(2)
            tablo.setHorizontalHeaderLabels(["Oran Adı", "Değer"])
            tablo.verticalHeader().setVisible(False)
            tablo.setStyleSheet("font-size: 13px;")
            tablo.setMinimumHeight(150)
            tablo.setAlternatingRowColors(True)
            layout = QVBoxLayout()
            layout.addWidget(tablo)
            grup_kutu.setLayout(layout)
            grid_layout.addWidget(grup_kutu, *pos)

        main_layout.addWidget(grid_group)

        # ... diğer UI elemanlarının hemen altına veya hesapla butonunun üstüne
        self.cari_aciklama_label = QLabel("")
        self.cari_aciklama_label.setStyleSheet("font-size: 13px; color: #1f2937; margin-top: 8px;")
        main_layout.addWidget(self.cari_aciklama_label)

        self.asit_aciklama_label = QLabel("")
        self.asit_aciklama_label.setStyleSheet("font-size: 13px; color: #4b5563;")
        main_layout.addWidget(self.asit_aciklama_label)

        # Yeniden hesapla butonu
        self.hesapla_button = QPushButton("\U0001F504 Yeniden Hesapla")
        self.hesapla_button.setStyleSheet("padding: 10px; font-weight: bold;")
        main_layout.addWidget(self.hesapla_button)

    def set_data(self, likidite, mali, devir, karlilik, oran_hesaplayici=None):
        gruplar = {
            "\U0001F4B8 Likidite Oranları": likidite,
            "\U0001F4C8 Mali Oranlar": mali,
            "\U0001F4CA Devir Hızları": devir,
            "\U0001F4C9 Karlılık Oranları": karlilik
        }

        for grup_adi, oran_dict in gruplar.items():
            tablo = self.oran_gruplari[grup_adi]
            tablo.setRowCount(len(oran_dict))
            for i, (adi, deger) in enumerate(oran_dict.items()):
                tablo.setItem(i, 0, QTableWidgetItem(adi))
                tablo.setItem(i, 1, QTableWidgetItem(f"{deger:.2f}"))

        self.oran_hesaplayici = oran_hesaplayici

    def get_onceki_yil_degerleri(self):
        def to_decimal(val):
            try:
                return Decimal(val.replace(",", "."))
            except (InvalidOperation, AttributeError):
                return Decimal("0.00")

        return (
            to_decimal(self.onceki_stok_entry.text()),
            to_decimal(self.onceki_alacak_entry.text()),
            to_decimal(self.onceki_borc_entry.text())
        )

    def bagimsiz_oranlari_hesapla(self, mizan):
        print(">>> Bagimsiz Hesaplama tetiklendi, mizan uzunluğu:", len(mizan))
        try:
            from decimal import Decimal, InvalidOperation

            onceki_stok = Decimal(self.onceki_stok_entry.text().replace(",", "."))
            onceki_alacak = Decimal(self.onceki_alacak_entry.text().replace(",", "."))
            onceki_borc = Decimal(self.onceki_borc_entry.text().replace(",", "."))

        except InvalidOperation:
            QMessageBox.critical(self, "Hata", "Lütfen geçerli sayılar girin.")
            return
        
        print(f">>> Önceki yıl girdileri: stok={onceki_stok}, alacak={onceki_alacak}, borc={onceki_borc}")

        hesaplayici = FinansalOranlar(mizan)
        hesaplayici.set_onceki_yil_degerleri(onceki_stok, onceki_alacak, onceki_borc)

        self.set_data(
            hesaplayici.likidite_oranlari(),
            hesaplayici.mali_oranlar(),
            hesaplayici.devir_hizlari(),
            hesaplayici.karlilik_oranlari(),
            hesaplayici
        )
