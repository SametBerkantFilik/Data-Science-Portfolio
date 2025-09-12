# ui/pages/bilanco_page.py
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtGui import QFont

class BilancoPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)

        title = QLabel("📘 Bilanço Tablosu")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #1f2937; padding: 10px;")
        layout.addWidget(title)

        self.aktif_table = QTableWidget()
        self.aktif_table.setColumnCount(2)
        self.aktif_table.setHorizontalHeaderLabels(["Aktif", "Tutar"])
        self.aktif_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(QLabel("🟢 Aktif"))
        layout.addWidget(self.aktif_table)

        self.pasif_table = QTableWidget()
        self.pasif_table.setColumnCount(2)
        self.pasif_table.setHorizontalHeaderLabels(["Pasif", "Tutar"])
        self.pasif_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(QLabel("🔴 Pasif"))
        layout.addWidget(self.pasif_table)

    def format_tl(self, tutar):
        s = f"{tutar:,.2f}"
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return s

    def set_data(self, aktif, pasif):
        self.aktif_table.setRowCount(len(aktif))
        for i, row in enumerate(aktif):
            self.aktif_table.setItem(i, 0, QTableWidgetItem(f"{row['kod']} - {row['ad']}"))
            self.aktif_table.setItem(i, 1, QTableWidgetItem(self.format_tl(row['tutar'])))

        self.pasif_table.setRowCount(len(pasif))
        for i, row in enumerate(pasif):
            self.pasif_table.setItem(i, 0, QTableWidgetItem(f"{row['kod']} - {row['ad']}"))
            self.pasif_table.setItem(i, 1, QTableWidgetItem(self.format_tl(row['tutar'])))
