import customtkinter as ctk
from tkinter import messagebox

class SlideInExportPanel(ctk.CTkFrame):
    def __init__(self, parent, export_callback):
        super().__init__(parent, fg_color="#e5e7eb", width=300, corner_radius=10)
        self.grid_propagate(False)
        self.export_callback = export_callback

        self.title = ctk.CTkLabel(self, text="📤 Veri Aktarımı", font=("Segoe UI", 18, "bold"), text_color="#111827")
        self.title.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="w")

        self.section_data = ctk.CTkLabel(self, text="🗂️ Veriler", font=("Segoe UI", 14, "bold"), text_color="#111827")
        self.section_data.grid(row=1, column=0, padx=10, pady=(10, 2), sticky="w")

        self.checkbox_vars = {
            "mizan": ctk.BooleanVar(value=False),
            "gelir": ctk.BooleanVar(value=False),
            "bilanco": ctk.BooleanVar(value=False),
            "ozet": ctk.BooleanVar(value=False),
            "kayitlar": ctk.BooleanVar(value=False),
            "likidite": ctk.BooleanVar(value=False),
            "mali": ctk.BooleanVar(value=False),
            "devir": ctk.BooleanVar(value=False),
            "karlilik": ctk.BooleanVar(value=False),
        }

        # Veriler (ilk 5)
        for idx, key in enumerate(list(self.checkbox_vars.keys())[:5]):
            ctk.CTkCheckBox(self, text=key.capitalize().replace("_", " "), variable=self.checkbox_vars[key]).grid(row=2 + idx, column=0, padx=10, pady=2, sticky="w")

        self.section_oran = ctk.CTkLabel(self, text="📊 Oranlar", font=("Segoe UI", 14, "bold"), text_color="#111827")
        self.section_oran.grid(row=7, column=0, padx=10, pady=(15, 2), sticky="w")

        # Oranlar (son 4)
        for idx, key in enumerate(list(self.checkbox_vars.keys())[5:]):
            ctk.CTkCheckBox(self, text=key.capitalize().replace("_", " "), variable=self.checkbox_vars[key]).grid(row=8 + idx, column=0, padx=10, pady=2, sticky="w")

        base_row = 12

        self.select_all_btn = ctk.CTkButton(self, text="✔️ Hepsini Seç", command=self.select_all, fg_color="#facc15", hover_color="#eab308", text_color="#1e1e1e")
        self.select_all_btn.grid(row=base_row + 0, column=0, padx=10, pady=(10, 2), sticky="ew")

        self.clear_all_btn = ctk.CTkButton(self, text="🧹 Temizle", command=self.clear_all, fg_color="#ef4444", hover_color="#dc2626")
        self.clear_all_btn.grid(row=base_row + 1, column=0, padx=10, pady=(0, 10), sticky="ew")

        self.export_excel_btn = ctk.CTkButton(self, text="📥 Excel'e Aktar", command=lambda: self.export("excel"), fg_color="#22c55e", hover_color="#16a34a")
        self.export_excel_btn.grid(row=base_row + 2, column=0, padx=10, pady=5, sticky="ew")

        self.export_idea_btn = ctk.CTkButton(self, text="📤 IDEA'ya Aktar", command=lambda: self.export("idea"), fg_color="#3b82f6", hover_color="#2563eb")
        self.export_idea_btn.grid(row=base_row + 3, column=0, padx=10, pady=5, sticky="ew")

        self.close_btn = ctk.CTkButton(self, text="❌ Kapat", fg_color="#d97706", hover_color="#b45309", command=self.hide)
        self.close_btn.grid(row=base_row + 4, column=0, padx=10, pady=(5, 10), sticky="ew")

    def select_all(self):
        for var in self.checkbox_vars.values():
            var.set(True)

    def clear_all(self):
        for var in self.checkbox_vars.values():
            var.set(False)

    def export(self, mode):
        selected = [k for k, v in self.checkbox_vars.items() if v.get()]
        if not selected:
            messagebox.showwarning("Uyarı", "Lütfen aktarılacak bir veri seçin.")
            return

        self.export_callback(selected, mode)


    def show(self):
        self.grid(row=1, column=2, padx=10, pady=10, sticky="nse")

    def hide(self):
        self.grid_remove()
