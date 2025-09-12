from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem
from PySide6.QtCore import Qt

from core.utils import FmtItem

class SampleMizanPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📊 Sample Mizan Sayfası")

        # Ana layout
        self.layout = QVBoxLayout(self)

        self.label = QLabel("📁 Henüz bir mizan dosyası yüklenmedi.")
        self.label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.label)

        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(7)  # sadece bu yeter
        self.table.setHorizontalHeaderLabels([
            "Hesap Kodu", "Hesap Adı", "Borç", "Alacak", 
            "Borç Bakiyesi", "Alacak Bakiyesi", "Net Bakiye"
        ])
        self.layout.addWidget(self.table)

        # Tüm liste
        self.mizan_listesi = []

    def set_data(self, mizan_listesi):
        self.mizan_listesi = mizan_listesi
        self.label.setText(f"✅ {len(mizan_listesi)} satır mizan yüklendi.")
        self.tabloya_mizan_yazdir()

    def set_ust_bilgiler(self, bilgiler):
        for label, value in bilgiler:
            info = QLabel(f"<b>{label}</b> {value}")
            info.setStyleSheet("padding: 6px; font-size: 13px; color: #374151;")
            self.layout.insertWidget(1, info)  # tabloyu etkilemeden yukarıya ekle

    def tabloya_mizan_yazdir(self):
        temiz_liste = [
            row for row in self.mizan_listesi
            if "." not in str(row["hesap_kodu"])
        ]

        self.table.setRowCount(len(temiz_liste))
        for i, row in enumerate(temiz_liste):
            self.table.setItem(i, 0, QTableWidgetItem(row["hesap_kodu"]))
            self.table.setItem(i, 1, QTableWidgetItem(row["hesap_adi"]))
            self.table.setItem(i, 2, QTableWidgetItem(f"{row['borc']:.2f}"))
            self.table.setItem(i, 3, QTableWidgetItem(f"{row['alacak']:.2f}"))
            self.table.setItem(i, 4, QTableWidgetItem(f"{row['borc_bakiyesi']:.2f}"))
            self.table.setItem(i, 5, QTableWidgetItem(f"{row['alacak_bakiyesi']:.2f}"))
            self.table.setItem(i, 6, QTableWidgetItem(f"{row['net_bakiye']:.2f}"))
