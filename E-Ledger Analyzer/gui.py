from PIL import Image
import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk
import tempfile, os

from parser import parse_e_defter
from pro_master_ui.core.hesaplama import mizan_uret, gelir_tablosu_hesapla, bilanco_hesapla, ozet_verileri_hazirla
from pro_master_ui.core.exporter import export_for_idea_xml, export_bilanco_for_idea_xml
from pro_master_ui.core.idea_importer import import_xml_to_idea
from pro_master_ui.core.export_excel import export_to_excel
from pro_master_ui.core.hesaplama import FinansalOranlar
from slide_in_export_panel import SlideInExportPanel


ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")
ctk.set_default_color_theme("green")


class SplashScreen(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        width = 640
        height = 400
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width - width) / 2)
        y = int((screen_height - height) / 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.overrideredirect(True)
        self.configure(bg="#ffffff")

        logo_image = ctk.CTkImage(light_image=Image.open("assets/logo.png"), size=(64, 64))
        ctk.CTkLabel(self, image=logo_image, text="").pack(pady=(40, 10))

        ctk.CTkLabel(self, text="MED IDEA", font=("Segoe UI", 36, "bold"), text_color="#344995").pack(pady=(0, 5))
        ctk.CTkLabel(self, text="E-Defter Analiz Platformu", font=("Segoe UI", 16), text_color="#333").pack()

        progress = ctk.CTkProgressBar(self, mode="indeterminate")
        progress.pack(pady=40, padx=60)
        progress.start()

        self.after(2500, self.destroy)

import customtkinter as ctk
from PIL import Image

class ModernEDefterApp(ctk.CTk):
    def __init__(self):
        self.active_button = None
        super().__init__()
        self.title("📁 E-Defter Analiz Platformu")

        width = 1200
        height = 800
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width - width) / 2)
        y = int((screen_height - height) / 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.resizable(True, True)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.main_content = ctk.CTkFrame(self, fg_color="#f4f6f8")
        self.main_content.grid(row=1, column=1, padx=20, pady=20, sticky="nsew")
        self.main_content.grid_rowconfigure(7, weight=1)
        self.main_content.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(self.main_content, text="Hoş geldiniz 👋", font=("Segoe UI", 22, "bold"), text_color="#1e1e1e")
        self.page_title.grid(row=0, column=0, sticky="w", padx=20, pady=(10, 0))

        self.search_entry = ctk.CTkEntry(self.main_content, placeholder_text="Ara...")
        self.search_entry.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self.filter_table)

        self.tree = ttk.Treeview(self.main_content, columns=("A", "B", "C", "D"), show="headings")
        self.tree.grid(row=7, column=0, sticky="nsew", padx=20, pady=10)


        self.veriler, self.mizan, self.gelir, self.aktif, self.pasif = [], [], [], [], []
        # Devir inputları: Başta gizlenir, sadece ilgili sayfada gösterilir
        self.devir_info_label = ctk.CTkLabel(
            self.main_content,
            text="ℹ️ Not: Önceki yıl stok ve alacak verilerini girmeniz önerilir.\nBoş bırakırsanız sadece cari yıl verileriyle hesaplama yapılır.",
            text_color="#4b5563",
            font=("Segoe UI", 12)
        )
        self.devir_info_label.grid(row=2, column=0, padx=20, pady=(5, 5), sticky="w")
        self.devir_info_label.grid_remove()

        self.onceki_stok_entry = ctk.CTkEntry(self.main_content, placeholder_text="Önceki Yıl Stok Tutarı (₺)")
        self.onceki_stok_entry.grid(row=3, column=0, padx=20, pady=(0, 5), sticky="ew")
        self.onceki_stok_entry.grid_remove()

        self.onceki_alacak_entry = ctk.CTkEntry(self.main_content, placeholder_text="Önceki Yıl Alacak Tutarı (₺)")
        self.onceki_alacak_entry.grid(row=4, column=0, padx=20, pady=(0, 5), sticky="ew")
        self.onceki_alacak_entry.grid_remove()

        self.onceki_ticari_borc_entry = ctk.CTkEntry(self.main_content, placeholder_text="Önceki Yıl Ticari Borç (₺)")
        self.onceki_ticari_borc_entry.grid(row=5, column=0, padx=20, pady=(0, 5), sticky="ew")
        self.onceki_ticari_borc_entry.grid_remove()

        self.stok_hesapla_buton = ctk.CTkButton(self.main_content, text="Oranları Hesapla", command=self.devir_oranlarini_hesapla)
        self.stok_hesapla_buton.grid(row=6, column=0, padx=20, pady=(0, 10), sticky="ew")
        self.stok_hesapla_buton.grid_remove()


        self.header = ctk.CTkFrame(self, height=60, fg_color="#f4f6f8")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.header, text="📁 E-Defter Analiz Platformu", font=("Segoe UI", 20, "bold"), text_color="#111827").grid(row=0, column=0, padx=20, pady=10, sticky="w")
        self.theme_switch = ctk.CTkSwitch(self.header, text="Karanlık Mod", command=self.toggle_theme)
        self.theme_switch.grid(row=0, column=1, padx=20)

        self.sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color="#1f2937")
        self.sidebar.grid(row=1, column=0, sticky="ns")
        self.sidebar.grid_rowconfigure(20, weight=1)

        logo_image = ctk.CTkImage(light_image=Image.open("assets/logo.png"), size=(44, 44))
        ctk.CTkLabel(self.sidebar, image=logo_image, text="").pack(pady=(30, 5))
        ctk.CTkLabel(self.sidebar, text="MED IDEA", font=("Segoe UI", 24, "bold"), text_color="#344995").pack(pady=(0, 5))
        ctk.CTkLabel(self.sidebar, text="E-Defter Platformu", font=("Segoe UI", 13), text_color="#9ca3af").pack()

        # ... üstteki kısımlar aynı kalsın (logo, başlık vs)

        ctk.CTkLabel(self.sidebar, text="📂 Veri Sayfaları", font=("Segoe UI", 14, "bold"), text_color="#d1d5db").pack(pady=(20, 5), padx=10, anchor="w")
        self.btn_dosya = self.create_sidebar_button("📁 XML Yükle", lambda: [self.dosya_sec(), self.show_mizan()], self.sidebar)
        self.btn_mizan = self.create_sidebar_button("📊 Mizan", self.show_mizan, self.sidebar)
        self.btn_gelir = self.create_sidebar_button("💰 Gelir", self.show_gelir, self.sidebar)
        self.btn_bilanco = self.create_sidebar_button("📘 Bilanço", self.show_bilanco, self.sidebar)
        self.btn_ozet = self.create_sidebar_button("📄 Özet", self.show_ozet, self.sidebar)
        self.btn_kayitlar = self.create_sidebar_button("📚 Kayıtlar", self.show_kayitlar, self.sidebar)

        ctk.CTkLabel(self.sidebar, text="📈 Finansal Oranlar", font=("Segoe UI", 14, "bold"), text_color="#d1d5db").pack(pady=(20, 5), padx=10, anchor="w")
        self.btn_likidite = self.create_sidebar_button("📈 Likidite Oranları", self.show_likidite, self.sidebar)
        self.btn_mali = self.create_sidebar_button("📊 Mali Oranlar", self.show_mali, self.sidebar)
        self.btn_devir = self.create_sidebar_button("🔁 Devir Hızları", self.show_devir, self.sidebar)
        self.btn_karlilik = self.create_sidebar_button("💹 Karlılık Oranları", self.show_karlilik, self.sidebar)

        ctk.CTkLabel(self.sidebar, text="📤 Dışa Aktarım", font=("Segoe UI", 14, "bold"), text_color="#d1d5db").pack(pady=(20, 5), padx=10, anchor="w")
        self.export_panel = SlideInExportPanel(self, self.handle_export_selections)
        self.export_panel.grid_remove()
        self.btn_export = self.create_sidebar_button("📤 Veri Aktarımı", self.export_panel.show, self.sidebar, pady=10)


    def set_active_button(self, button):
        if self.active_button:
            self.active_button.configure(fg_color=self.active_button.default_fg_color)  # 🔙 eski rengine döndür
        button.configure(fg_color="#2563eb")  # ✅ aktif buton mavi
        self.active_button = button


    def create_sidebar_button(self, text, command, parent, pady=5):
        btn = ctk.CTkButton(parent, text=text, fg_color="#2c3e50", hover_color="#2563eb", text_color="#d1d5db")
        btn.default_fg_color = "#2c3e50"  # 🎯 kendi rengini hafızasında tutsun
        btn.configure(command=lambda: [self.set_active_button(btn), command()] if callable(command) else command)
        btn.pack(pady=pady, padx=20, fill="x")
        return btn



    def handle_export_selections(self, selected, mode, panel=None):
        oranlar = FinansalOranlar(self.mizan)
        try:
            if mode == "excel":
                export_data = {}
                if "mizan" in selected: export_data["mizan"] = self.mizan
                if "gelir" in selected: export_data["gelir_tablosu"] = self.gelir
                if "bilanco" in selected:
                    bilanco = []
                max_len = max(len(self.aktif), len(self.pasif))
                for i in range(max_len):
                    a = self.aktif[i] if i < len(self.aktif) else {"kod": "", "ad": "", "tutar": ""}
                    p = self.pasif[i] if i < len(self.pasif) else {"kod": "", "ad": "", "tutar": ""}
                    bilanco.append({
                        "aktif_kod": a["kod"], "aktif_ad": a["ad"], "aktif_tutar": a["tutar"],
                        "pasif_kod": p["kod"], "pasif_ad": p["ad"], "pasif_tutar": p["tutar"],
                    })
                export_data["bilanco"] = bilanco

                if "ozet" in selected: pass  # hazır ozet fonksiyonunu dahil edebilirsin
                if "kayitlar" in selected: export_data["e_defter_kayitlari"] = self.veriler
                if "likidite" in selected:
                    oran = oranlar.likidite_oranlari()
                    export_data["likidite_oranlari"] = [{"oran": k, "deger": v} for k, v in oran.items()]

                if "mali" in selected:
                    oran = oranlar.mali_oranlar()
                    export_data["mali_oranlar"] = [{"oran": k, "deger": v} for k, v in oran.items()]

                if "devir" in selected:
                    oran = oranlar.devir_hizlari()
                    export_data["devir_hizlari"] = [{"oran": k, "deger": v} for k, v in oran.items()]

                if "karlilik" in selected:
                    oran = oranlar.karlilik_oranlari()
                    export_data["karlilik_oranlari"] = [{"oran": k, "deger": v} for k, v in oran.items()]


                path = filedialog.askdirectory()
                if path: export_to_excel(export_data, path)
                messagebox.showinfo("Başarılı", "Excel'e aktarım tamamlandı.")

            elif mode == "idea":
                self.idea_aktar_secim(selected)
            
            if panel:
                panel.hide()  # ✅ Başarı mesajından sonra kapanır

        except Exception as e:
            messagebox.showerror("Hata", f"Aktarım hatası:\n{e}")



    def toggle_theme(self):
        ctk.set_appearance_mode("Dark" if self.theme_switch.get() else "Light")

    def clear_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

    def setup_table(self, columns, headers):
        self.tree.config(columns=columns)
        for i, col in enumerate(columns):
            self.tree.heading(col, text=headers[i])
            self.tree.column(col, width=150, anchor="center")
        self.clear_table()

    def filter_table(self, event=None):
        query = self.search_entry.get().lower()
        for row in self.tree.get_children():
            values = self.tree.item(row)["values"]
            combined = " ".join(str(v).lower() for v in values)
            if query in combined:
                self.tree.reattach(row, '', 'end')
            else:
                self.tree.detach(row)

    def show_mizan(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="📊 Mizan")
        self.setup_table(
            ["kod", "ad", "borc", "alacak", "borc_bakiyesi", "alacak_bakiyesi", "net_bakiye"],
            ["Hesap Kodu", "Hesap Adı", "Borç", "Alacak", "Borç Bakiyesi", "Alacak Bakiyesi", "Net Bakiye"]
        )
        for row in self.mizan:
            self.tree.insert(
                '', 'end',
                values=(
                    row.get('hesap_kodu', ''),
                    row.get('hesap_adi', ''),
                    row.get('borc', ''),
                    row.get('alacak', ''),
                    row.get('borc_bakiyesi', ''),
                    row.get('alacak_bakiyesi', ''),
                    row.get('net_bakiye', '')
                )
            )


    from pro_master_ui.core.hesaplama import gelir_tablosu_hesapla

    def show_gelir(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="💰 Gelir Tablosu")

        # 🔥 GELİR TABLOSU ve RAKAMLARI ÇEK
        gelir_tablosu, gelir_rakamlar = gelir_tablosu_hesapla(self.mizan)
        self.gelir = gelir_tablosu
        self.gelir_rakamlar = gelir_rakamlar

        self.setup_table(["kod", "ad", "tutar"], ["Hesap Kodu", "Hesap Adı", "Tutar (₺)"])
        for row in self.gelir:
            self.tree.insert('', 'end', values=(row["kod"], row["ad"], row["tutar"]))



    def show_bilanco(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="📘 Bilanço")
        self.setup_table(["a_kod", "a_ad", "a_tutar", "p_kod", "p_ad", "p_tutar"], ["A Kod", "A Ad", "A Tutar", "P Kod", "P Ad", "P Tutar"])
        for i in range(max(len(self.aktif), len(self.pasif))):
            a = self.aktif[i] if i < len(self.aktif) else {"kod": "", "ad": "", "tutar": ""}
            p = self.pasif[i] if i < len(self.pasif) else {"kod": "", "ad": "", "tutar": ""}
            self.tree.insert('', 'end', values=(a['kod'], a['ad'], a['tutar'], p['kod'], p['ad'], p['tutar']))

    def show_ozet(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="📄 Özet")
        self.setup_table(["tip", "deger"], ["Başlık", "Değer"])
        gelir_ozet, bilanco_ozet = ozet_verileri_hazirla(self.mizan)
        self.tree.insert('', 'end', values=("Toplam Gelir", gelir_ozet['gelir']))
        self.tree.insert('', 'end', values=("Toplam Gider", gelir_ozet['gider']))
        self.tree.insert('', 'end', values=("Net Kar/Zarar", gelir_ozet['net_kar']))
        self.tree.insert('', 'end', values=("Aktif Toplam", bilanco_ozet['aktif']))
        self.tree.insert('', 'end', values=("Pasif Toplam", bilanco_ozet['pasif']))
        self.tree.insert('', 'end', values=("Denge", bilanco_ozet['denge']))

    def show_kayitlar(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="📚 E-Defter Kayıtları")
        self.setup_table(["tarih", "yevmiye", "belge", "hesap", "yardimci", "yon", "tutar", "aciklama", "satir"],
                         ["Tarih", "Yevmiye", "Belge", "Hesap", "Yardımcı", "Yön", "Tutar", "Açıklama", "Satır"])
        for v in self.veriler:
            belge = f"{v['belge_no']} {v['belge_tarihi']} ({v['belge_tipi']})"
            self.tree.insert('', 'end', values=(v['tarih'], v['yevmiye_no'], belge, v['hesap_kodu'], v['yardimci_hesap'], v['yön'], v['tutar'], v['açıklama'], v['line_number']))


    def dosya_sec(self):
        path = filedialog.askopenfilename(filetypes=[("XML Dosyası", "*.xml")])
        if not path:
            return
        try:
            self.veriler = parse_e_defter(path)
            self.mizan = mizan_uret(self.veriler)
            self.mizan_listesi = self.mizan
            self.gelir, self.gelir_rakamlar = gelir_tablosu_hesapla(self.mizan)
            self.aktif, self.pasif = bilanco_hesapla(self.mizan)
            self.idea_btn = None
            self.excel_btn = None
            messagebox.showinfo("Başarılı", "✅ XML verisi başarıyla yüklendi.")
        except Exception as e:
            messagebox.showerror("Hata", f"İşleme hatası:\n{e}")
    

    def idea_aktar_secim(self, selected):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                oranlar = FinansalOranlar(self.mizan)
                paths = {}

                if "mizan" in selected:
                    paths["mizan"] = os.path.join(tmp, "mizan.xml")
                    export_for_idea_xml([row for row in self.mizan], paths["mizan"])

                if "gelir" in selected:
                    paths["gelir"] = os.path.join(tmp, "gelir.xml")
                    export_for_idea_xml([row for row in self.gelir], paths["gelir"])

                if "bilanco" in selected:
                    paths["bilanco"] = os.path.join(tmp, "bilanco.xml")
                    export_bilanco_for_idea_xml(self.aktif, self.pasif, paths["bilanco"])
                    
                if "kayitlar" in selected:
                    paths["kayit"] = os.path.join(tmp, "kayit.xml")
                    export_for_idea_xml([row for row in self.veriler], paths["kayit"])



                if "ozet" in selected:
                    gelir_ozet, bilanco_ozet = ozet_verileri_hazirla(self.mizan)
                    paths["ozet"] = os.path.join(tmp, "ozet.xml")
                    export_for_idea_xml([{
                        "toplamgelir": gelir_ozet["gelir"],
                        "toplamgider": gelir_ozet["gider"],
                        "netkarzarar": gelir_ozet["net_kar"],
                        "aktiftoplam": bilanco_ozet["aktif"],
                        "pasiftoplam": bilanco_ozet["pasif"],
                        "denge": bilanco_ozet["denge"]
                    }], paths["ozet"])

                if "likidite" in selected:
                    paths["likidite"] = os.path.join(tmp, "likidite.xml")
                    export_for_idea_xml(
                        [{"oran": k.replace(" ", "_").lower(), "deger": v} for k, v in oranlar.likidite_oranlari().items()],
                        paths["likidite"]
                    )

                if "mali" in selected:
                    paths["mali"] = os.path.join(tmp, "mali.xml")
                    export_for_idea_xml(
                        [{"oran": k.replace(" ", "_").lower(), "deger": v} for k, v in oranlar.mali_oranlar().items()],
                        paths["mali"]
                    )

                if "devir" in selected:
                    paths["devir"] = os.path.join(tmp, "devir.xml")
                    export_for_idea_xml(
                        [{"oran": k.replace(" ", "_").lower(), "deger": v} for k, v in oranlar.devir_hizlari().items()],
                        paths["devir"]
                    )

                if "karlilik" in selected:
                    paths["karlilik"] = os.path.join(tmp, "karlilik.xml")
                    export_for_idea_xml(
                        [{"oran": k.replace(" ", "_").lower(), "deger": v} for k, v in oranlar.karlilik_oranlari().items()],
                        paths["karlilik"]
                    )

                # IDEA'ya aktar
                for name, path in paths.items():
                    import_xml_to_idea(path, name.capitalize())

                messagebox.showinfo("IDEA Aktarımı", "✅ Seçilen veriler başarıyla IDEA’ya aktarıldı.")
        except Exception as e:
            messagebox.showerror("Hata", f"IDEA aktarımı sırasında hata oluştu:\n{e}")



    def excel_export(self):
        try:
            path = filedialog.askdirectory()
            if not path:
                return
            oranlar = FinansalOranlar(self.mizan)

            # ✅ Bilanço verilerini tek tabloda birleştir
            bilanco = []
            max_len = max(len(self.aktif), len(self.pasif))
            for i in range(max_len):
                a = self.aktif[i] if i < len(self.aktif) else {"kod": "", "ad": "", "tutar": ""}
                p = self.pasif[i] if i < len(self.pasif) else {"kod": "", "ad": "", "tutar": ""}
                bilanco.append({
                    "aktif_kod": a["kod"], "aktif_ad": a["ad"], "aktif_tutar": a["tutar"],
                    "pasif_kod": p["kod"], "pasif_ad": p["ad"], "pasif_tutar": p["tutar"],
                })

            export_to_excel({
                "mizan": self.mizan,
                "gelir_tablosu": self.gelir,
                "bilanco": bilanco,
                "e_defter_kayitlari": self.veriler,
                "likidite_oranlari": oranlar.likidite_oranlari(),
                "mali_oranlar": oranlar.mali_oranlar(),
                "devir_hizlari": oranlar.devir_hizlari(),
                "karlilik_oranlari": oranlar.karlilik_oranlari(),
            }, path)
            messagebox.showinfo("Başarılı", "Excel'e aktarım tamamlandı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Excel aktarım hatası:\n{e}")


    def show_likidite(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="📈 Likidite Oranları")
        self.setup_table(["oran", "deger"], ["Oran", "Değer"])
        oranlar = FinansalOranlar(self.mizan).likidite_oranlari()
        for key, val in oranlar.items():
            self.tree.insert('', 'end', values=(key, val))

    def show_mali(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="📊 Mali Oranlar")
        self.setup_table(["oran", "deger"], ["Oran", "Değer"])
        oranlar = FinansalOranlar(self.mizan).mali_oranlar()
        for key, val in oranlar.items():
            self.tree.insert('', 'end', values=(key, val))

    def show_devir(self):
        # Önce tüm diğer input ve notları gizle (gerekli ama sadece bir kez yazılır)
        self.devir_info_label.grid_remove()
        self.onceki_stok_entry.grid_remove()
        self.onceki_alacak_entry.grid_remove()
        self.stok_hesapla_buton.grid_remove()
        self.onceki_ticari_borc_entry.grid_remove()

        # Sayfa başlığı ve tablo ayarı
        self.page_title.configure(text="🔁 Devir Hızları")
        self.setup_table(["oran", "deger"], ["Oran", "Değer"])

        # Sadece bir kez göster
        self.devir_info_label.grid()
        self.onceki_stok_entry.grid()
        self.onceki_alacak_entry.grid()
        self.stok_hesapla_buton.grid()
        self.onceki_ticari_borc_entry.grid()


    def devir_oranlarini_hesapla(self):
        from decimal import Decimal, InvalidOperation

        try:
            stok_giris = self.onceki_stok_entry.get().replace(",", ".")
            alacak_giris = self.onceki_alacak_entry.get().replace(",", ".")

            onceki_stok = Decimal(stok_giris) if stok_giris else Decimal("0")
            onceki_alacak = Decimal(alacak_giris) if alacak_giris else Decimal("0")

        except InvalidOperation:
            messagebox.showerror("Hata", "❗ Lütfen geçerli sayılar girin.")
            return

        oranlar = FinansalOranlar(self.mizan).devir_hizlari(
            onceki_yil_stok=onceki_stok,
            onceki_yil_alacak=onceki_alacak
        )

        self.clear_table()
        for key, val in oranlar.items():
            self.tree.insert('', 'end', values=(key, val))



    def show_karlilik(self):
        self.gizle_devir_inputlari()
        self.page_title.configure(text="💹 Karlılık Oranları")

        # 👇 BURAYI EKLE
        gelir_tablosu, gelir_rakamlar = gelir_tablosu_hesapla(self.mizan)
        oranlar = FinansalOranlar(self.mizan, gelir_tablosu, gelir_rakamlar)

        self.setup_table(["oran", "deger"], ["Oran", "Değer"])
        for key, val in oranlar.karlilik_oranlari().items():
            self.tree.insert('', 'end', values=(key, val))


    def gizle_devir_inputlari(self):
        if self.devir_info_label: self.devir_info_label.grid_remove()
        if self.onceki_stok_entry: self.onceki_stok_entry.grid_remove()
        if self.onceki_alacak_entry: self.onceki_alacak_entry.grid_remove()
        if self.onceki_ticari_borc_entry: self.onceki_ticari_borc_entry.grid_remove()
        if self.stok_hesapla_buton: self.stok_hesapla_buton.grid_remove()



