from collections import defaultdict
from decimal import Decimal

def hesap_adi_getir(kod):
    hesap_adi_map = {
    # 1 - DÖNEN VARLIKLAR
    # 10 - Hazır Değerler
    "100": "Kasa",
    "101": "Alınan Çekler",
    "102": "Bankalar",
    "103": "Verilen Çekler ve Ödeme Emirleri (-)",
    "108": "Diğer Hazır Değerler",

    # 11 - Menkul Kıymetler
    "110": "Hisse Senetleri",
    "111": "Özel Kesim Tahvil ,Sen. ve Bonoları",
    "112": "Kamu Kesimi Tahvil , Sen. ve Bonoları",
    "118": "Diğer Menkul Kıymetler",
    "119": "Menkul Kıymetler Değer Düşüklüğü Karşılığı (-)",

    # 12 - Ticari Alacaklar
    "120": "Alıcılar",
    "121": "Alacak Senetleri",
    "122": "Alacak Senetleri Reeskontu (-)",
    "124": "Kazanılmamış Finansal Kiralama Faiz Geliri (-)",
    "126": "Verilen Depozito ve Teminatlar",
    "127": "Diğer Ticari Alacak Senetleri ve Bonoları",
    "128": "Şüpheli Ticari Alacaklar",
    "129": "Şüpheli Ticari Alacaklar Karşılığı (-)",

    # 13 - Diğer Alacaklar
    "131": "Ortaklardan Alacaklar",
    "132": "İştiraklerden Alacaklar",
    "133": "Bağlı Ortaklıklardan Alacaklar",
    "135": "Personelden Alacaklar",
    "136": "Diğer Çeşitli Alacaklar",
    "137": "Diğer Alacak Senetleri Reeskontu (-)",
    "138": "Şüpheli Diğer Alacaklar",
    "139": "Şüpheli Diğer Alacaklar Karşılığı (-)",

    # 15 - Stoklar
    "150": "İlk Madde ve Malzeme",
    "151": "Yarı Mamuller - Üretim",
    "152": "Mamuller",
    "153": "Ticari Mallar",
    "157": "Diğer Stoklar",
    "158": "Stok Değer Düşüklüğü Karşılığı (-)",
    "159": "Verilen Sipariş Avansları",

    # 17 - Yıllara Yaygın İnşaat ve Onarım Maliyetleri
    "170": "Yıllara Yaygın İnşaat ve Onarım Maliyetleri",
    "178": "Yıllara Yaygın İnşaat Enflasyon Düzeltmesi",
    "179": "Taşeronlara Verilen Avanslar",

    # 18 - Gelecek Aylara Ait Giderler ve Gelir Tahakkukları
    "180": "Gelecek Aylara Ait Giderler",
    "181": "Gelir Tahakkukları",

    # 19 - Diğer Dönen Varlıklar
    "190": "Devreden KDV",
    "191": "İndirilecek KDV",
    "192": "Diğer KDV",
    "193": "Peşin Ödenen Vergiler ve Fonlar",
    "195": "İş Avansları",
    "196": "Personel Avansları",
    "197": "Sayım ve Tesellüm Noksanları",
    "198": "Diğer Çeşitli Dönen Varlıklar",
    "199": "Diğer Dönen Varlıklar Karşılığı (-)",

    # 2 - DURAN VARLIKLAR
    # 22 - TİCARİ ALACAKLAR
    "220": "Alıcılar",
    "221": "Alacak Senetleri",
    "222": "Alacak Senetleri Reeskontu (-)",
    "224": "Kazanılmamış Finansal Kiralama Faiz Geliri (-)",
    "226": "Verilen Depozito ve Teminatlar",
    "229": "Şüpheli Alacaklar Karşılığı (-)",

    # 23 - DİĞER ALACAKLAR
    "231": "Ortaklardan Alacaklar",
    "232": "İştiraklerden Alacaklar",
    "233": "Bağlı Ortaklıklardan Alacaklar",
    "235": "Personelden Alacaklar",
    "236": "Diğer Çeşitli Alacaklar",
    "237": "Diğer Alacak Senetleri Reeskontu (-)",
    "239": "Şüpheli Diğer Alacaklar Karşılığı (-)",

    # 24 - MALİ DURAN VARLIKLAR
    "240": "Bağlı Menkul Kıymetler",
    "241": "Bağlı Menkul Kıymetler Değer Düşüklüğü Karşılığı (-)",
    "242": "İştirakler",
    "243": "İştiraklere Sermaye Taahhütleri (-)",
    "244": "İştirakler Sermaye Payları Değer Düşüklüğü Karşılığı (-)",
    "245": "Bağlı Ortaklıklar",
    "246": "Bağlı Ortaklıklar Sermaye Taahhütleri (-)",
    "247": "Bağlı Ortaklıklar Sermaye Payları Değer Düşüklüğü Karşılığı (-)",
    "248": "Diğer Mali Duran Varlıklar",
    "249": "Diğer Mali Duran Varlıklar Karşılığı (-)",

    # 25 - MADDİ DURAN VARLIKLAR
    "250": "Arazi ve Arsalar",
    "251": "Yeraltı ve Yerüstü Düzenleri",
    "252": "Binalar",
    "253": "Tesis, Makine ve Cihazlar",
    "254": "Taşıtlar",
    "255": "Demirbaşlar",
    "256": "Diğer Maddi Duran Varlıklar",
    "257": "Birikmiş Amortismanlar (-)",
    "258": "Yapılmakta Olan Yatırımlar",
    "259": "Verilen Avanslar",

    # 26 - MADDİ OLMAYAN DURAN VARLIKLAR
    "260": "Haklar",
    "261": "Şerefiye",
    "262": "Kuruluş ve Örgütlenme Giderleri",
    "263": "Araştırma ve Geliştirme Giderleri",
    "264": "Özel Maliyetler",
    "267": "Diğer Maddi Olmayan Duran Varlıklar",
    "268": "Birikmiş Amortismanlar (-)",
    "269": "Verilen Avanslar",

    # 27 - ÖZEL TÜKENMEYE TABİ VARLIKLAR
    "271": "Arama Giderleri",
    "272": "Hazırlık ve Geliştirme Giderleri",
    "277": "Diğer Özel Tükenmeye Tabi Varlıklar",
    "278": "Birikmiş Tükenme Payları (-)",
    "279": "Verilen Avanslar",

    # 28 - GELECEK YILLARA AİT GİDERLER VE GELİR TAHAKKUKLARI
    "280": "Gelecek Yıllara Ait Giderler",
    "281": "Gelir Tahakkukları",

    # 29 - DİĞER DURAN VARLIKLAR
    "291": "Gelecek Yıllarda İndirilecek KDV",
    "292": "Diğer KDV",
    "293": "Gelecek Yıllar İhtiyacı Stoklar",
    "294": "Elden Çıkarılacak Stoklar ve Maddi Duran Varlıklar",
    "295": "Peşin Ödenen Vergiler ve Fonlar",
    "297": "Diğer Çeşitli Duran Varlıklar",
    "298": "Stok Değer Düşüklüğü Karşılığı (-)",
    "299": "Birikmiş Amortismanlar (-)",

    # 3 - KISA VADELİ YABANCI KAYNAKLAR
    # 30 - MALİ BORÇLAR
    "300": "Banka Kredileri",
    "301": "Finansal Kiralama İşlemlerinden Borçlar",
    "302": "Ertelenmiş Finansal Kiralama Borçlanma Maliyetleri (-)",
    "303": "Uzun Vadeli Kredilerin Anapara Taksitleri ve Faizleri",
    "304": "Tahvil Anapara Borç, Taksit ve Faizleri",
    "305": "Çıkarılmış Bonolar ve Senetler",
    "306": "Çıkarılmış Diğer Menkul Kıymetler",
    "308": "Menkul Kıymetler İhraç Farkları (-)",
    "309": "Diğer Mali Borçlar",

    # 32 - TİCARİ BORÇLAR
    "320": "Satıcılar",
    "321": "Borç Senetleri",
    "322": "Borç Senetleri Reeskontu (-)",
    "326": "Alınan Depozito ve Teminatlar",
    "329": "Diğer Ticari Borçlar",

    # 33 - DİĞER BORÇLAR
    "331": "Ortaklara Borçlar",
    "332": "İştiraklere Borçlar",
    "333": "Bağlı Ortaklıklara Borçlar",
    "335": "Personele Borçlar",
    "336": "Diğer Çeşitli Borçlar",
    "337": "Diğer Borç Senetleri Reeskontu (-)",

    # 34 - ALINAN AVANSLAR
    "340": "Alınan Sipariş Avansları",
    "349": "Alınan Diğer Avanslar",

    # 35 - YILLARA YAYGIN İNŞAAT VE ONARIM HAKEDIŞLERI
    "350": "Yıllara Yaygın İnşaat ve Onarım Hakedişleri",
    "358": "Yıllara Yaygın İnşaat Enflasyon Düzeltme",

    # 36 - ÖDENECEK VERGİ VE DİĞER YÜKÜMLÜLÜKLER
    "360": "Ödenecek Vergi ve Fonlar",
    "361": "Ödenecek Sosyal Güvenlik Kesintileri",
    "368": "Vadesi Geçmiş, Ertelenmiş veya Taksitlendirilmiş Vergi ve Yükümlülükler",
    "369": "Ödenecek Diğer Yükümlülükler",

    # 37 - BORÇ VE GİDER KARŞILIKLARI
    "370": "Dönem Karı Vergi ve Diğer Yasal Yükümlülük Karşılıkları",
    "371": "Dönem Karının Peşin Ödenen Vergi ve Diğer Yükümlülükleri (-)",
    "372": "Kıdem Tazminatı Karşılığı",
    "373": "Maliyet Giderleri Karşılığı",
    "379": "Diğer Borç ve Gider Karşılıkları",

    # 38 - GELECEK AYLARA AİT GELİRLER VE GİDER TAHAKKUKLARI
    "380": "Gelecek Aylara Ait Gelirler",
    "381": "Gider Tahakkukları",

    # 39 - DİĞER KISA VADELİ YABANCI KAYNAKLAR
    "391": "Hesaplanan KDV",
    "392": "Diğer KDV",
    "393": "Merkez ve Şubeler Cari Hesabı",
    "397": "Sayım ve Tesellüm Fazlaları",
    "399": "Diğer Çeşitli Yabancı Kaynaklar",

    # 4 - UZUN VADELİ YABANCI KAYNAKLAR
    # 40 - MALİ BORÇLAR
    "400": "Banka Kredileri",
    "401": "Finansal Kiralama İşlemlerinden Borçlar",
    "402": "Ertelenmiş Finansal Kiralama Borçlanma Maliyetleri (-)",
    "405": "Çıkarılmış Tahviller",
    "407": "Çıkarılmış Diğer Menkul Kıymetler",
    "408": "Menkul Kıymetler İhraç Farkı (-)",
    "409": "Diğer Mali Borçlar",

    # 42 - TİCARİ BORÇLAR
    "420": "Satıcılar",
    "421": "Borç Senetleri",
    "422": "Borç Senetleri Reeskontu (-)",
    "426": "Alınan Depozito ve Teminatlar",
    "429": "Diğer Ticari Borçlar",

    # 43 - DİĞER BORÇLAR
    "431": "Ortaklara Borçlar",
    "432": "İştiraklere Borçlar",
    "433": "Bağlı Ortaklıklara Borçlar",
    "436": "Diğer Çeşitli Borçlar",
    "437": "Diğer Borç Senetleri Reeskontu (-)",
    "438": "Kamuya Olan Ertelenmiş veya Taksitlendirilmiş Borçlar",

    # 44 - ALINAN AVANSLAR
    "440": "Alınan Sipariş Avansları",
    "449": "Alınan Diğer Avanslar",

    # 47 - BORÇ VE GİDER KARŞILIKLARI
    "472": "Kıdem Tazminatı Karşılığı",
    "479": "Diğer Borç ve Gider Karşılıkları",

    # 48 - GELECEK YILLARA AIT GELIRLER VE GİDER TAHAKKUKLARI
    "480": "Gelecek Yıllara Ait Gelirler",
    "481": "Gider Tahakkukları",

    # 49 - DİĞER UZUN VADELİ YABANCI KAYNAKLAR
    "492": "Gelecek Yıllara Ertelenen veya Terkin Edilecek KDV",
    "493": "Tesise Katılma Payları",
    "499": "Diğer Çeşitli Uzun Vadeli Yabancı Kaynaklar",

    # 5 - ÖZ KAYNAKLAR
    # 50 - ÖDENMİŞ SERMAYE
    "500": "Sermaye",
    "501": "Ödenmemiş Sermaye (-)",
    "502": "Sermaye Düzeltmesi Olumlu Farkları",
    "503": "Sermaye Düzeltmesi Olumsuz Farklar (-)",

    # 52 - SERMAYE YEDEKLERİ
    "520": "Hisse Senedi İhraç Primleri",
    "521": "Hisse Senedi İptal Karları",
    "522": "Maddi Duran Varlık Yeniden Değerleme Artışları",
    "523": "İştirakler Yeniden Değerleme Artışları",
    "524": "Maliyet Artışları Fonu",
    "529": "Diğer Sermaye Yedekleri",

    # 54 - KAR YEDEKLERİ
    "540": "Yasal Yedekler",
    "541": "Statü Yedekleri",
    "542": "Olağanüstü Yedekler",
    "548": "Diğer Kar Yedekleri",
    "549": "Özel Fonlar",

    # 57 - GEÇMİŞ YILLAR KARLARI
    "570": "Geçmiş Yıllar Karları",

    # 58 - GEÇMİŞ YILLAR ZARARLARI
    "580": "Geçmiş Yıllar Zararları (-)",

    # 59 - DÖNEM NET KARI (ZARARI)
    "590": "Dönem Net Karı",
    "591": "Dönem Net Zararı (-)",

    # 6 - GELİR TABLOSU HESAPLARI
    # 60 - BRÜT SATIŞLAR
    "600": "Yurtiçi Satışlar",
    "601": "Yurtdışı Satışlar",
    "602": "Diğer Gelirler",

    # 61 - SATIŞ İNDİRİMLERİ (-)
    "610": "Satıştan İadeler (-)",
    "611": "Satış İskontoları (-)",
    "612": "Diğer İndirimler (-)",

    # 62 - SATIŞLARIN MALİYETİ (-)
    "620": "Satılan Mamuller Maliyeti (-)",
    "621": "Satılan Ticari Mallar Maliyeti (-)",
    "622": "Satılan Hizmet Maliyeti (-)",
    "623": "Diğer Satışların Maliyeti (-)",

    # 63 - FAALİYET GİDERLERİ (-)
    "630": "Araştırma ve Geliştirme Giderleri (-)",
    "631": "Pazarlama, Satış ve Dağıtım Giderleri (-)",
    "632": "Genel Yönetim Giderleri (-)",

    # 64 - DİĞ. FAALİY. OLAĞAN GELİR VE KAR
    "640": "İştiraklerden Temettü Gelirleri",
    "641": "Bağlı Ortaklıklardan Temettü Gelirleri",
    "642": "Faiz Gelirleri",
    "643": "Komisyon Gelirleri",
    "644": "Konusu Kalmayan Karşılıklar",
    "645": "Menkul Kıymet Satış Karları",
    "646": "Kambiyo Karları",
    "647": "Reeskont Faiz Gelirleri",
    "648": "Enflasyon Düzeltmesi Karları",
    "649": "Diğer Olağan Gelir ve Karlar",

    # 65 - DİĞ. FAAL. OLAĞ. GİD VE ZARAR (-)
    "653": "Komisyon Giderleri (-)",
    "654": "Karşılık Giderleri (-)",
    "655": "Menkul Kıymet Satış Zararları (-)",
    "656": "Kambiyo Zararları (-)",
    "657": "Reeskont Faiz Giderleri (-)",
    "658": "Enflasyon Düzeltmesi Zararları (-)",
    "659": "Diğer Olağan Gider ve Zararlar (-)",

    # 66 - FİNANSMAN GİDERLERİ (-)
    "660": "Kısa Vadeli Borçlanma Giderleri (-)",
    "661": "Uzun Vadeli Borçlanma Giderleri (-)",

    # 67 - OLAĞAN DIŞI GELİR VE KARLAR
    "671": "Önceki Dönem Gelir ve Karları",
    "679": "Diğer Olağandışı Gelir ve Karlar",

    # 68 - OLAĞAN DIŞI GİDER VE ZARARLAR (-)
    "680": "Çalışmayan Kısım Gider ve Zararları (-)",
    "681": "Önceki Dönem Gider ve Zararları (-)",
    "689": "Diğer Olağandışı Gider ve Zararlar (-)",

    # 69 - DÖNEM NET KAR VEYA ZARARI
    "690": "Dönem Karı veya Zararı",
    "691": "Dönem Karı Vergi ve Diğer Yasal Yükümlülük Karşılıkları (-)",
    "692": "Dönem Net Karı veya Zararı",

    # 7 - MALİYET HESAPLARI (7/A SEÇENEĞİ)
    # 70 - MALİYET MUHASEBESİ BAĞLANTI HESAPLARI
    "700": "Maliyet Muhasebesi Bağlantı Hesapları",
    "701": "Maliyet Muhasebesi Yansıtma Hesabı",

    # 71 - DİREKT İLK MADDE VE MALZEME GİDERLERİ
    "710": "Direkt İlk Madde ve Malzeme Giderleri",
    "711": "Direkt İlk Madde ve Malzeme Yansıtma Hesabı",
    "712": "Direkt İlk Madde ve Malzeme Fiyat Farkı",
    "713": "Direkt İlk Madde ve Malzeme Miktar Farkı",

    # 72 - DİREKT İŞÇİLİK GİDERLERİ
    "720": "Direkt İşçilik Giderleri",
    "721": "Direkt İşçilik Giderleri Yansıtma Hesabı",
    "722": "Direkt İşçilik Ücret Farkları",
    "723": "Direkt İşçilik Süre (Zaman) Farkları",

    # 73 - GENEL ÜRETİM GİDERLERİ
    "730": "Genel Üretim Giderleri",
    "731": "Genel Üretim Giderleri Yansıtma Hesabı",
    "732": "Genel Üretim Giderleri Bütçe Farkları",
    "733": "Genel Üretim Giderleri Verimlilik Farkları",
    "734": "Genel Üretim Giderleri Kapasite Farkları",

    # 74 - HİZMET ÜRETİM MALİYETİ
    "740": "Hizmet Üretim Maliyeti",
    "741": "Hizmet Üretim Maliyeti Yansıtma Hesabı",
    "742": "Hizmet Üretim Maliyeti Fark Hesapları",

    # 75 - ARAŞTIRMA VE GELİŞTİRME GİDERLERİ
    "750": "Araştırma ve Geliştirme Giderleri",
    "751": "Ar-Ge Giderleri Yansıtma Hesabı",
    "752": "Ar-Ge Gider Farkları",

    # 76 - PAZARLAMA, SATIŞ VE DAĞITIM GİDERLERİ
    "760": "Pazarlama, Satış ve Dağıtım Giderleri",
    "761": "Pazarlama, Satış ve Dağıtım Giderleri Yansıtma Hesabı",
    "762": "Pazarlama, Satış ve Dağıtım Giderleri Fark Hesabı",

    # 77 - GENEL YÖNETİM GİDERLERİ
    "770": "Genel Yönetim Giderleri",
    "771": "Genel Yönetim Giderleri Yansıtma Hesabı",
    "772": "Genel Yönetim Gider Farkları Hesabı",

    # 78 - FİNANSMAN GİDERLERİ
    "780": "Finansman Giderleri",
    "781": "Finansman Giderleri Yansıtma Hesabı",
    "782": "Finansman Giderleri Fark Hesabı",

    # 7 - MALİYET HESAPLARI (7/B SEÇENEĞİ)
    "790": "İlk Madde ve Malzeme Giderleri",
    "791": "İşçi Ücret ve Giderleri",
    "792": "Memur Ücret ve Giderleri",
    "793": "Dışarıdan Sağlanan Fayda ve Hizmetler",
    "794": "Çeşitli Giderler",
    "795": "Vergi, Resim ve Harçlar",
    "796": "Amortismanlar ve Tükenme Payları",
    "797": "Finansman Giderleri",
    "798": "Gider Çeşitleri Yansıtma Hesabı",
    "799": "Üretim Maliyet Hesabı",

    # 8 - YÖNETİM MUHASEBESİ HESAPLARI
    # Serbest kullanılır. (Kullanıcı tanımlı)

    # 9 - NAZIM HESAPLAR
    # Serbest kullanılır. (Kullanıcı tanımlı)
    # 0 - SERBEST HESAPLAR (isteğe bağlı hesaplar tanımlanabilir)
    }
    return hesap_adi_map.get(kod[:3], "Bilinmeyen Hesap")

