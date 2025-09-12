import xml.etree.ElementTree as ET

NAMESPACE = {'cor': 'http://www.xbrl.org/int/gl/cor/2006-10-25'}

def parse_e_defter(xml_yolu):
    try:
        tree = ET.parse(xml_yolu)
        root = tree.getroot()
        veriler = []

        for header in root.findall(".//cor:entryHeader", NAMESPACE):
            yevmiye_no = header.findtext("cor:entryNumber", default="", namespaces=NAMESPACE)
            genel_aciklama = header.findtext("cor:entryComment", default="", namespaces=NAMESPACE)

            for entry in header.findall("cor:entryDetail", NAMESPACE):
                hesap_kodu = entry.findtext(".//cor:accountMainID", default="", namespaces=NAMESPACE)
                hesap_adi = entry.findtext(".//cor:accountMainDescription", default="", namespaces=NAMESPACE)
                yardimci_hesap = entry.findtext(".//cor:accountSubID", default="", namespaces=NAMESPACE)
                yardimci_hesap_adi = entry.findtext(".//cor:accountSubDescription", default="", namespaces=NAMESPACE)
                tutar = entry.findtext("cor:amount", default="0", namespaces=NAMESPACE)
                para_birimi = entry.attrib.get("unitRef", "try").upper()
                yön = entry.findtext("cor:debitCreditCode", default="", namespaces=NAMESPACE)
                tarih = entry.findtext("cor:postingDate", default="", namespaces=NAMESPACE)
                belge_no = entry.findtext("cor:documentReference", default="", namespaces=NAMESPACE)
                belge_tarihi = entry.findtext("cor:documentDate", default="", namespaces=NAMESPACE)
                belge_tipi = entry.findtext("cor:documentType", default="", namespaces=NAMESPACE)
                açıklama = entry.findtext("cor:detailComment", default="", namespaces=NAMESPACE)
                line_number = entry.findtext("cor:lineNumber", default="", namespaces=NAMESPACE)
                creationDate = entry.findtext("cor:creationDate", default="", namespaces=NAMESPACE)

                veri = {
                    "yevmiye_no": yevmiye_no.strip(),
                    "genel_aciklama": genel_aciklama.strip(),
                    "line_number": line_number.strip(),
                    "hesap_kodu": hesap_kodu.strip(),
                    "hesap_adi": hesap_adi.strip() if hesap_adi else "",
                    "yardimci_hesap": yardimci_hesap.strip() if yardimci_hesap else "",
                    "yardimci_hesap_adi": yardimci_hesap_adi.strip() if yardimci_hesap_adi else "",
                    "tutar": float(tutar.replace(",", ".")),
                    "yön": "B" if yön.strip().upper().startswith("D") else "A",
                    "tarih": tarih.strip(),
                    "belge_no": belge_no.strip(),
                    "belge_tarihi": belge_tarihi.strip(),
                    "belge_tipi": belge_tipi.strip(),
                    "para_birimi": para_birimi,
                    "açıklama": açıklama.strip(),
                    "creationDate": creationDate.strip()
                }

                veriler.append(veri)

        return veriler

    except Exception as e:
        raise Exception(f"XML dosyası okunurken hata oluştu: {e}")