class ExportModal(ctk.CTkToplevel):
    def __init__(self, parent, export_callback):
        super().__init__(parent)
        self.title("Veri Aktarımı Seçimi")
        self.geometry("400x500")
        self.export_callback = export_callback

        self.checkbox_items = {
            "mizan": "📊 Mizan",
            "gelir_tablosu": "💰 Gelir Tablosu",
            "bilanco": "📘 Bilanço",
            "ozet": "📄 Özet",
            "e_defter": "📚 E-Defter Kayıtları",
            "likidite": "📈 Likidite Oranları",
            "mali": "📊 Mali Oranlar",
            "devir": "🔁 Devir Hızları",
            "karlilik": "💹 Karlılık Oranları"
        }

        self.vars = {}
        for i, (key, label) in enumerate(self.checkbox_items.items()):
            self.vars[key] = ctk.BooleanVar()
            cb = ctk.CTkCheckBox(self, text=label, variable=self.vars[key])
            cb.pack(anchor="w", padx=20, pady=5)

        ctk.CTkButton(self, text="Hepsini Seç", command=self.select_all).pack(pady=5)
        ctk.CTkButton(self, text="Temizle", command=self.clear_all).pack(pady=5)

        ctk.CTkButton(self, text="IDEA’ya Aktar", command=lambda: self.send("idea")).pack(pady=10)
        ctk.CTkButton(self, text="Excel’e Aktar", command=lambda: self.send("excel")).pack(pady=5)

    def select_all(self):
        for var in self.vars.values():
            var.set(True)

    def clear_all(self):
        for var in self.vars.values():
            var.set(False)

    def send(self, mode):
        selected = [k for k, v in self.vars.items() if v.get()]
        self.export_callback(selected, mode)
        self.destroy()



if __name__ == "__main__":
    app = ModernEDefterApp()
    app.withdraw()
    splash = SplashScreen(app)
    app.after(2500, lambda: app.deiconify())
    app.mainloop()