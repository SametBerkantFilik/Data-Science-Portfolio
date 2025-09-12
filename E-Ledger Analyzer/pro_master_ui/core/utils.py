from decimal import Decimal, InvalidOperation
from PySide6.QtWidgets import QTableWidgetItem


def fmt(val):
    try:
        val = Decimal(val)
        return f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (InvalidOperation, ValueError, TypeError):
        return "0,00"

class QTableWidgetItem(QTableWidgetItem):
    def __init__(self, val):
        super().__init__(fmt(val))

def tablo_satiri_ekle(table, row_index, veri_listesi):
    for col_index, veri in enumerate(veri_listesi):
        yazilacak = fmt(veri) if isinstance(veri, (int, float, Decimal, str)) else str(veri)
        item = QTableWidgetItem(yazilacak)
        table.setItem(row_index, col_index, item)
def fmt_decimal(tutar):
    try:
        tutar = Decimal(str(tutar))
        return f"{tutar:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (InvalidOperation, ValueError):
        return "0,00"