def hesap_grubu_getir(kod):
    kod = str(kod)
    # — Alt gruplar (2 haneli) —
    if kod.startswith("10"):
        return "10 - Hazır Değerler"
    elif kod.startswith("11"):
        return "11 - Menkul Kıymetler"
    elif kod.startswith("12"):
        return "12 - Ticari Alacaklar"
    elif kod.startswith("13"):
        return "13 - Diğer Alacaklar"
    elif kod.startswith("15"):
        return "15 - Stoklar"
    elif kod.startswith("17"):
        return "17 - Yıllara Yaygın İnşaat ve Onarım Maliyetleri"
    elif kod.startswith("18"):
        return "18 - Gelecek Aylara Ait Giderler ve Gelir Tahakkukları"
    elif kod.startswith("19"):
        return "19 - Diğer Dönen Varlıklar"

    elif kod.startswith("22"):
        return "22 - Ticari Alacaklar"
    elif kod.startswith("23"):
        return "23 - Diğer Alacaklar"
    elif kod.startswith("24"):
        return "24 - Mali Duran Varlıklar"
    elif kod.startswith("25"):
        return "25 - Maddi Duran Varlıklar"
    elif kod.startswith("26"):
        return "26 - Maddi Olmayan Duran Varlıklar"
    elif kod.startswith("27"):
        return "27 - Özel Tükenmeye Tabi Varlıklar"
    elif kod.startswith("28"):
        return "28 - Gelecek Yıllara Ait Giderler ve Gelir Tahakkukları"
    elif kod.startswith("29"):
        return "29 - Diğer Duran Varlıklar"

    elif kod.startswith("30"):
        return "30 - Mali Borçlar"
    elif kod.startswith("32"):
        return "32 - Ticari Borçlar"
    elif kod.startswith("33"):
        return "33 - Diğer Borçlar"
    elif kod.startswith("34"):
        return "34 - Alınan Avanslar"
    elif kod.startswith("35"):
        return "35 - Yıllara Yaygın İnşaat ve Onarım Hakedişleri"
    elif kod.startswith("36"):
        return "36 - Ödenecek Vergi ve Diğer Yükümlülükler"
    elif kod.startswith("37"):
        return "37 - Borç ve Gider Karşılıkları"
    elif kod.startswith("38"):
        return "38 - Gelecek Aylara Ait Gelirler ve Gider Tahakkukları"
    elif kod.startswith("39"):
        return "39 - Diğer Kısa Vadeli Yabancı Kaynaklar"

    elif kod.startswith("40"):
        return "40 - Mali Borçlar"
    elif kod.startswith("42"):
        return "42 - Ticari Borçlar"
    elif kod.startswith("43"):
        return "43 - Diğer Borçlar"
    elif kod.startswith("44"):
        return "44 - Alınan Avanslar"
    elif kod.startswith("47"):
        return "47 - Borç ve Gider Karşılıkları"
    elif kod.startswith("48"):
        return "48 - Gelecek Yıllara Ait Gelir ve Gider Tahakkukları"
    elif kod.startswith("49"):
        return "49 - Diğer Uzun Vadeli Yabancı Kaynaklar"

    elif kod.startswith("50"):
        return "50 - Ödenmiş Sermaye"
    elif kod.startswith("52"):
        return "52 - Sermaye Yedekleri"
    elif kod.startswith("54"):
        return "54 - Kar Yedekleri"
    elif kod.startswith("57"):
        return "57 - Geçmiş Yıllar Karları"
    elif kod.startswith("58"):
        return "58 - Geçmiş Yıllar Zararları"
    elif kod.startswith("59"):
        return "59 - Dönem Net Kar/Zarar"

    elif kod.startswith("60"):
        return "60 - Brüt Satışlar"
    elif kod.startswith("61"):
        return "61 - Satış İndirimleri"
    elif kod.startswith("62"):
        return "62 - Satışların Maliyeti"
    elif kod.startswith("63"):
        return "63 - Faaliyet Giderleri"
    elif kod.startswith("64"):
        return "64 - Olağan Gelir ve Karlar"
    elif kod.startswith("65"):
        return "65 - Olağan Gider ve Zararlar"
    elif kod.startswith("66"):
        return "66 - Finansman Giderleri"
    elif kod.startswith("67"):
        return "67 - Olağandışı Gelir ve Karlar"
    elif kod.startswith("68"):
        return "68 - Olağandışı Gider ve Zararlar"
    elif kod.startswith("69"):
        return "69 - Dönem Net Kar veya Zararı"

    elif kod.startswith("70"):
        return "70 - Maliyet Muhasebesi Bağlantı Hesapları"
    elif kod.startswith("71"):
        return "71 - Direkt İlk Madde ve Malzeme Giderleri"
    elif kod.startswith("72"):
        return "72 - Direkt İşçilik Giderleri"
    elif kod.startswith("73"):
        return "73 - Genel Üretim Giderleri"
    elif kod.startswith("74"):
        return "74 - Hizmet Üretim Maliyeti"
    elif kod.startswith("75"):
        return "75 - Araştırma ve Geliştirme Giderleri"
    elif kod.startswith("76"):
        return "76 - Pazarlama, Satış ve Dağıtım Giderleri"
    elif kod.startswith("77"):
        return "77 - Genel Yönetim Giderleri"
    elif kod.startswith("78"):
        return "78 - Finansman Giderleri"
    elif kod.startswith("79"):
        return "79 - Gider Çeşitleri"

    # — Ana gruplar (1 haneli) —
    elif kod.startswith("1"):
        return "1 - DÖNEN VARLIKLAR"
    elif kod.startswith("2"):
        return "2 - DURAN VARLIKLAR"
    elif kod.startswith("3"):
        return "3 - KISA VADELİ YABANCI KAYNAKLAR"
    elif kod.startswith("4"):
        return "4 - UZUN VADELİ YABANCI KAYNAKLAR"
    elif kod.startswith("5"):
        return "5 - ÖZ KAYNAKLAR"
    elif kod.startswith("6"):
        return "6 - GELİR TABLOSU HESAPLARI"
    elif kod.startswith("7"):
        return "7 - MALİYET HESAPLARI"
    elif kod.startswith("8"):
        return "8 - YÖNETİM MUHASEBESİ HESAPLARI"
    elif kod.startswith("9"):
        return "9 - NAZIM HESAPLAR"

    # — Diğer —
    else:
        return "0 - DİĞER"


