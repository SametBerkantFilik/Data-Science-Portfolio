import csv, os
from win32com.client import Dispatch

def export_mizan_csv(mizan, yol):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Hesap Kodu", "Hesap Adı", "Borç", "Alacak", "Borç Bakiyesi", "Alacak Bakiyesi"])
        for s in mizan:
            w.writerow([s["hesap_kodu"], s["hesap_adi"], s["borc"], s["alacak"], s["borc_bakiyesi"], s["alacak_bakiyesi"]])

def export_gelir_csv(rapor, yol):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Kalem", "Tutar"])
        for s in rapor:
            w.writerow([s["kalem"], s["tutar"]])

def export_bilanco_csv(bilanco, yol):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Taraf", "Hesap Kodu", "Tutar"])
        for k, v in bilanco["aktifler"].items():
            w.writerow(["Aktif", k, v])
        for k, v in bilanco["pasifler"].items():
            w.writerow(["Pasif", k, v])
        w.writerow(["Toplam Aktif", "", bilanco["aktif_toplam"]])
        w.writerow(["Toplam Pasif", "", bilanco["pasif_toplam"]])
        w.writerow(["Denge", "", bilanco["denge"]])

def export_to_idea_csv(csv_yolu, dosya_adi):
    idea = Dispatch("Idea.IdeaClient")
    task = idea.GetImportTask("ImportDelimitedTextFile")
    task.InputFileName = os.path.abspath(csv_yolu)
    task.OutputFileName = dosya_adi
    task.HasFieldNames = 1
    task.Delimiter = ";"
    task.PerformTask()
