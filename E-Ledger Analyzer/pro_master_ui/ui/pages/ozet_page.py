# ui/pages/ozet_page.py
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtGui import QFont

class OzetPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)

        title = QLabel("📌 Özet Veriler")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #1f2937; padding: 10px;")
        layout.addWidget(title)

        self.finans_table = QTableWidget()
        self.finans_table.setColumnCount(2)
        self.finans_table.setHorizontalHeaderLabels(["Finansal Kalem", "Tutar"])
        self.finans_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.finans_table)

        self.bilanco_table = QTableWidget()
        self.bilanco_table.setColumnCount(2)
        self.bilanco_table.setHorizontalHeaderLabels(["Bilanço Kalemi", "Tutar"])
        self.bilanco_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.bilanco_table)

    def set_data(self, finansal_ozet, bilanco_ozet):
        self.finans_table.setRowCount(3)
        self.finans_table.setItem(0, 0, QTableWidgetItem("Toplam Gelir"))
        self.finans_table.setItem(0, 1, QTableWidgetItem(f"{finansal_ozet['gelir']:,.2f}".replace(",", ".")))
        self.finans_table.setItem(1, 0, QTableWidgetItem("Toplam Gider"))
        self.finans_table.setItem(1, 1, QTableWidgetItem(f"{finansal_ozet['gider']:,.2f}".replace(",", ".")))
        self.finans_table.setItem(2, 0, QTableWidgetItem("Net Kar / Zarar"))
        self.finans_table.setItem(2, 1, QTableWidgetItem(f"{finansal_ozet['net_kar']:,.2f}".replace(",", ".")))

        self.bilanco_table.setRowCount(3)
        self.bilanco_table.setItem(0, 0, QTableWidgetItem("Toplam Aktif"))
        self.bilanco_table.setItem(0, 1, QTableWidgetItem(f"{bilanco_ozet['aktif']:,.2f}".replace(",", ".")))
        self.bilanco_table.setItem(1, 0, QTableWidgetItem("Toplam Pasif"))
        self.bilanco_table.setItem(1, 1, QTableWidgetItem(f"{bilanco_ozet['pasif']:,.2f}".replace(",", ".")))
        self.bilanco_table.setItem(2, 0, QTableWidgetItem("Bilanço Dengesi"))
        self.bilanco_table.setItem(2, 1, QTableWidgetItem(f"{bilanco_ozet['denge']:,.2f}".replace(",", ".")))
