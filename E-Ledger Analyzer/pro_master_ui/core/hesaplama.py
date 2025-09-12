from collections import defaultdict
from decimal import Decimal, getcontext, ROUND_HALF_UP
from utils.gruplar import hesap_adi_getir, hesap_grubu_getir, gruplu_mizan_olustur
import re
getcontext().prec = 28



def hesap_negatif_mi(kod):
    hesap_adi = hesap_adi_getir(kod)
    return hesap_adi and "(-" in hesap_adi

def mizan_uret(veriler, gruplu=False):
    hesaplar = defaultdict(lambda: {"borc": Decimal("0.00"), "alacak": Decimal("0.00")})

    for v in veriler:
        kod = v.get("hesap_kodu", "")
        yön = v.get("yön", "")
        tutar = Decimal(str(v.get("tutar", 0)))
        if yön == "B":
            hesaplar[kod]["borc"] += tutar
        else:
            hesaplar[kod]["alacak"] += tutar

    mizan_listesi = []
    for kod, hareket in sorted(hesaplar.items()):
        borc = hareket["borc"]
        alacak = hareket["alacak"]
        borc_bakiyesi = max(borc - alacak, Decimal("0.00"))
        alacak_bakiyesi = max(alacak - borc, Decimal("0.00"))
        net_bakiye = (
            borc_bakiyesi - alacak_bakiyesi if kod.startswith(("1", "2")) 
            else alacak_bakiyesi - borc_bakiyesi
        )

        mizan_listesi.append({
            "hesap_kodu": kod,
            "hesap_adi": hesap_adi_getir(kod),
            "borc": borc.quantize(Decimal("0.01")),
            "alacak": alacak.quantize(Decimal("0.01")),
            "borc_bakiyesi": borc_bakiyesi.quantize(Decimal("0.01")),
            "alacak_bakiyesi": alacak_bakiyesi.quantize(Decimal("0.01")),
            "net_bakiye": net_bakiye.quantize(Decimal("0.01")),
        })

    if gruplu:
        return gruplu_mizan_olustur(mizan_listesi, hesap_grubu_getir)

    return mizan_listesi


from decimal import Decimal, InvalidOperation

def safe_decimal(val):
    try:
        val = str(val).strip()
        
        if val.lower() in ["nan", "none", "", "-", "null"]:
            return Decimal("0.00")

        # Parantezli eksi: (1.234,56) -> -1.234,56
        if val.startswith("(") and val.endswith(")"):
            val = "-" + val[1:-1].strip()

        # Türkçe format: 1.234,56 → 1234.56
        if "," in val and "." in val:
            val = val.replace(".", "").replace(",", ".")
        # İngilizce format: 1,234.56 → 1234.56
        elif "," in val and "." not in val:
            val = val.replace(",", "")
        # Normal sayı: bırak olduğu gibi

        return Decimal(val)
    except (InvalidOperation, ValueError):
        return Decimal("0.00")


def mizan_uret_excel(df):
    seen = set()
    sonuc = []

    def is_ana_hesap(kod):
        kod_sade = re.sub(r"[^\d]", "", kod)  # Sadece rakamları al
        return kod_sade.isdigit() and 1 <= len(kod_sade) <= 3

    for _, row in df.iterrows():
        kod = str(row.iloc[0]).strip()
        if not is_ana_hesap(kod):
            continue
        if kod in seen:
            continue
        seen.add(kod)

        adi = str(row.iloc[1]).strip()
        borc = safe_decimal(row.iloc[2])
        alacak = safe_decimal(row.iloc[3])
        borc_bakiyesi = safe_decimal(row.iloc[4]) if len(row) > 4 else Decimal("0.00")
        alacak_bakiyesi = safe_decimal(row.iloc[5]) if len(row) > 5 else Decimal("0.00")
        

        if borc_bakiyesi == Decimal("0.00"):
            borc_bakiyesi = max(borc - alacak, Decimal("0.00"))
        if alacak_bakiyesi == Decimal("0.00"):
            alacak_bakiyesi = max(alacak - borc, Decimal("0.00"))

        if kod.startswith(("1", "2")):
            net_bakiye = borc_bakiyesi - alacak_bakiyesi
        else:
            net_bakiye = alacak_bakiyesi - borc_bakiyesi

        sonuc.append({
            "hesap_kodu": kod,
            "hesap_adi": adi if adi else hesap_adi_getir(kod),
            "borc": borc.quantize(Decimal("0.01")),
            "alacak": alacak.quantize(Decimal("0.01")),
            "borc_bakiyesi": borc_bakiyesi.quantize(Decimal("0.01")),
            "alacak_bakiyesi": alacak_bakiyesi.quantize(Decimal("0.01")),
            "net_bakiye": net_bakiye.quantize(Decimal("0.01")),
        })

    return sonuc  # ❗ Gruplama falan yapmıyoruz, birebir mizan geliyor



