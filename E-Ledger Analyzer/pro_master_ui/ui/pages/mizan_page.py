# ui/pages/mizan_page.py
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt

class MizanPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        
        title = QLabel("📊 Mizan")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #1f2937; padding: 10px;")
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Hesap Kodu", "Hesap Adı", "Borç", "Alacak", 
            "Borç Bakiyesi", "Alacak Bakiyesi", "Net Bakiye"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        layout.addWidget(self.table)

    def format_tl(self, tutar):
        try:
            s = f"{tutar:,.2f}"
            s = s.replace(",", "X").replace(".", ",").replace("X", ".")
            return s
        except Exception:
            return str(tutar)  # Hata durumunda olduğu gibi göster

    def set_data(self, mizan_listesi):
        self.table.setRowCount(0)
        current_row = 0

        for row in mizan_listesi:
            if "grup_adi" in row:
                self.table.insertRow(current_row)
                group_item = QTableWidgetItem(row["grup_adi"])
                group_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                group_item.setTextAlignment(Qt.AlignLeft)
                group_item.setBackground(Qt.lightGray)
                self.table.setItem(current_row, 0, group_item)
                self.table.setSpan(current_row, 0, 1, self.table.columnCount())
                current_row += 1
            else:
                self.table.insertRow(current_row)
                self.table.setItem(current_row, 0, QTableWidgetItem(str(row["hesap_kodu"])))
                self.table.setItem(current_row, 1, QTableWidgetItem(str(row["hesap_adi"])))
                self.table.setItem(current_row, 2, QTableWidgetItem(self.format_tl(row["borc"])))
                self.table.setItem(current_row, 3, QTableWidgetItem(self.format_tl(row["alacak"])))
                self.table.setItem(current_row, 4, QTableWidgetItem(self.format_tl(row["borc_bakiyesi"])))
                self.table.setItem(current_row, 5, QTableWidgetItem(self.format_tl(row["alacak_bakiyesi"])))
                self.table.setItem(current_row, 6, QTableWidgetItem(self.format_tl(row["net_bakiye"])))
                current_row += 1
