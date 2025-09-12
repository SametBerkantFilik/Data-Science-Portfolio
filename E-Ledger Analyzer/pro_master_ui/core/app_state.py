from core.models import DonemVerisi
from core.hesaplama import gelir_tablosu_hesapla, bilanco_hesapla, FinansalOranlar


class UygulamaDurumu:
    def __init__(self):
        self.donemler = {}  # {"2023": DonemVerisi, "2024": DonemVerisi}

    def donem_ekle(self, adi: str, mizan_listesi: list):
        """
        Yeni bir dönem verisi ekler veya mevcutsa günceller.
        """
        self.donemler[adi] = DonemVerisi(adi=adi, mizan=mizan_listesi)

    def analizleri_hesapla(self, adi: str):
        """
        Verilen döneme ait gelir tablosu, bilanço ve oranları hesaplar.
        """
        donem = self.donemler.get(adi)
        if not donem:
            return

        gelir, gelir_raw = gelir_tablosu_hesapla(donem.mizan)
        donem.gelir_tablosu = gelir
        donem.bilanco = {
            "aktif": [],
            "pasif": [],
        }
        aktif, pasif = bilanco_hesapla(donem.mizan)
        donem.bilanco["aktif"] = aktif
        donem.bilanco["pasif"] = pasif

        oranlar = FinansalOranlar(donem.mizan, gelir, gelir_raw)
        donem.oranlar = oranlar.likidite_oranlari()

    def get(self, adi: str) -> DonemVerisi:
        return self.donemler.get(adi)

    def tum_donemler(self):
        return list(self.donemler.keys())