def gruplu_mizan_olustur(mizan_listesi, hesap_grubu_getir):
    """
    1) İlk başta "ana grup" ve "alt grup" bazında topluyoruz.
    2) Ana grup (1 hane, örn. "1 - DÖNEN VARLIKLAR") toplamını ekliyoruz.
    3) Alt grup (2 hane, örn. "10 - Hazır Değerler") toplamını ekliyoruz.
    4) O alt grubun içindeki TAMLAMAMLANMAMIŞ 3 haneli hesap satırlarını
       (kodunda nokta olmayan = “100”, “101”, “102” vb.) ekliyoruz.
    5) “kod” içinde nokta varsa (örn. “100.01” veya “100.01.001”), bunları EKLEMEYİP ATLAMIŞ oluyoruz.
    """
    ana_gruplar = defaultdict(lambda: defaultdict(list))

    # Ham mizan satırlarını “ana grup → alt grup” altında biriktiriyoruz
    for row in mizan_listesi:
        kod = row["hesap_kodu"]

        # 1 haneli başlığı bul (örn. kod="100" → kod[:1]="1" → "1 - DÖNEN VARLIKLAR")
        ana_adi = hesap_grubu_getir(kod[:1])
        # 2/3 haneli alt başlığı bul (örn. kod="100" → kod="100" → "100" map’te yoksa “Bilinmeyen”,
        # ama 2 haneli grup kodu için kod[:2]="10" diyerek “10 - Hazır Değerler” bulunur)
        alt_adi = hesap_grubu_getir(kod)

        ana_gruplar[ana_adi][alt_adi].append(row)

    yeni_mizan = []

    # Her bir ana grup (örn. “1 - DÖNEN VARLIKLAR”) üzerinde gezin
    for ana_adi, alt_dict in ana_gruplar.items():
        # --- ANA GRUP TOPLAMLARINI HESAPLA ---
        ana_borc   = sum(r["borc"]   for alt in alt_dict.values() for r in alt)
        ana_alacak = sum(r["alacak"] for alt in alt_dict.values() for r in alt)
        ana_borcb   = max(ana_borc   - ana_alacak, Decimal("0.00"))
        ana_alackbar= max(ana_alacak - ana_borc,   Decimal("0.00"))

        if ana_adi.split(" ")[0].startswith(("1", "2")):
            ana_net = ana_borcb - ana_alackbar
        else:
            ana_net = ana_alackbar - ana_borcb

        # “1” gibi kodu, ad kısmı “1 - DÖNEN VARLIKLAR” olan satırı ekle
        yeni_mizan.append({
            "hesap_kodu":       ana_adi.split(" ")[0],
            "hesap_adi":        ana_adi,
            "borc":             ana_borc.quantize(Decimal("0.01")),
            "alacak":           ana_alacak.quantize(Decimal("0.01")),
            "borc_bakiyesi":    ana_borcb.quantize(Decimal("0.01")),
            "alacak_bakiyesi":  ana_alackbar.quantize(Decimal("0.01")),
            "net_bakiye":       ana_net.quantize(Decimal("0.01")),
        })

        # --- ALT GRUPLARIN ÜZERİNDE DÖN ---
        for alt_adi, hesaplar in alt_dict.items():
            # Alt grubun toplam borç / alacak bakiyelerini hesapla
            alt_borc   = sum(r["borc"]   for r in hesaplar)
            alt_alacak = sum(r["alacak"] for r in hesaplar)
            alt_borcb   = max(alt_borc   - alt_alacak, Decimal("0.00"))
            alt_alackbar= max(alt_alacak - alt_borc,   Decimal("0.00"))

            if alt_adi.split(" ")[0].startswith(("1", "2")):
                alt_net = alt_borcb - alt_alackbar
            else:
                alt_net = alt_alackbar - alt_borcb

            # Örneğin: “10 - Hazır Değerler” satırı
            yeni_mizan.append({
                "hesap_kodu":       alt_adi.split(" ")[0],
                "hesap_adi":        alt_adi,
                "borc":             alt_borc.quantize(Decimal("0.01")),
                "alacak":           alt_alacak.quantize(Decimal("0.01")),
                "borc_bakiyesi":    alt_borcb.quantize(Decimal("0.01")),
                "alacak_bakiyesi":  alt_alackbar.quantize(Decimal("0.01")),
                "net_bakiye":       alt_net.quantize(Decimal("0.01")),
            })

            # --- 3 HANELİ “nokta içermeyen” hesap satırlarını ekle ---
            for r in hesaplar:
                if "." not in r["hesap_kodu"]:
                    yeni_mizan.append(r)

    return yeni_mizan