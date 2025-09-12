from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from core.hesaplama import gelir_tablosu_hesapla
class GelirTablosuPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)

        self.title = QLabel("Gelir Tablosu")
        self.layout.addWidget(self.title)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Hesap Kodu", "Hesap Adı", "Tutar"])
        self.layout.addWidget(self.table)

    def set_data(self, gelir_listesi):
        self.table.setRowCount(len(gelir_listesi))
        self.table.clearContents()
        for row_index, row_data in enumerate(gelir_listesi):
            self.table.setItem(row_index, 0, QTableWidgetItem(row_data["kod"]))
            self.table.setItem(row_index, 1, QTableWidgetItem(row_data["ad"]))
            self.table.setItem(row_index, 2, QTableWidgetItem(row_data["tutar"]))
