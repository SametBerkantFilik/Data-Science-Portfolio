import tempfile
import pandas as pd
from core.idea_importer import import_xml_to_idea

def export_for_idea_xml(veriler, dosya_yolu):
    if not isinstance(veriler, list) or not all(isinstance(row, dict) for row in veriler):
        raise ValueError("Veri listesi hatalı. Liste içinde sözlükler bekleniyor.")

    try:
        df = pd.DataFrame(veriler)
        df.to_xml(dosya_yolu, index=False, encoding="utf-8")
        print(f"✅ XML dosyası oluşturuldu: {dosya_yolu}")
    except Exception as e:
        raise Exception(f"XML export hatası: {e}")



def export_bilanco_for_idea_xml(aktifler, pasifler, dosya_yolu):
    try:
        max_len = max(len(aktifler), len(pasifler))
        rows = []

        for i in range(max_len):
            aktif = aktifler[i] if i < len(aktifler) else {"kod": "", "ad": "", "tutar": ""}
            pasif = pasifler[i] if i < len(pasifler) else {"kod": "", "ad": "", "tutar": ""}
            rows.append({
                "AKTIFLER_KODU": aktif.get("kod", ""),
                "AKTIFLER_HESAP_ADI": aktif.get("ad", ""),
                "AKTIFLER_TUTAR": aktif.get("tutar", ""),
                "PASIFLER_KODU": pasif.get("kod", ""),
                "PASIFLER_HESAP_ADI": pasif.get("ad", ""),
                "PASIFLER_TUTAR": pasif.get("tutar", "")
            })

        df = pd.DataFrame(rows)
        df.to_xml(dosya_yolu, index=False, encoding="utf-8")
        print(f"✅ Bilanço XML oluşturuldu: {dosya_yolu}")
    except Exception as e:
        raise Exception(f"XML bilanço export hatası: {e}")

def export_ve_aktar(mizan, gelir, aktifler, pasifler, ozet, oranlar=None, kayitlar=None):
    try:
        with tempfile.TemporaryDirectory() as tmp:
            mizan_yolu = f"{tmp}/mizan.xml"
            gelir_yolu = f"{tmp}/gelir.xml"
            bilanco_yolu = f"{tmp}/bilanco.xml"
            ozet_yolu = f"{tmp}/ozet.xml"

            export_for_idea_xml(mizan, mizan_yolu)
            export_for_idea_xml(gelir, gelir_yolu)
            export_bilanco_for_idea_xml(aktifler, pasifler, bilanco_yolu)
            export_for_idea_xml([ozet], ozet_yolu)

            import_xml_to_idea(mizan_yolu, "Mizan")
            import_xml_to_idea(gelir_yolu, "GelirTablosu")
            import_xml_to_idea(bilanco_yolu, "Bilanco")
            import_xml_to_idea(ozet_yolu, "Ozet")

            if oranlar:
                # Likidite
                likidite_yolu = f"{tmp}/likidite.xml"
                likidite_list = [
                    {"oran": k.replace(" ", "_").lower(), "deger": v}
                    for k, v in oranlar.likidite_oranlari().items()
                ]
                export_for_idea_xml(likidite_list, likidite_yolu)
                import_xml_to_idea(likidite_yolu, "LikiditeOranlari")

                # Mali
                mali_yolu = f"{tmp}/mali.xml"
                mali_list = [
                    {"oran": k.replace(" ", "_").lower(), "deger": v}
                    for k, v in oranlar.mali_oranlar().items()
                ]
                export_for_idea_xml(mali_list, mali_yolu)
                import_xml_to_idea(mali_yolu, "MaliOranlar")

                # Devir
                devir_yolu = f"{tmp}/devir.xml"
                devir_list = [
                    {"oran": k.replace(" ", "_").lower(), "deger": v}
                    for k, v in oranlar.devir_hizlari().items()
                ]
                export_for_idea_xml(devir_list, devir_yolu)
                import_xml_to_idea(devir_yolu, "DevirHizlari")

                # Karlılık
                karlilik_yolu = f"{tmp}/karlilik.xml"
                karlilik_list = [
                    {"oran": k.replace(" ", "_").lower(), "deger": v}
                    for k, v in oranlar.karlilik_oranlari().items()
                ]
                export_for_idea_xml(karlilik_list, karlilik_yolu)
                import_xml_to_idea(karlilik_yolu, "KarlilikOranlari")
            # --- e-Defter kayıtları (senin fonksiyon) ---
            if kayitlar is not None:
                kayitlar_yolu = f"{tmp}/kayitlar.xml"
                export_e_defter_kayitlari(kayitlar, kayitlar_yolu)
                import_xml_to_idea(kayitlar_yolu, "Kayitlar")

    except Exception as e:
        raise Exception(f"IDEA'ya aktarım sırasında hata: {e}")

def export_e_defter_kayitlari(veriler, dosya_yolu):
    import pandas as pd

    try:
        df = pd.DataFrame(veriler)

        # Kolon sırasını garanti altına alalım
        kolonlar = [
            "yevmiye_no", "genel_aciklama", "line_number",
            "hesap_kodu", "hesap_adi", "yardimci_hesap", "yardimci_hesap_adi",
            "tutar", "yön", "tarih", "belge_no", "açıklama"
        ]
        df = df[kolonlar]

        df.to_xml(dosya_yolu, index=False, encoding="utf-8")
        print(f"✅ E-Defter kayıtları XML dosyasına aktarıldı: {dosya_yolu}")
    except Exception as e:
        raise Exception(f"E-Defter kayıtları export hatası: {e}")

