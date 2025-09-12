from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem

class KayitlarPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.layout.addWidget(self.table)

    def set_data(self, kayitlar):
        self.table.clear()
        if not kayitlar:
            self.table.setRowCount(0)
            self.table.setColumnCount(0)
            return

        # Başlıkları al
        keys = list(kayitlar[0].keys())
        self.table.setColumnCount(len(keys))
        self.table.setHorizontalHeaderLabels(keys)
        self.table.setRowCount(len(kayitlar))

        for i, row in enumerate(kayitlar):
            for j, key in enumerate(keys):
                item = QTableWidgetItem(str(row[key]))
                self.table.setItem(i, j, item)
