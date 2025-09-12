import os
import re

def geri_al_kod_satiri(dosya_yolu):
    with open(dosya_yolu, "r", encoding="utf-8") as f:
        kod_satirlari = f.readlines()

    kod = "".join(kod_satirlari)

    if "FmtItem(" not in kod:
        return

    yeni_satirlar = []
    fmtitem_import_var = False
    qitem_import_var = any("QTableWidgetItem" in s for s in kod_satirlari)

    for satir in kod_satirlari:
        if "from utils import FmtItem" in satir:
            fmtitem_import_var = True
            continue  # bu satırı komple sil
        satir = re.sub(r'FmtItem\((.*?)\)', r'QTableWidgetItem(\1)', satir)
        yeni_satirlar.append(satir)

    # Eğer QTableWidgetItem kullanılacak ama import edilmemişse ekleyelim
    if not qitem_import_var:
        for i, satir in enumerate(yeni_satirlar):
            if satir.startswith("import") or satir.startswith("from"):
                continue
            yeni_satirlar.insert(i, "from PySide6.QtWidgets import QTableWidgetItem\n")
            break

    with open(dosya_yolu, "w", encoding="utf-8") as f:
        f.writelines(yeni_satirlar)

    print(f"⤺ Geri alındı: {dosya_yolu}")

def tara_ve_geri_al(kok_klasor):
    for klasor_yolu, _, dosyalar in os.walk(kok_klasor):
        for dosya in dosyalar:
            if dosya.endswith(".py"):
                dosya_yolu = os.path.join(klasor_yolu, dosya)
                geri_al_kod_satiri(dosya_yolu)

if __name__ == "__main__":
    proje_yolu = "."  # Projenin kök dizini
    tara_ve_geri_al(proje_yolu)
