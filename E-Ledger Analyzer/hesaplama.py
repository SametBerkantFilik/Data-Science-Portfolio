from collections import defaultdict

HESAP_ADLARI = {
    "100": "Kasa", "120": "Alıcılar", "300": "Banka Kredileri", "320": "Ticari Borçlar",
    "600": "Yurtiçi Satışlar", "610": "Satış İadeleri", "620": "Satış Maliyeti",
    "770": "Genel Yönetim Giderleri", "679": "Diğer Gelir", "689": "Diğer Gider"
}

def hesap_adi_getir(kod):
    return HESAP_ADLARI.get(kod[:3], "Bilinmeyen Hesap")

def mizan_uret(veriler):
    mizan = defaultdict(lambda: {"borc": 0.0, "alacak": 0.0})
    for v in veriler:
        kod = v["hesap_kodu"]
        tutar = float(v["tutar"])
        yön = v["yön"]
        if yön == "B":
            mizan[kod]["borc"] += tutar
        elif yön == "A":
            mizan[kod]["alacak"] += tutar

    sonuc = []
    for kod, deger in sorted(mizan.items()):
        borc, alacak = deger["borc"], deger["alacak"]
        fark = borc - alacak
        sonuc.append({
            "hesap_kodu": kod,
            "hesap_adi": hesap_adi_getir(kod),
            "borc": round(borc, 2),
            "alacak": round(alacak, 2),
            "borc_bakiyesi": round(fark, 2) if fark > 0 else 0.0,
            "alacak_bakiyesi": round(-fark, 2) if fark < 0 else 0.0
        })
    return sonuc

def gelir_tablosu_hesapla_detayli(veriler):
    gruplar = {
        "60": "brut_satislar", "61": "satis_indirimleri", "62": "satis_maliyeti",
        "63": "faaliyet_giderleri", "64": "diger_faaliyet_gelirleri", "65": "diger_faaliyet_giderleri",
        "66": "finansman_giderleri", "67": "olagandisi_gelirler", "68": "olagandisi_giderler",
        "690": "donem_kari", "691": "vergi_karsiligi", "692": "net_kar"
    }
    toplamlar = {v: 0.0 for v in gruplar.values()}
    for v in veriler:
        kod, tutar, yön = v["hesap_kodu"], float(v["tutar"]), v["yön"]
        for gk, gname in gruplar.items():
            if kod.startswith(gk):
                if yön == "B":
                    toplamlar[gname] += tutar
                elif yön == "A":
                    if gname in ["brut_satislar", "diger_faaliyet_gelirleri", "olagandisi_gelirler", "donem_kari"]:
                        toplamlar[gname] += tutar
                    else:
                        toplamlar[gname] -= tutar
                break

    net_satislar = toplamlar["brut_satislar"] - toplamlar["satis_indirimleri"]
    brut_kar = net_satislar - toplamlar["satis_maliyeti"]
    faaliyet_kari = brut_kar - toplamlar["faaliyet_giderleri"]
    olagan_kari = faaliyet_kari + toplamlar["diger_faaliyet_gelirleri"] - toplamlar["diger_faaliyet_giderleri"] - toplamlar["finansman_giderleri"]
    vergi_oncesi = olagan_kari + toplamlar["olagandisi_gelirler"] - toplamlar["olagandisi_giderler"]
    net_kar = vergi_oncesi - toplamlar["vergi_karsiligi"]

    return [
        {"kalem": "Brüt Satışlar", "tutar": toplamlar["brut_satislar"]},
        {"kalem": "Satış İndirimleri (-)", "tutar": toplamlar["satis_indirimleri"]},
        {"kalem": "Net Satışlar", "tutar": net_satislar},
        {"kalem": "Satışların Maliyeti (-)", "tutar": toplamlar["satis_maliyeti"]},
        {"kalem": "Brüt Kar", "tutar": brut_kar},
        {"kalem": "Faaliyet Giderleri (-)", "tutar": toplamlar["faaliyet_giderleri"]},
        {"kalem": "Faaliyet Karı", "tutar": faaliyet_kari},
        {"kalem": "Diğer Faaliyet Gelirleri", "tutar": toplamlar["diger_faaliyet_gelirleri"]},
        {"kalem": "Diğer Faaliyet Giderleri (-)", "tutar": toplamlar["diger_faaliyet_giderleri"]},
        {"kalem": "Finansman Giderleri (-)", "tutar": toplamlar["finansman_giderleri"]},
        {"kalem": "Olağan Kar", "tutar": olagan_kari},
        {"kalem": "Olağandışı Gelirler", "tutar": toplamlar["olagandisi_gelirler"]},
        {"kalem": "Olağandışı Giderler (-)", "tutar": toplamlar["olagandisi_giderler"]},
        {"kalem": "Vergi Öncesi Kar", "tutar": vergi_oncesi},
        {"kalem": "Vergi Karşılığı (-)", "tutar": toplamlar["vergi_karsiligi"]},
        {"kalem": "Dönem Net Karı", "tutar": net_kar}
    ]

def bilanco_hesapla_detayli(veriler):
    aktifler, pasifler = {}, {}
    at, pt = 0.0, 0.0
    for v in veriler:
        kod, tutar, yön = v["hesap_kodu"], float(v["tutar"]), v["yön"]
        if kod.startswith("1") or kod.startswith("2"):
            if yön == "A":
                aktifler[kod] = aktifler.get(kod, 0) + tutar
                at += tutar
        elif kod.startswith("3") or kod.startswith("4") or kod.startswith("5"):
            if yön == "B":
                pasifler[kod] = pasifler.get(kod, 0) + tutar
                pt += tutar
    return {
        "aktif_toplam": round(at, 2),
        "pasif_toplam": round(pt, 2),
        "denge": round(at - pt, 2),
        "aktifler": aktifler,
        "pasifler": pasifler
    }
