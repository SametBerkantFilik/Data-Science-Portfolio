import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from parser import parse_e_defter
from pro_master_ui.core.hesaplama import mizan_uret, gelir_tablosu_hesapla, bilanco_hesapla, ozet_verileri_hazirla
from pro_master_ui.core.exporter import export_ve_aktar


class EDefterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📂 E-Defter Analiz Aracı")
        self.root.geometry("800x600")
        self.veriler = []
        self.mizan = []
        self.gelir = []
        self.aktif = []
        self.pasif = []

        self.baslik = tk.Label(root, text="E-Defter Yükle ve Hesapla", font=("Arial", 16, "bold"))
        self.baslik.pack(pady=10)

        self.dosya_btn = tk.Button(root, text="📁 XML Dosyası Seç", command=self.dosya_sec)
        self.dosya_btn.pack(pady=5)

        self.mizan_btn = tk.Button(root, text="📊 Mizan Hesapla", command=self.mizan_hesapla, state=tk.DISABLED)
        self.mizan_btn.pack(pady=5)

        self.export_btn = tk.Button(root, text="📤 IDEA'ya Aktar (Mizan + Gelir + Bilanço + Özet)", command=self.export_et, state=tk.DISABLED)
        self.export_btn.pack(pady=5)

        self.cikti = scrolledtext.ScrolledText(root, width=100, height=25)
        self.cikti.pack(pady=10)

    def dosya_sec(self):
        xml_yolu = filedialog.askopenfilename(filetypes=[("XML Dosyası", "*.xml")])
        if not xml_yolu:
            return

        try:
            self.veriler = parse_e_defter(xml_yolu)
            self.mizan_btn.config(state=tk.NORMAL)
            self.export_btn.config(state=tk.DISABLED)
            self.cikti.delete(1.0, tk.END)
            self.cikti.insert(tk.END, f"✅ {len(self.veriler)} satır veri yüklendi.\nMizan hesaplamaya hazır.\n")
        except Exception as e:
            messagebox.showerror("Hata", f"XML dosyası okunamadı:\n{e}")

    def mizan_hesapla(self):
        try:
            self.mizan = mizan_uret(self.veriler)
            self.gelir = gelir_tablosu_hesapla(self.mizan)
            self.aktif, self.pasif = bilanco_hesapla(self.mizan)

            self.export_btn.config(state=tk.NORMAL)
            self.cikti.delete(1.0, tk.END)
            self.cikti.insert(tk.END, "✅ Mizan, Gelir ve Bilanço hesaplandı.\n\n")

            self.cikti.insert(tk.END, "📊 Mizan Özeti:\n")
            for row in self.mizan[:10]:
                self.cikti.insert(tk.END, f"{row['hesap_kodu']} - {row['hesap_adi']} | Borç: {row['borc']} | Alacak: {row['alacak']}\n")

            self.cikti.insert(tk.END, "\n💰 Gelir Tablosu:\n")
            for row in self.gelir[:10]:
                self.cikti.insert(tk.END, f"{row['hesap_kodu']} - {row['hesap_adi']} | Tutar: {row['tutar']}\n")

            self.cikti.insert(tk.END, "\n📘 Bilanço (Aktif ve Pasif):\n")
            for i in range(min(len(self.aktif), len(self.pasif), 10)):
                self.cikti.insert(tk.END, f"Aktif: {self.aktif[i]['kod']} - {self.aktif[i]['ad']} | Tutar: {self.aktif[i]['tutar']}    ||    ")
                self.cikti.insert(tk.END, f"Pasif: {self.pasif[i]['kod']} - {self.pasif[i]['ad']} | Tutar: {self.pasif[i]['tutar']}\n")

        except Exception as e:
            messagebox.showerror("Hata", f"Hesaplamada hata:\n{e}")

    from pro_master_ui.core.exporter import export_ve_aktar  # exporter.py'de tanımlı

    def export_et(self):
        try:
            # Özet bilgileri hazırla
            gelir_ozeti, bilanco_ozeti = ozet_verileri_hazirla(self.veriler)
            ozet = {
                "TOPLAMGELIR": gelir_ozeti["gelir"],
                "TOPLAMGIDER": gelir_ozeti["gider"],
                "NETKARZARAR": gelir_ozeti["net_kar"],
                "AKTIFTOPLAM": bilanco_ozeti["aktif"],
                "PASIFTOPLAM": bilanco_ozeti["pasif"],
                "DENGE": bilanco_ozeti["denge"]
            }

            # IDEA’ya doğrudan aktarım
            export_ve_aktar(self.mizan, self.gelir, self.aktif, self.pasif, ozet)

            messagebox.showinfo("Başarılı", "📤 Tüm tablolar doğrudan IDEA’ya aktarıldı.")

        except Exception as e:
            messagebox.showerror("Hata", f"❌ Aktarım sırasında hata oluştu:\n{e}")



# Uygulamayı başlat
if __name__ == "__main__":
    root = tk.Tk()
    app = EDefterApp(root)
    root.mainloop()
