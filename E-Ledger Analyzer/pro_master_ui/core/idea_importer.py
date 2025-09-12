import os
import win32com.client as win32

def import_xml_to_idea(xml_yolu, veritabani_adi):
    """
    Verilen XML dosyasını doğrudan IDEA'ya .IMD veritabanı olarak aktarır.
    """
    try:
        if not os.path.exists(xml_yolu):
            print(f"⛔ Dosya bulunamadı: {xml_yolu}")
            return

        idea = win32.Dispatch("Idea.IdeaClient")
        task = idea.GetImportTask("ImportXML")
        task.InputFileName = xml_yolu
        task.OutputFileName = veritabani_adi

        # Eğer varsa eski veritabanını sil
        project_folder = idea.WorkingDirectory
        imd_yolu = os.path.join(project_folder, f"{veritabani_adi}.IMD")
        if os.path.exists(imd_yolu):
            os.remove(imd_yolu)

        task.PerformTask()
        idea.OpenDatabase(imd_yolu)  # ⬅️ Bu satır veritabanını IDEA'da otomatik açar
        print(f"✅ IDEA'ya aktarıldı: {veritabani_adi}.IMD")

    except Exception as e:
        print(f"⚠️ XML'den IDEA'ya aktarımda hata: {e}")