def gelir_tablosu_hesapla(mizan_listesi):
    def get(kodlar, alacak_karakterli=True):
        toplam = Decimal("0.00")
        for row in mizan_listesi:
            kod = row["hesap_kodu"]
            if any(kod.startswith(k) for k in kodlar):
                borc = Decimal(str(row["borc_bakiyesi"]))
                alacak = Decimal(str(row["alacak_bakiyesi"]))
                if alacak_karakterli:
                    toplam += alacak - borc
                else:
                    toplam += borc - alacak
        return toplam

    def fmt(tutar):
        try:
            tutar = Decimal(str(tutar))
            return f"{tutar:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except:
            return "0,00"


    tablo = []

    # GELİR TABLOSU HESAPLARI BAŞLIĞI
    tablo.append({"kod": "6", "ad": "Gelir Tablosu Hesapları", "tutar": ""})

    # BRÜT SATIŞLAR
    brut_satis = get(["600", "601", "602"])
    tablo += [
        {"kod": "60", "ad": "Brüt Satışlar", "tutar": ""},
        {"kod": "600", "ad": "Yurtiçi Satışlar", "tutar": fmt(get(["600"]))},
        {"kod": "601", "ad": "Yurtdışı Satışlar", "tutar": fmt(get(["601"]))},
        {"kod": "602", "ad": "Diğer Satışlar", "tutar": fmt(get(["602"]))},
        {"kod": "", "ad": "Toplam Brüt Satışlar", "tutar": fmt(brut_satis)},
    ]

    # SATIŞ İNDİRİMLERİ
    indirimler = get(["610", "611", "612"], alacak_karakterli=False)
    tablo += [
        {"kod": "61", "ad": "Satış İndirimleri (-)", "tutar": ""},
        {"kod": "610", "ad": "Satıştan İadeler (-)", "tutar": fmt(get(["610"], False))},
        {"kod": "611", "ad": "Satış İskontoları (-)", "tutar": fmt(get(["611"], False))},
        {"kod": "612", "ad": "Diğer Satış İndirimleri (-)", "tutar": fmt(get(["612"], False))},
        {"kod": "", "ad": "Toplam Satış İndirimleri (-)", "tutar": fmt(indirimler)},
    ]

    # NET SATIŞLAR
    net_satis = brut_satis - indirimler
    tablo.append({"kod": "", "ad": "Net Satışlar", "tutar": fmt(net_satis)})

    # SATIŞLARIN MALİYETİ
    maliyet = get(["620", "621", "622", "623"], alacak_karakterli=False)
    tablo += [
        {"kod": "62", "ad": "Satışların Maliyeti (-)", "tutar": ""},
        {"kod": "620", "ad": "Satılan Mamuller Maliyeti (-)", "tutar": fmt(get(["620"], False))},
        {"kod": "621", "ad": "Satılan Ticari Mallar Maliyeti (-)", "tutar": fmt(get(["621"], False))},
        {"kod": "622", "ad": "Satılan Hizmet Maliyeti (-)", "tutar": fmt(get(["622"], False))},
        {"kod": "623", "ad": "Diğer Satışların Maliyeti (-)", "tutar": fmt(get(["623"], False))},
        {"kod": "", "ad": "Toplam Satışların Maliyeti (-)", "tutar": fmt(maliyet)},
    ]

    # BRÜT KAR/ZARAR
    brut_kar = net_satis - maliyet
    tablo.append({"kod": "", "ad": "Brüt Satış Karı / Zararı", "tutar": fmt(brut_kar)})

    # FAALİYET GİDERLERİ
    faaliyet_giderleri = get(["630", "631", "632"], alacak_karakterli=False)
    tablo += [
        {"kod": "63", "ad": "Faaliyet Giderleri (-)", "tutar": ""},
        {"kod": "630", "ad": "Araştırma ve Geliştirme Giderleri (-)", "tutar": fmt(get(["630"], False))},
        {"kod": "631", "ad": "Pazarlama, Satış ve Dağıtım Giderleri (-)", "tutar": fmt(get(["631"], False))},
        {"kod": "632", "ad": "Genel Yönetim Giderleri (-)", "tutar": fmt(get(["632"], False))},
        {"kod": "", "ad": "Toplam Faaliyet Giderleri (-)", "tutar": fmt(faaliyet_giderleri)},
    ]

    faaliyet_kari = brut_kar - faaliyet_giderleri
    tablo.append({"kod": "", "ad": "Faaliyet Karı / Zararı", "tutar": fmt(faaliyet_kari)})

    # DİĞER FAALİYETLERDEN GELİR VE KARLAR
    diger_olagan_gelir = get([str(i) for i in range(640, 650)], alacak_karakterli=True)
    tablo.append({"kod": "64", "ad": "Diğer Faaliyetlerden Olağan Gelir ve Karlar", "tutar": fmt(diger_olagan_gelir)})

    # DİĞER FAALİYETLERDEN GİDER VE ZARARLAR
    diger_olagan_gider = get([str(i) for i in range(653, 660)], alacak_karakterli=False)
    tablo.append({"kod": "65", "ad": "Diğer Faaliyetlerden Olağan Gider ve Zararlar (-)", "tutar": fmt(diger_olagan_gider)})

    # FİNANSMAN GİDERLERİ
    finansman_giderleri = get(["660", "661"], alacak_karakterli=False)
    tablo.append({"kod": "66", "ad": "Finansman Giderleri (-)", "tutar": fmt(finansman_giderleri)})

    olagan_kari = faaliyet_kari + diger_olagan_gelir - diger_olagan_gider - finansman_giderleri
    tablo.append({"kod": "", "ad": "Olağan Kar / Zarar", "tutar": fmt(olagan_kari)})

    # OLAĞANDIŞI GELİR ve GİDER
    olagandisi_gelir = get(["671", "679"], alacak_karakterli=True)
    tablo.append({"kod": "67", "ad": "Olağandışı Gelir ve Karlar", "tutar": fmt(olagandisi_gelir)})

    olagandisi_gider = get(["680", "681", "689"], alacak_karakterli=False)
    tablo.append({"kod": "68", "ad": "Olağandışı Gider ve Zararlar (-)", "tutar": fmt(olagandisi_gider)})

    # DÖNEM KARI
    donem_kari = olagan_kari + olagandisi_gelir - olagandisi_gider
    tablo.append({"kod": "690", "ad": "Dönem Karı / Zararı", "tutar": fmt(donem_kari)})

    # VERGİ VE YASAL YÜKÜMLÜLÜK
    vergi_karsiligi = get(["691"], alacak_karakterli=False)
    tablo.append({"kod": "691", "ad": "Vergi ve Yasal Yükümlülük Karşılığı (-)", "tutar": fmt(vergi_karsiligi)})

    # NET KAR
    net_kar = donem_kari - vergi_karsiligi
    tablo.append({"kod": "692", "ad": "Net Dönem Karı / Zararı", "tutar": fmt(net_kar)})

    return tablo, {
        "donem_kari": donem_kari.quantize(Decimal("0.01")),
        "net_kar": net_kar.quantize(Decimal("0.01"))
    }


