from decimal import Decimal
from collections import OrderedDict
from PySide6.QtWidgets import QInputDialog  # GUI için, eğer terminalse input() kullan


def get_net(mizan: list, kodlar: list):
    toplam = Decimal("0.00")
    for row in mizan:
        kod = row["hesap_kodu"]
        if kod in kodlar or any(kod.startswith(k) for k in kodlar):
            net = Decimal(str(row["net_bakiye"]))
            toplam += net
    return toplam

def to_decimal(text):
    try:
        return max(Decimal(text.replace(",", ".")), Decimal("0.00"))
    except:
        return Decimal("0.00")


def nakit_akim_tablosu_hesapla(cari, onceki):
    tablo = {}

    # A - DÖNEM BAŞI NAKİT MEVCUDU (Önceki dönem 100 + 101 + 102)
    tablo["A. DONEM BASI NAKIT MEVCUDU"] = get_net(onceki, ["100", "101", "102"])

    # B - DÖNEM İÇİ NAKİT GİRİŞLERİ (toplam aşağıda)

    # 1 - Satışlardan Elde Edilen Nakit
    # a) Net Satışlar
    net_satislar = get_net(cari, ["600"]) +  get_net(cari, ["601"]) + get_net(cari,["602"]) + get_net(cari,["610"]) + get_net(cari,["611"]) + get_net(cari, ["612"])
    tablo["B.1.a) Net Satışlar"] = net_satislar

    # b) Ticari Alacaklardaki Azalışlar
    alacak_kodlari = ["120", "121", "127", "128", "220", "221"]
    alacak_cari = get_net(cari, alacak_kodlari)
    alacak_onceki = get_net(onceki, alacak_kodlari)

    if alacak_cari < alacak_onceki:
        tablo["B.1.b) Ticari Alacaklardaki Azalislar"] = alacak_onceki - alacak_cari
    else:
        tablo["B.1.b) Ticari Alacaklardaki Azalislar"] = Decimal("0.00")

    # c) Ticari Alacaklardaki Artışlar (-)
    if alacak_cari > alacak_onceki:
        fark = alacak_cari - alacak_onceki
    else:
        fark = Decimal("0.00")

    ekstra_kodlar = ["34", "44"]
    ekstra_cari = get_net(cari, ekstra_kodlar)
    ekstra_onceki = get_net(onceki, ekstra_kodlar)

    if ekstra_cari > ekstra_onceki:
        fark += ekstra_cari - ekstra_onceki

    tablo["B.1.c) Ticari Alacaklardaki Artislar (-)"] = fark


    tablo["B.1. SATISLARDAN ELDE EDILEN NAKIT"] = (
    tablo["B.1.a) Net Satışlar"] +
    tablo["B.1.b) Ticari Alacaklardaki Azalislar"] -
    tablo["B.1.c) Ticari Alacaklardaki Artislar (-)"]
)
    
    # 2 - Diğer Faaliyetlerden Olağan Gelir ve Karlardan Dolayı Sağlanan Nakit

    # 64'lü gelir hesapları
    gelir_64 = get_net(cari, ["64"])

    # Duran varlık artış farkı: cari > önceki ise fark çıkar
    duran_kodlar = ["132", "133", "181", "281"]
    duran_cari = get_net(cari, duran_kodlar)
    duran_onceki = get_net(onceki, duran_kodlar)
    duran_fark = max(duran_cari - duran_onceki, Decimal("0.00"))

    # Karşılık azalış farkı: önceki > cari ise fark çıkar
    karsilik_kodlar = ["380", "480"]
    karsilik_onceki = get_net(onceki, karsilik_kodlar)
    karsilik_cari = get_net(cari, karsilik_kodlar)
    karsilik_fark = max(karsilik_onceki - karsilik_cari, Decimal("0.00"))

    # 644 ve 647 gelirleri düş
    diger_gelir_eksi = get_net(cari, ["644", "647"])

    # Hesapla
    tablo["B.2. DIGER FAALIYETLERDEN OLAGAN GELIR VE KARLARDAN DOLAYI SAGLANAN NAKIT"] = gelir_64 - duran_fark - karsilik_fark - diger_gelir_eksi

    # 3 - Olağandışı Gelir ve Karlardan Sağlanan Nakit
    tablo["B.3. OLAGAN DISI GELIR VE KARLARDAN SAGLANAN NAKIT"] = get_net(cari, ["67"])

    # 4 - Kısa Vadeli Yabancı Kaynaklardaki Artışlardan Sağlanan Nakit (Alımlarla İlgili Olmayan)

    # a) Menkul Kıymet İhraçlarından (305 + 306 - 308)
    a_artis_kodlar = ["305", "306"]
    a_eksi_kodlar = ["308"]
    fark_a_artis = max(get_net(cari, a_artis_kodlar) - get_net(onceki, a_artis_kodlar), Decimal("0.00"))
    fark_a_eksi = max(get_net(cari, a_eksi_kodlar) - get_net(onceki, a_eksi_kodlar), Decimal("0.00"))
    tablo["B.4.a) Menkul Kiymet Ihraclarindan"] = fark_a_artis - fark_a_eksi

    # b) Alınan Krediler (300 + 309)
    b_kodlar = ["300", "309"]
    tablo["B.4.b) Alinan Krediler"] = max(get_net(cari, b_kodlar) - get_net(onceki, b_kodlar), Decimal("0.00"))

    # c) Diğer Artışlar
    c_kodlar = ["326", "331", "332", "333", "336", "340", "349", "350", "360", "380", "397", "399"]
    tablo["B.4.c) Diger Artislar"] = max(get_net(cari, c_kodlar) - get_net(onceki, c_kodlar), Decimal("0.00"))

    # Toplamı al
    tablo["B.4. KISA VADELI YABANCI KAYNAKLARDAKI ARTISLARDAN SAGLANAN NAKIT (ALIMLARLA ILGILI OLMAYAN)"] = tablo["B.4.a) Menkul Kiymet Ihraclarindan"] + tablo["B.4.b) Alinan Krediler"] + tablo["B.4.c) Diger Artislar"]


    # 5 - Uzun Vadeli Yabancı Kaynaklardaki Artışlardan Sağlanan Nakit (Alımlarla İlgili Olmayan)
    # a) Menkul Kıymet İhraçlarından
    a_kod_artis = ["405", "406"]
    a_kod_eksi = ["408"]

    fark_a_artis = max(get_net(cari, a_kod_artis) - get_net(onceki, a_kod_artis), Decimal("0.00"))
    fark_a_eksi = max(get_net(cari, a_kod_eksi) - get_net(onceki, a_kod_eksi), Decimal("0.00"))
    tablo["B.5.a) Menkul Kiymet Ihraclarindan"] = fark_a_artis - fark_a_eksi

    # b) Alınan Krediler
    b_kodlar = ["400", "409"]
    tablo["B.5.b) Alinan Krediler"] = max(get_net(cari, b_kodlar) - get_net(onceki, b_kodlar), Decimal("0.00"))

    # c) Diğer Artışlar
    c_kodlar = ["426", "431", "432", "433", "436", "440", "449", "450", "460", "480", "497", "499"]
    tablo["B.5.c) Diger Artislar"] = max(get_net(cari, c_kodlar) - get_net(onceki, c_kodlar), Decimal("0.00"))

    # toplam
    tablo["B.5. UZUN VADELI YABANCI KAYNAKLARDAKI ARTISLARDAN SAGLANAN NAKIT (ALIMLARLA ILGILI OLMAYAN)"] = tablo["B.5.a) Menkul Kiymet Ihraclarindan"] + tablo["B.5.b) Alinan Krediler"] + tablo["B.5.c) Diger Artislar"]


    # 6 - Sermaye Artışından Sağlanan Nakit (500, 501 farkı)
    kodlar_6 = ["500", "501"]
    tablo["B.6. SERMAYE ARTISINDAN SAGLANAN NAKIT"] = max(get_net(cari, kodlar_6) - get_net(onceki, kodlar_6), Decimal("0.00"))


    # 7 - Hisse Senedi İhraç Primlerinden Sağlanan Nakit (520 farkı)
    tablo["B.7. HISSE SENEDI IHRAC PRIMLERINDEN SAGLANAN NAKIT"] = max(get_net(cari, ["520"]) - get_net(onceki, ["520"]), Decimal("0.00"))

    # 8 - Diğer Nakit Girişleri
    kodlar_8 = ["110", "111", "112", "118", "126", "131", "135", "136", "138",
                "179", "181", "190", "193", "195", "196", "198"]

    cari_8 = get_net(cari, kodlar_8)
    onceki_8 = get_net(onceki, kodlar_8)
    tablo["B.8. DIGER NAKIT GIRISLERI"] = max(onceki_8 - cari_8, Decimal("0.00"))

    # B - DÖNEM İÇİ NAKİT GİRİŞLERİ (B.1 + B.2. DIGER FAALIYETLERDEN OLAGAN GELIR VE KARLARDAN DOLAYI SAGLANAN NAKIT + ... + B.8. DIGER NAKIT GIRISLERI)
    tablo["B. DONEM ICI NAKIT GIRISLERI"] = sum([
        tablo.get("B.1. SATISLARDAN ELDE EDILEN NAKIT", Decimal("0.00")),
        tablo.get("B.2. DIGER FAALIYETLERDEN OLAGAN GELIR VE KARLARDAN DOLAYI SAGLANAN NAKIT", Decimal("0.00")),
        tablo.get("B.3. OLAGAN DISI GELIR VE KARLARDAN SAGLANAN NAKIT", Decimal("0.00")),
        tablo.get("B.4. KISA VADELI YABANCI KAYNAKLARDAKI ARTISLARDAN SAGLANAN NAKIT (ALIMLARLA ILGILI OLMAYAN)", Decimal("0.00")),
        tablo.get("B.5. UZUN VADELI YABANCI KAYNAKLARDAKI ARTISLARDAN SAGLANAN NAKIT (ALIMLARLA ILGILI OLMAYAN)", Decimal("0.00")),
        tablo.get("B.6. SERMAYE ARTISINDAN SAGLANAN NAKIT", Decimal("0.00")),
        tablo.get("B.7. HISSE SENEDI IHRAC PRIMLERINDEN SAGLANAN NAKIT", Decimal("0.00")),
        tablo.get("B.8. DIGER NAKIT GIRISLERI", Decimal("0.00")),
    ])



    # C - DÖNEM İÇİ NAKİT ÇIKIŞLARI (gelecek)
    # C.1.a) Satislarin Maliyeti - Satışların Maliyeti (62)
    tablo["C.1.a) Satislarin Maliyeti"] = get_net(cari, ["62"])

    # C.1.b) Stoklardaki Artislar - Stoklardaki Artışlar
    stok_kodlari = ["150", "151", "152", "153", "157", "159", "293", "294"]
    stok_cari = get_net(cari, stok_kodlari)
    stok_onceki = get_net(onceki, stok_kodlari)
    tablo["C.1.b) Stoklardaki Artislar"] = max(stok_cari - stok_onceki, Decimal("0.00"))

    # C.1.c) Ticari Borclardaki (Alimlardan Kaynaklanan) Azalislar - Ticari Borçlardaki Azalışlar
    borc_kodlari = ["320", "321", "329"]
    borc_cari = get_net(cari, borc_kodlari)
    borc_onceki = get_net(onceki, borc_kodlari)
    tablo["C.1.c) Ticari Borclardaki (Alimlardan Kaynaklanan) Azalislar"] = max(borc_onceki - borc_cari, Decimal("0.00"))

    # C.1.d) Ticari Borclardaki (Alimlardan Kaynaklanan) Artislar - Ticari Borçlardaki Artışlar
    tablo["C.1.d) Ticari Borclardaki (Alimlardan Kaynaklanan) Artislar"] = max(borc_cari - borc_onceki, Decimal("0.00"))

    # C.1.e) Amortisman ve Nakit Cikisi Gerektirmeyen Giderler (-) - Amortisman ve Nakit Çıkışı Gerektirmeyen Giderler (-)
    amortisman_kodlari = [
        "119", "129", "139", "158", "180", "181", "199", "222", "229",
        "237", "239", "249", "257", "268", "278", "280", "281", "298",
        "299", "322", "337", "380", "381", "422", "437", "480", "481"
    ]
    tablo["C.1.e) Amortisman ve Nakit Cikisi Gerektirmeyen Giderler (-)"] = get_net(cari, amortisman_kodlari)

    # C.1.f) Stoklardaki Azalislar (-) - Stoklardaki Azalışlar (-) → C.1.b) Stoklardaki Artislar'nin tam tersi
    tablo["C.1.f) Stoklardaki Azalislar (-)"] = max(stok_onceki - stok_cari, Decimal("0.00"))

    # C.1 - Toplam
    tablo["C.1. MALIYETLERDEN KAYNAKLANAN NAKIT CIKISLARI"] = (
        tablo["C.1.a) Satislarin Maliyeti"]
        + tablo["C.1.b) Stoklardaki Artislar"]
        + tablo["C.1.c) Ticari Borclardaki (Alimlardan Kaynaklanan) Azalislar"]
        + tablo["C.1.d) Ticari Borclardaki (Alimlardan Kaynaklanan) Artislar"]
        - tablo["C.1.e) Amortisman ve Nakit Cikisi Gerektirmeyen Giderler (-)"]
        - tablo["C.1.f) Stoklardaki Azalislar (-)"]
    )


    # C.2.a) Arastirma ve Gelistirme Giderleri - Araştırma ve Geliştirme Giderleri
    tablo["C.2.a) Arastirma ve Gelistirme Giderleri"] = get_net(cari, ["750"])

    # C.2.b) Pazarlama Satis ve Dagitim Giderleri - Pazarlama Satış ve Dağıtım Giderleri
    tablo["C.2.b) Pazarlama Satis ve Dagitim Giderleri"] = get_net(cari, ["760"])

    # C.2.c) Genel Yonetim Giderleri - Genel Yönetim Giderleri (770 - ilgili stok azalış farkı)
    genel_yonetim = get_net(cari, ["770"])
    gider_kodlari = ["360.01", "361", "379", "381", "481"]
    gider_cari = get_net(cari, gider_kodlari)
    gider_onceki = get_net(onceki, gider_kodlari)
    gider_fark = max(gider_cari - gider_onceki, Decimal("0.00"))
    tablo["C.2.c) Genel Yonetim Giderleri"] = genel_yonetim - gider_fark


    # C.2.d)  Amortisman ve Nakit Cikisi Gerektirmeyen Diger Giderler (-) - Amortisman ve Nakit Çıkışı Gerektirmeyen Diğer Giderler (-)
    diger_cari = get_net(cari, ["257", "268", "278", "652", "654", "657"])
    diger_onceki = get_net(onceki, ["257", "268", "278", "652", "654", "657"])


    if diger_cari > diger_onceki:
        # Kullanıcıdan 2 değer iste: cari girilen, önceki girilen
        cari_text, ok_cari = QInputDialog.getText(None, "Kullanıcı Girişi", 
            "Cari Dönem Amortisman ve Nakit Çıkışı Gerektirmeyen Diğer Giderler (-):")
        if ok_cari:
            try:
                cari_girilen = Decimal(cari_text.replace(",", "."))
            except:
                cari_girilen = Decimal("0.00")
        else:
            cari_girilen = Decimal("0.00")

        onceki_text, ok_onceki = QInputDialog.getText(None, "Kullanıcı Girişi", 
            "Önceki Dönem Amortisman ve Nakit Çıkışı Gerektirmeyen Diğer Giderler (-):")
        if ok_onceki:
            try:
                onceki_girilen = Decimal(onceki_text.replace(",", "."))
            except:
                onceki_girilen = Decimal("0.00")
        else:
            onceki_girilen = Decimal("0.00")

        fark = cari_girilen - onceki_girilen
        if fark < Decimal("0.00"):
            fark = Decimal("0.00")

        tablo["C.2.d)  Amortisman ve Nakit Cikisi Gerektirmeyen Diger Giderler (-)"] = fark
    else:
        tablo["C.2.d)  Amortisman ve Nakit Cikisi Gerektirmeyen Diger Giderler (-)"] = Decimal("0.00")

    # C.2 - Toplam
    tablo["C.2. FAALIYET GIDERLERINE ILISKIN NAKIT CIKISLARI"] = (
        tablo["C.2.a) Arastirma ve Gelistirme Giderleri"]
        + tablo["C.2.b) Pazarlama Satis ve Dagitim Giderleri"]
        + tablo["C.2.c) Genel Yonetim Giderleri"]
        + tablo["C.2.d)  Amortisman ve Nakit Cikisi Gerektirmeyen Diger Giderler (-)"]
    )

    # C.3.a) Diger Faaliyetlerle Ilgili Olagan Gider ve Zararlar - Diğer Faaliyetlerle İlgili Olağan Gider ve Zararlar
    tablo["C.3.a) Diger Faaliyetlerle Ilgili Olagan Gider ve Zararlar"] = get_net(cari, ["65"])

    # C.3.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-) - Amortisman ve Nakit Çıkışı Gerektirmeyen Diğer Gider ve Zararlar (-)
    zarar_kodlari = ["257", "268", "278"]
    zarar_cari = get_net(cari, zarar_kodlari)
    zarar_onceki = get_net(onceki, zarar_kodlari)

    if zarar_cari > zarar_onceki:
        cari_text, ok_cari = QInputDialog.getText(None, "Kullanıcı Girişi", 
            "Cari Dönem  Amortisman ve Nakit Çıkışı Gerektirmeyen Diğer Gider ve Zararlar (-):")
        onceki_text, ok_onceki = QInputDialog.getText(None, "Kullanıcı Girişi", 
            "Önceki Dönem Amortisman ve Nakit Çıkışı Gerektirmeyen Diğer Gider ve Zararlar (-):")

        if ok_cari and ok_onceki:
            try:
                cari_girilen = Decimal(cari_text.replace(",", "."))
                onceki_girilen = Decimal(onceki_text.replace(",", "."))
                fark = cari_girilen - onceki_girilen
                if fark < Decimal("0.00"):
                    fark = Decimal("0.00")
                tablo["C.3.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)"] = fark
            except:
                tablo["C.3.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)"] = Decimal("0.00")
        else:
            tablo["C.3.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)"] = Decimal("0.00")
    else:
        tablo["C.3.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)"] = Decimal("0.00")


    # C.3 - Toplam (a - b)
    tablo["C.3. DIGER FAALIYETLERDEN OLAGAN GIDER VE ZARARLARA ILISKIN NAKIT CIKISLARI"] = tablo["C.3.a) Diger Faaliyetlerle Ilgili Olagan Gider ve Zararlar"] - tablo["C.3.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)"]


    # C.4. FINANSMAN GIDERLERINDEN DOLAYI NAKIT CIKISLARI - Finansman Giderlerinden Dolayı Nakit Çıkışları
    finansman_gider = get_net(cari, ["66"])

    kredi_faiz_kodlari = ["308", "408"]
    kredi_cari = get_net(cari, kredi_faiz_kodlari)
    kredi_onceki = get_net(onceki, kredi_faiz_kodlari)
    kredi_farki = max(kredi_cari - kredi_onceki, Decimal("0.00"))

    pasif_fark_kodlari = ["381"]
    pasif_onceki = get_net(onceki, pasif_fark_kodlari)
    pasif_cari = get_net(cari, pasif_fark_kodlari)
    pasif_farki = max(pasif_onceki - pasif_cari, Decimal("0.00"))

    tablo["C.4. FINANSMAN GIDERLERINDEN DOLAYI NAKIT CIKISLARI"] = finansman_gider - kredi_farki - pasif_farki


    # C.5.a) Olagandisi Gider ve Zararlar - Olağandışı Gider ve Zararlar
    tablo["C.5.a) Olagandisi Gider ve Zararlar"] = get_net(cari, ["68"])

    # C.5.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-) - Amortisman ve Nakit Çıkışı Gerektirmeyen Diğer Gider ve Zararlar
    b_kodlar = ["257", "268", "278", "299", "680", "681", "689"]
    b_toplam = get_net(cari, b_kodlar)
    tablo["C.5.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)"] = b_toplam

    # C.5 - Toplam (a - b)
    tablo["C.5. OLAGAN DISI GIDER VE ZARARLARDAN DOLAYI NAKIT CIKISI"] = tablo["C.5.a) Olagandisi Gider ve Zararlar"] - tablo["C.5.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)"]


    # C.6 - Duran Varlık Yatırımlarına İlişkin Nakit Çıkışları
    yatirim_kodlari = ["240", "242", "245", "248", "250", "251", "252", "253", "254", "255", "256",
                    "258", "259", "260", "261", "262", "263", "264", "267", "269", "271", "272", "277", "279"]
    yatirim_cari = get_net(cari, yatirim_kodlari)
    yatirim_onceki = get_net(onceki, yatirim_kodlari)
    yatirim_farki = max(yatirim_cari - yatirim_onceki, Decimal("0.00"))

    azalan_kodlar = ["243", "246"]
    azalan_cari = get_net(cari, azalan_kodlar)
    azalan_onceki = get_net(onceki, azalan_kodlar)
    azalan_farki = max(azalan_onceki - azalan_cari, Decimal("0.00"))

    tablo["C.6. DURAN VARLIKLAR YATIRIMLARINA ILISKIN NAKIT CIKISLARI"] = yatirim_farki + azalan_farki

    # C.7.a) Menkul Kiymetler Anapara Odemeler - Menkul Kıymetler Anapara Ödemeleri
    a_kodlar = ["304", "305", "306"]
    a_cari = get_net(cari, a_kodlar)
    a_onceki = get_net(onceki, a_kodlar)
    tablo["C.7.a) Menkul Kiymetler Anapara Odemeler"] = max(a_onceki - a_cari, Decimal("0.00"))

    # C.7.b) Alinan Krediler Anapara Odemeleri - Alınan Krediler Anapara Ödemeleri
    b_kodlar = ["300", "303"]
    b_cari = get_net(cari, b_kodlar)
    b_onceki = get_net(onceki, b_kodlar)
    tablo["C.7.b) Alinan Krediler Anapara Odemeleri"] = max(b_onceki - b_cari, Decimal("0.00"))

    # C.7.c) Diger Odemeler - Diğer Ödemeler
    c_kodlar = ["326", "331", "332", "333", "335", "336", "340", "349", "360",
                "361", "368", "369", "379", "381", "397", "399"]
    c_cari = get_net(cari, c_kodlar)
    c_onceki = get_net(onceki, c_kodlar)
    tablo["C.7.c) Diger Odemeler"] = max(c_onceki - c_cari, Decimal("0.00"))

    tablo["C.7. KISA VADELI YABANCI KAYNAK ODEMELERI (ALIMLARLA ILGILI OLMAYAN)"] = tablo["C.7.a) Menkul Kiymetler Anapara Odemeler"] + tablo["C.7.b) Alinan Krediler Anapara Odemeleri"] + tablo["C.7.c) Diger Odemeler"]



    # C.8.a) Menkul Kiymetler Anapara Odemeleri - Menkul Kıymetler Anapara Ödemeleri
    kodlar_a = ["405", "407"]
    onceki_a = get_net(onceki, kodlar_a)
    cari_a = get_net(cari, kodlar_a)
    tablo["C.8.a) Menkul Kiymetler Anapara Odemeleri"] = max(onceki_a - cari_a, Decimal("0.00"))

    # C.8.b) Alinan Krediler Anapara Odemeleri - Alınan Krediler Anapara Ödemeleri
    kodlar_b = ["400", "409"]
    onceki_b = get_net(onceki, kodlar_b)
    cari_b = get_net(cari, kodlar_b)
    tablo["C.8.b) Alinan Krediler Anapara Odemeleri"] = max(onceki_b - cari_b, Decimal("0.00"))

    # C.8.c) Diger Odemeler - Diğer Ödemeler
    kodlar_c = ["426", "431", "432", "433", "436", "438", "440", "449", "479", "481", "499"]
    onceki_c = get_net(onceki, kodlar_c)
    cari_c = get_net(cari, kodlar_c)
    tablo["C.8.c) Diger Odemeler"] = max(onceki_c - cari_c, Decimal("0.00"))
     # C.8 Toplamı
    tablo["C.8. UZUN VADELI YABANCI KAYNAK ODEMELERI (ALIMLARLA ILGILI OLMAYAN)" ] = tablo["C.8.a) Menkul Kiymetler Anapara Odemeleri"] + tablo["C.8.b) Alinan Krediler Anapara Odemeleri"] + tablo["C.8.c) Diger Odemeler"]



    # C.9. ODENEN VERGI VE BENZERLERI Toplamı
    tablo["C.9. ODENEN VERGI VE BENZERLERI"] = get_net(cari, ["370", "371"])

    # C.10. DIGER NAKIT CIKISLARI Toplamı
    kodlar_10 = ["110", "111", "112", "118", "126", "131", "132", "133", "135", "136",
             "170", "180", "190", "193", "195", "196", "197", "198",
             "226", "231", "232", "233", "235", "236", "280", "291", "293", "297"]

    cari_10 = get_net(cari, kodlar_10)
    onceki_10 = get_net(onceki, kodlar_10)

    tablo["C.10. DIGER NAKIT CIKISLARI"] = max(cari_10 - onceki_10, Decimal("0.00"))

    # C Toplam
    tablo["C. DONEM ICI NAKIT CIKISLARI"] = (
    tablo.get("C.1. MALIYETLERDEN KAYNAKLANAN NAKIT CIKISLARI", Decimal("0.00")) +
    tablo.get("C.2. FAALIYET GIDERLERINE ILISKIN NAKIT CIKISLARI", Decimal("0.00")) +
    tablo.get("C.3. DIGER FAALIYETLERDEN OLAGAN GIDER VE ZARARLARA ILISKIN NAKIT CIKISLARI", Decimal("0.00")) +
    tablo.get("C.4. FINANSMAN GIDERLERINDEN DOLAYI NAKIT CIKISLARI", Decimal("0.00")) +
    tablo.get("C.5. OLAGAN DISI GIDER VE ZARARLARDAN DOLAYI NAKIT CIKISI", Decimal("0.00")) +
    tablo.get("C.6. DURAN VARLIKLAR YATIRIMLARINA ILISKIN NAKIT CIKISLARI", Decimal("0.00")) +
    tablo.get("C.7. KISA VADELI YABANCI KAYNAK ODEMELERI (ALIMLARLA ILGILI OLMAYAN)", Decimal("0.00")) +
    tablo.get("C.8. UZUN VADELI YABANCI KAYNAK ODEMELERI (ALIMLARLA ILGILI OLMAYAN)" , Decimal("0.00")) +
    tablo.get("C.9. ODENEN VERGI VE BENZERLERI", Decimal("0.00")) +
    tablo.get("C.10. DIGER NAKIT CIKISLARI", Decimal("0.00"))
)

    # D - DÖNEM SONU NAKİT MEVCUDU = A + B + C
    tablo["D. DONEM SONU NAKIT MEVCUDU  ( A+B+C )"] = tablo["A. DONEM BASI NAKIT MEVCUDU"] + tablo["B. DONEM ICI NAKIT GIRISLERI"] + tablo["C. DONEM ICI NAKIT CIKISLARI"]

    # E - NAKİT ARTIŞI / AZALIŞI = B - C
    tablo["E. NAKIT ARTISI VEYA AZALISI  ( B-C )"] = tablo["B. DONEM ICI NAKIT GIRISLERI"] - tablo["C. DONEM ICI NAKIT CIKISLARI"]

    dizi=[
        "A. DONEM BASI NAKIT MEVCUDU",
        "B. DONEM ICI NAKIT GIRISLERI",
        "B.1. SATISLARDAN ELDE EDILEN NAKIT",
        "B.1.a) Net Satışlar",
        "B.1.b) Ticari Alacaklardaki Azalislar",
        "B.1.c) Ticari Alacaklardaki Artislar (-)",
        "B.2. DIGER FAALIYETLERDEN OLAGAN GELIR VE KARLARDAN DOLAYI SAGLANAN NAKIT",
        "B.3. OLAGAN DISI GELIR VE KARLARDAN SAGLANAN NAKIT",
        "B.4. KISA VADELI YABANCI KAYNAKLARDAKI ARTISLARDAN SAGLANAN NAKIT (ALIMLARLA ILGILI OLMAYAN)",
        "B.4.a) Menkul Kiymet Ihraclarindan",
        "B.4.b) Alinan Krediler",
        "B.4.c) Diger Artislar",
        "B.5. UZUN VADELI YABANCI KAYNAKLARDAKI ARTISLARDAN SAGLANAN NAKIT (ALIMLARLA ILGILI OLMAYAN)",
        "B.5.a) Menkul Kiymet Ihraclarindan",
        "B.5.b) Alinan Krediler",
        "B.5.c) Diger Artislar",
        "B.6. SERMAYE ARTISINDAN SAGLANAN NAKIT",
        "B.7. HISSE SENEDI IHRAC PRIMLERINDEN SAGLANAN NAKIT",
        "B.8. DIGER NAKIT GIRISLERI",
        "C. DONEM ICI NAKIT CIKISLARI",
        "C.1. MALIYETLERDEN KAYNAKLANAN NAKIT CIKISLARI",
        "C.1.a) Satislarin Maliyeti",
        "C.1.b) Stoklardaki Artislar",
        "C.1.c) Ticari Borclardaki (Alimlardan Kaynaklanan) Azalislar",
        "C.1.d) Ticari Borclardaki (Alimlardan Kaynaklanan) Artislar",
        "C.1.e) Amortisman ve Nakit Cikisi Gerektirmeyen Giderler (-)",
        "C.1.f) Stoklardaki Azalislar (-)",
        "C.2. FAALIYET GIDERLERINE ILISKIN NAKIT CIKISLARI",
        "C.2.a) Arastirma ve Gelistirme Giderleri",
        "C.2.b) Pazarlama Satis ve Dagitim Giderleri",
        "C.2.c) Genel Yonetim Giderleri",
        "C.2.d)  Amortisman ve Nakit Cikisi Gerektirmeyen Diger Giderler (-)",
        "C.3. DIGER FAALIYETLERDEN OLAGAN GIDER VE ZARARLARA ILISKIN NAKIT CIKISLARI",
        "C.3.a) Diger Faaliyetlerle Ilgili Olagan Gider ve Zararlar",
        "C.3.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)",
        "C.4. FINANSMAN GIDERLERINDEN DOLAYI NAKIT CIKISLARI",
        "C.5. OLAGAN DISI GIDER VE ZARARLARDAN DOLAYI NAKIT CIKISI",
        "C.5.a) Olagandisi Gider ve Zararlar",
        "C.5.b) Amortisman ve Nakit Cikisi Gerektirmeyen Diger Gider ve Zararlar (-)",
        "C.6. DURAN VARLIKLAR YATIRIMLARINA ILISKIN NAKIT CIKISLARI",
        "C.7. KISA VADELI YABANCI KAYNAK ODEMELERI (ALIMLARLA ILGILI OLMAYAN)",
        "C.7.a) Menkul Kiymetler Anapara Odemeler",
        "C.7.b) Alinan Krediler Anapara Odemeleri",
        "C.7.c) Diger Odemeler",
        "C.8. UZUN VADELI YABANCI KAYNAK ODEMELERI (ALIMLARLA ILGILI OLMAYAN)",
        "C.8.a) Menkul Kiymetler Anapara Odemeleri",
        "C.8.b) Alinan Krediler Anapara Odemeleri",
        "C.8.c) Diger Odemeler",
        "C.9. ODENEN VERGI VE BENZERLERI",
        "C.10. DIGER NAKIT CIKISLARI",
        "D. DONEM SONU NAKIT MEVCUDU  ( A+B+C )",
        "E. NAKIT ARTISI VEYA AZALISI  ( B-C )"
    ]

    return OrderedDict((k, tablo[k]) for k in dizi if k in tablo)