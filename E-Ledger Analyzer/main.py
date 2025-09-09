import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

from parser import parse_e_defter
from hesaplama import mizan_uret, gelir_tablosu_hesapla_detayli, bilanco_hesapla_detayli
from exporter import export_mizan_csv, export_gelir_csv, export_bilanco_csv, export_to_idea_csv

class EDefterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("E-Defter Analiz Aracı")
        self.root.geometry("700x500")
        self.veriler = []

        tk.Button(root, text="📂 XML Dosyası Seç", command=self.xml_sec).pack(pady=10)
        tk.Button(root, text="✅ Tabloları Hesapla ve IDEA’ya Aktar", command=self.isle).pack(pady=10)
        self.cikti = scrolledtext.ScrolledText(root, width=100, height=20)
        self.cikti.pack()

    def xml_sec(self):
        dosya = filedialog.askopenfilename(filetypes=[("XML Dosyası", "*.xml")])
        if not dosya:
            return
        try:
            self.veriler = parse_e_defter(dosya)
            messagebox.showinfo("Başarılı", f"{len(self.veriler)} satır yüklendi.")
        except Exception as e:
            messagebox.showerror("Hata", str(e))

    def isle(self):
        if not self.veriler:
            messagebox.showwarning("Uyarı", "Lütfen önce XML dosyası seçin.")
            return

        try:
            mizan = mizan_uret(self.veriler)
            gelir = gelir_tablosu_hesapla_detayli(self.veriler)
            bilanco = bilanco_hesapla_detayli(self.veriler)

            export_mizan_csv(mizan, "mizan.csv")
            export_gelir_csv(gelir, "gelir.csv")
            export_bilanco_csv(bilanco, "bilanco.csv")

            export_to_idea_csv("mizan.csv", "mizan")
            export_to_idea_csv("gelir.csv", "gelir_tablosu")
            export_to_idea_csv("bilanco.csv", "bilanco")

            self.cikti.insert(tk.END, "✅ Tüm tablolar hesaplandı ve IDEA’ya aktarıldı.\n")

        except Exception as e:
            messagebox.showerror("Hata", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = EDefterApp(root)
    root.mainloop()
