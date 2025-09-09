import xml.etree.ElementTree as ET

def parse_e_defter(yol):
    tree = ET.parse(yol)
    root = tree.getroot()
    ns = {'n': root.tag.split('}')[0].strip('{')}
    veri = []

    for satir in root.findall(".//n:Journal/n:JournalLine", ns):
        hesap_kodu = satir.findtext("n:Account/n:ID", default="", namespaces=ns)
        yön = satir.findtext("n:DebitCreditCode", default="", namespaces=ns)
        tutar = float(satir.findtext("n:Amount", default="0", namespaces=ns).replace(",", "."))
        açıklama = satir.findtext("n:Explanation", default="", namespaces=ns)
        tarih = satir.findtext("n:PostingDate", default="", namespaces=ns)

        veri.append({
            "hesap_kodu": hesap_kodu.strip(),
            "yön": yön.strip(),
            "tutar": tutar,
            "açıklama": açıklama.strip(),
            "tarih": tarih.strip()
        })

    return veri