def bilanco_hesapla(mizan_listesi):
    aktif = []
    pasif = []

    for row in mizan_listesi:
        kod = row["hesap_kodu"]
        ad = row["hesap_adi"]

        borc_bakiyesi = Decimal(str(row["borc_bakiyesi"]))
        alacak_bakiyesi = Decimal(str(row["alacak_bakiyesi"]))

        tutar_aktif = borc_bakiyesi if borc_bakiyesi > 0 else -alacak_bakiyesi
        tutar_pasif = alacak_bakiyesi if alacak_bakiyesi > 0 else -borc_bakiyesi

        tutar_aktif = tutar_aktif.quantize(Decimal("0.01"))
        tutar_pasif = tutar_pasif.quantize(Decimal("0.01"))

        if kod.startswith(("1", "2")):
            aktif.append({"kod": kod, "ad": ad, "tutar": tutar_aktif})
        elif kod.startswith(("3", "4", "5")):
            pasif.append({"kod": kod, "ad": ad, "tutar": tutar_pasif})

    return aktif, pasif



from decimal import Decimal

def ozet_verileri_hazirla(mizan_listesi):
    toplam_aktif = Decimal("0.00")
    toplam_pasif = Decimal("0.00")
    toplam_gelir = Decimal("0.00")
    toplam_gider = Decimal("0.00")

    hesap_tipi_map = {
        "600":"gelir","601":"gelir","602":"gelir","640":"gelir","641":"gelir",
        "642":"gelir","643":"gelir","644":"gelir","645":"gelir","646":"gelir",
        "647":"gelir","648":"gelir","649":"gelir","671":"gelir","679":"gelir",
        "610":"gider","611":"gider","612":"gider","620":"gider","621":"gider",
        "622":"gider","623":"gider","630":"gider","631":"gider","632":"gider",
        "653":"gider","654":"gider","655":"gider","656":"gider","657":"gider",
        "658":"gider","659":"gider","660":"gider","661":"gider","680":"gider",
        "681":"gider","689":"gider","691":"gider",
        "700":"gider","710":"gider","720":"gider","730":"gider","740":"gider",
        "750":"gider","760":"gider","770":"gider","780":"gider",
        "790":"gider","791":"gider","792":"gider","793":"gider","794":"gider",
        "795":"gider","796":"gider","797":"gider"
    }

    for row in mizan_listesi:
        kod = row["hesap_kodu"]
        net = Decimal(str(row["net_bakiye"]))

        if len(kod) == 3 and kod.startswith("6"):
            tip = hesap_tipi_map.get(kod[:3])
            if tip == "gelir":
                toplam_gelir += abs(net)
            elif tip == "gider":
                toplam_gider += abs(net)

    net_kar = toplam_gelir - toplam_gider

    for row in mizan_listesi:
        kod = row["hesap_kodu"]
        net = Decimal(str(row["net_bakiye"]))
        if len(kod) != 1:
            continue
        if kod in ("1", "2"):
            toplam_aktif += net
        elif kod in ("3", "4", "5"):
            toplam_pasif += abs(net)

    toplam_pasif += net_kar

    pasif_goster = abs(toplam_pasif)
    denge = abs(toplam_aktif) - pasif_goster

    return {
        "gelir": toplam_gelir.quantize(Decimal("0.01")),
        "gider": toplam_gider.quantize(Decimal("0.01")),
        "net_kar": net_kar.quantize(Decimal("0.01"))
    }, {
        "aktif": toplam_aktif.quantize(Decimal("0.01")),
        "pasif": pasif_goster.quantize(Decimal("0.01")),
        "denge": denge.quantize(Decimal("0.01"))
    }


