# dosya_adı: fmtitem_import_ekle.py

import os

def ekle_import_satiri(dosya_yolu):
    with open(dosya_yolu, "r", encoding="utf-8") as f:
        kod_satirlari = f.readlines()

    if any("QTableWidgetItem(" in satir for satir in kod_satirlari):
        if any("from utils import FmtItem" in satir for satir in kod_satirlari):
            return  # zaten eklenmiş

        # İlk "import" satırından sonra ekleyelim
        for i, satir in enumerate(kod_satirlari):
            if satir.startswith("import") or satir.startswith("from"):
                continue
            kod_satirlari.insert(i, "from utils import FmtItem\n")
            break

        with open(dosya_yolu, "w", encoding="utf-8") as f:
            f.writelines(kod_satirlari)
        print(f"✔ Eklendi: {dosya_yolu}")

def tara_ve_ekle(kok_klasor):
    for klasor_yolu, _, dosyalar in os.walk(kok_klasor):
        for dosya in dosyalar:
            if dosya.endswith(".py"):
                dosya_yolu = os.path.join(klasor_yolu, dosya)
                ekle_import_satiri(dosya_yolu)

if __name__ == "__main__":
    proje_yolu = "."
    tara_ve_ekle(proje_yolu)
