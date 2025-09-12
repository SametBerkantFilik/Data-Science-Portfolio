from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QGroupBox, QGridLayout, QPushButton
from PySide6.QtGui import QFont
from decimal import Decimal, InvalidOperation


class NakitAkimPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        title = QLabel("💵 Nakit Akım Tablosu")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #1f2937; padding: 10px;")
        layout.addWidget(title)

        input_group = QGroupBox("\U0001F4C4 Önceki Yıl Verileri")
        input_layout = QGridLayout()

        self.diger_cari = QLineEdit()
        self.diger_onceki = QLineEdit()

        self.diger_cari.setPlaceholderText("Cari Yıl Amortisman")
        self.diger_onceki.setPlaceholderText("Önceki Yıl Amortisman")

        input_layout.addWidget(QLabel("\U0001F4B3 Cari Yıl Amortisman:"), 0, 0)
        input_layout.addWidget(self.diger_cari, 0, 1)
        input_layout.addWidget(QLabel("\U0001F4E6 Önceki Yıl Amortisman:"), 1, 0)
        input_layout.addWidget(self.diger_onceki, 1, 1)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Açıklama", "Tutar"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        layout.addWidget(self.table)

        # Yeniden hesapla butonu
        self.hesapla_button = QPushButton("\U0001F504 Yeniden Hesapla")
        self.hesapla_button.setStyleSheet("padding: 10px; font-weight: bold;")
        layout.addWidget(self.hesapla_button)

    def get_onceki_yil_degerleri_nakit_akim(self):
        def to_decimal(val):
            try:
                return Decimal(val.replace(",", "."))
            except (InvalidOperation, AttributeError):
                return Decimal("0.00")

        return (
            to_decimal(self.diger_cari.text()),
            to_decimal(self.diger_onceki.text()),
        )

    def set_data(self, cari, onceki):
        from core.nakit_akim import nakit_akim_tablosu_hesapla
        tablo = nakit_akim_tablosu_hesapla(cari, onceki)

        self.table.setRowCount(0)
        for i, (anahtar, deger) in enumerate(tablo.items()):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(anahtar)))
            self.table.setItem(i, 1, QTableWidgetItem(str(deger)))