from collections import defaultdict

class FinansalOranlar:
    def __init__(self, mizan_listesi, gelir_tablosu=None, gelir_rakamlar=None):
        self.kod_net = self._kod_net_hesapla(mizan_listesi)
        self.mizan_listesi = mizan_listesi
        self.gelir = gelir_tablosu or []
        self.donem_kari_raw = gelir_rakamlar.get("donem_kari", Decimal("0")) if gelir_rakamlar else Decimal("0")
        self.net_kar_raw = gelir_rakamlar.get("net_kar", Decimal("0")) if gelir_rakamlar else Decimal("0")


    def _kod_net_hesapla(self, mizan_listesi):
        hesap_gruplari = {
            "donen_varliklar": lambda k: k.startswith("1"),
            "hazir_degerler": lambda k: k.startswith("10") or k in ["100", "101", "102", "103", "108"],
            "stoklar": lambda k: k.startswith("15"),
            "ticari_alacaklar": lambda k: k.startswith("12"),
            "duran_varliklar": lambda k: k.startswith("2"),
            "maddi_duran_varliklar": lambda k: k.startswith("25"),
            "kisa_vadeli_borclar": lambda k: k.startswith("3"),
            "ticari_borclar": lambda k: k.startswith("32"),
            "uzun_vadeli_borclar": lambda k: k.startswith("4"),
            "ozkaynak": lambda k: k.startswith("5"),
            "satistan_gelirler": lambda k: k.startswith("60"),
            "satis_indirimleri": lambda k: k.startswith("61"),
            "satisin_maliyeti": lambda k: k.startswith("62"),
            "faaliyet_giderleri": lambda k: k.startswith("63"),
            "finansman_giderleri": lambda k: k.startswith("66"),
            "donem_kari": lambda k: k.startswith("690"),
            "net_kari": lambda k: k.startswith("692"),
        }

        gruplar = defaultdict(lambda: Decimal("0.00"))

        for row in mizan_listesi:
            kod = str(row["hesap_kodu"]).strip()
            borc = Decimal(str(row.get("borc_bakiyesi", "0.00")))
            alacak = Decimal(str(row.get("alacak_bakiyesi", "0.00")))

            for grup, test in hesap_gruplari.items():
                if test(kod):
                    if grup in ["hazir_degerler", "stoklar", "ticari_alacaklar", "duran_varliklar", "maddi_duran_varliklar"]:
                        net = borc - alacak  # Aktif hesaplar
                    else:
                        net = alacak - borc  # Pasif hesaplar

                    gruplar[grup] += net

        return gruplar

    

    def _safe_div(self, num, den):
        try:
            num = Decimal(str(num))
            den = Decimal(str(den))
            if den == 0:
                return Decimal("NaN")
            return (num / den).quantize(Decimal("0.01"))
        except:
            return Decimal("NaN")


    def likidite_oranlari(self):
        HAZIR = {"100", "101", "102", "103", "108"}
        MENKUL = {"110", "111", "112", "118", "119"}
        CIK = {"150", "151", "152", "153", "157", "158", "159",
            "180", "190", "191", "192", "193", "195", "196", "197", "198", "199"}
        DONEN = {"100", "101", "102", "103", "108", "110", "111", "112", "118", "119",
                "120", "121", "122", "124", "126", "127", "128", "129",
                "131", "132", "133", "135", "136", "137", "138", "139",
                "150", "151", "152", "153", "157", "158", "159",
                "170", "178", "179", "180", "181",
                "190", "191", "192", "193", "195", "196", "197", "198", "199"}
        BORC = {"300", "301", "302", "303", "304", "305", "306", "308", "309",
                "320", "321", "322", "326", "329",
                "331", "332", "333", "335", "336", "337",
                "340", "349", "350", "358",
                "360", "361", "368", "369",
                "370", "371", "372", "373", "379",
                "380", "381", "391", "392", "393", "397", "399"}

        donen_varliklar = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"] in DONEN
        )

        hazir_degerler = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"] in HAZIR
        )

        menkul_kiymetler = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"] in MENKUL
        )

        cikartilacak_varliklar = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"] in CIK
        )

        kisa_vadeli_borclar = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"] in BORC
        )

        # Oranlar
        cari_oran = donen_varliklar / kisa_vadeli_borclar
        asit_test = (donen_varliklar - cikartilacak_varliklar) / kisa_vadeli_borclar
        nakit_orani = (hazir_degerler + menkul_kiymetler) / kisa_vadeli_borclar

        print(f"Cari Oran: {cari_oran:.2f}")
        print(f"Asit Test Oranı: {asit_test:.2f}")
        print(f"Nakit Oranı: {nakit_orani:.2f}")

        return {
            "Cari Oran": cari_oran.quantize(Decimal("0.01")),
            "Asit Test Oranı": asit_test.quantize(Decimal("0.01")),
            "Nakit Oranı": nakit_orani.quantize(Decimal("0.01"))
        }



    def mali_oranlar(self):
        k = self.kod_net

        # ✅ Aktif Toplamı (1 ve 2 ile başlayan hesapların net bakiyesi)
        aktif = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"].startswith(("1", "2"))
        )

        # ✅ Yabancı Kaynaklar = KVYK + UVYK (mutlak değer çünkü pasifler negatif)
        # Kısa Vadeli Yabancı Kaynaklar
        kvyk = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"].startswith("3")
        )

        # Uzun Vadeli Yabancı Kaynaklar
        uvyk = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"].startswith("4")
        )
        yabanci_kaynaklar = kvyk + uvyk

        net_mdv =  sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"].startswith("25")
        )

        ozkaynak = sum(
            Decimal(str(row["net_bakiye"]))
            for row in self.mizan_listesi
            if row["hesap_kodu"].startswith("5")
        )

        net_mdv_ozkaynak = net_mdv / ozkaynak

        print("AKTİF:", aktif)
        print("KVYK:", kvyk)
        print("UVYK:", uvyk)
        print("TOPLAM YABANCI KAYNAK:", yabanci_kaynaklar)
        print("FK:", self._safe_div(yabanci_kaynaklar, aktif))
        print("Net MDV:", net_mdv)
        print("Öz Kaynaklar:", ozkaynak)
        print("Net MDV / Öz Kaynaklar:", net_mdv_ozkaynak)

        # ✅ Mali Oranlar
        return {
            "Finansal Kaldıraç": self._safe_div(yabanci_kaynaklar, aktif),
            "Özkaynak / Aktif": self._safe_div(ozkaynak, aktif),
            "KVYK / Yabancı Kaynaklar": self._safe_div(kvyk, yabanci_kaynaklar),
            "UVYK / Yabancı Kaynaklar": self._safe_div(uvyk, yabanci_kaynaklar),
            "Net MDV / Özkaynak": self._safe_div(net_mdv, ozkaynak)
        }
    
    def set_onceki_yil_degerleri(self, onceki_stok, onceki_alacak, onceki_borc):
        self.onceki_yil_stok = onceki_stok
        self.onceki_yil_alacak = onceki_alacak
        self.onceki_yil_borc = onceki_borc

            
    def devir_hizlari(self):
        k = self.kod_net
        net_satis = k.get("satistan_gelirler", Decimal("0")) + k.get("satis_indirimleri", Decimal("0"))
        satisin_maliyeti = k.get("satisin_maliyeti", Decimal("0"))
        stok = abs(k.get("stoklar", Decimal("0")))
        alacak = k.get("ticari_alacaklar", Decimal("0"))
        net_cal_srm = k.get("donen_varliklar", Decimal("0")) - k.get("kisa_vadeli_borclar", Decimal("0"))

        ort_stok = (stok + self.onceki_yil_stok) / 2 if self.onceki_yil_stok > 0 else stok
        ort_alacak = (alacak + self.onceki_yil_alacak) / 2 if self.onceki_yil_alacak > 0 else alacak

        cari_borc = k.get("ticari_borclar", Decimal("0"))
        ort_borc = (self.onceki_yil_borc + cari_borc) / 2 if self.onceki_yil_borc > 0 else cari_borc

        return {
            "Stok Devir Hızı": abs(self._safe_div(satisin_maliyeti, ort_stok)),
            "Alacak Devir Hızı": abs(self._safe_div(net_satis, ort_alacak)),
            "Borç Devir Hızı": abs(self._safe_div(satisin_maliyeti, ort_borc)),
            "Net Çalışma Sermayesi Devir Hızı": abs(self._safe_div(net_satis, net_cal_srm)),
            "Duran Varlık Devir Hızı": abs(self._safe_div(net_satis, k.get("duran_varliklar", Decimal("0")))),
            "Aktif Devir Hızı": abs(self._safe_div(net_satis, k.get("hazir_degerler", Decimal("0")) + stok + alacak + k.get("duran_varliklar", Decimal("0")))),
            "Özkaynak Devir Hızı": abs(self._safe_div(net_satis, k.get("ozkaynak", Decimal("0")))),
        }


    def karlilik_oranlari(self):
        k = self.kod_net

        net_satis = k.get("satistan_gelirler", Decimal("0")) + k.get("satis_indirimleri", Decimal("0"))
        brüt_kar = net_satis - abs(k.get("satisin_maliyeti", Decimal("0")))
        faaliyet_kari = brüt_kar - abs(k.get("faaliyet_giderleri", Decimal("0")))
        fvok = faaliyet_kari - abs(k.get("finansman_giderleri", Decimal("0")))
        aktif = k.get("donen_varliklar", Decimal("0")) + k.get("duran_varliklar", Decimal("0"))

        donem_kari = self.donem_kari_raw
        net_kari = self.net_kar_raw

        print(f"📢 DONEM KARI (690): {donem_kari}")
        print(f"📢 NET KARI (692): {net_kari}")
        print(f"📢 OZKAYNAK (5’li): {k.get('ozkaynak', Decimal('0'))}")

        return {
            "Brüt Kar Marjı": self._safe_div(brüt_kar, net_satis),
            "VÖK / Öz Kaynak": self._safe_div(donem_kari, k.get("ozkaynak", Decimal("0"))),
            "Faaliyet Kar Marjı": self._safe_div(faaliyet_kari, net_satis),
            "FVOK / Faiz": self._safe_div(fvok, abs(k.get("finansman_giderleri", Decimal("0")))),
            "Net Kar Marjı": self._safe_div(net_kari, net_satis),
            "Net Kar / Aktif": self._safe_div(net_kari, abs(aktif)),
        }
