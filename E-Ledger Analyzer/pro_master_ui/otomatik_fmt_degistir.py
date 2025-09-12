
from core.utils import FmtItem
# dosya_adı: otomatik_fmt_degistir.py

import os
import re

def degistir_kod_satiri(dosya_yolu):
    with open(dosya_yolu, "r", encoding="utf-8") as f:
        kod = f.read()

    yeni_kod = re.sub(
        r'QTableWidgetItem\((.*?)\)', 
        r'QTableWidgetItem(\1)', 
        kod
    )

    if kod != yeni_kod:
        print(f"Değiştirildi: {dosya_yolu}")
        with open(dosya_yolu, "w", encoding="utf-8") as f:
            f.write(yeni_kod)

def tara_ve_degistir(kok_klasor):
    for klasor_yolu, _, dosyalar in os.walk(kok_klasor):
        for dosya in dosyalar:
            if dosya.endswith(".py"):
                dosya_yolu = os.path.join(klasor_yolu, dosya)
                degistir_kod_satiri(dosya_yolu)

if __name__ == "__main__":
    proje_yolu = "."  # Proje dizini veya tam path
    tara_ve_degistir(proje_yolu)
