import win32com.client as win32ComClient
import tkinter as tk
from tkinter import ttk, messagebox, Toplevel, Listbox
import pandas as pd
import pythoncom
import logging
import traceback
import os
import re
import threading
from queue import Queue
from logging.handlers import RotatingFileHandler
import winreg

try:
    import IDEALib as ideaLib
except ImportError:
    messagebox.showerror("Critical Error", "IDEALib.py file not found.")
    exit()

# =============================================================================
# 1. SETTINGS AND CONFIGURATION
# =============================================================================
CONFIG = {
    'log_file_name': "profiler_activity.log",
    'default_threshold_endings': ('99', '98', '95'),
    'key_column_count_for_detail': 5,
    'common_description_cols': ('DESCRIPTION', 'ACIKLAMA', 'DETAILS', 'NARRATIVE')
}

ALL_PROFILES = [
    "Round Number", "Threshold Value", "Repeating Digits",
    "Negative Value", "Zero Value", "Blank Value"
]

profiler_settings = {
    'threshold_endings': CONFIG['default_threshold_endings'],
    'user_selected_columns': None,
    'profiles_to_run': ALL_PROFILES[:],
    'anomalies_to_export': ALL_PROFILES[:]
}

# =============================================================================
# 2. LOGGING
# =============================================================================
def setup_logging():
    try:
        log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), CONFIG['log_file_name'])
        log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8')
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        if logger.hasHandlers(): logger.handlers.clear()
        logger.addHandler(file_handler)
        logging.info("=" * 50 + "\nProfiler Started.")
    except Exception as e:
        messagebox.showwarning("Logging Error", f"Could not create log file: {e}")

# =============================================================================
# 3. CORE ANALYSIS ENGINE
# =============================================================================
def _apply_profile_rules(value):
    profiles_to_run = profiler_settings['profiles_to_run']
    
    if pd.isna(value):
        return "Blank Value" if "Blank Value" in profiles_to_run else "Other"
        
    number = value
    number_str = str(number)

    if "Threshold Value" in profiles_to_run:
        integer_part = number_str.split('.')[0]
        if integer_part.endswith(profiler_settings['threshold_endings']):
            return "Threshold Value"
            
    if "Repeating Digits" in profiles_to_run:
        clean_str = number_str.replace('.', '').replace('-', '')
        if len(clean_str) > 1 and len(set(clean_str)) == 1:
            return "Repeating Digits"
            
    if "Round Number" in profiles_to_run:
        if number != 0 and number % 100 == 0:
            return "Round Number"
            
    if "Zero Value" in profiles_to_run:
        if number == 0:
            return "Zero Value"
            
    if "Negative Value" in profiles_to_run:
        if number < 0:
            return "Negative Value"
            
    return "Other"

def run_profiling(df: pd.DataFrame, column_name: str) -> pd.DataFrame:
    series_str = df[column_name].astype(str)
    # This handles both US (1,234.56) and EU (1.234,56) formats by removing all non-digit chars except for the decimal separator
    cleaned_series = series_str.str.replace(r'[^\d,-]', '', regex=True).str.replace(',', '.', regex=False)
    numeric_series = pd.to_numeric(cleaned_series, errors='coerce')
    
    df['PROFILE_TYPE'] = numeric_series.apply(_apply_profile_rules)
    return df

# =============================================================================
# 4. REPORTING MODULE
# =============================================================================
def generate_reports(result_df, selected_col, original_columns, base_name, create_separate_files, idea_client, queue):
    queue.put(('STATUS', "Generating executive summary..."))
    summary_data = result_df[~result_df['PROFILE_TYPE'].isin(['Other', 'Blank Value'])].copy()
    
    summary_db_name = None
    if not summary_data.empty:
        summary_df = summary_data.groupby('PROFILE_TYPE')[selected_col].agg(
            TRANSACTION_COUNT='count',
            TOTAL_AMOUNT='sum',
            MINIMUM_AMOUNT='min',
            AVERAGE_AMOUNT='mean',
            MAXIMUM_AMOUNT='max'
        ).reset_index()

        numeric_total_sum = pd.to_numeric(result_df[selected_col], errors='coerce').sum()
        
        if numeric_total_sum != 0:
            summary_df['AMOUNT_PERCENTAGE'] = (summary_df['TOTAL_AMOUNT'] / numeric_total_sum) * 100
            def format_percentage(p):
                if p < 0.01 and p > 0: return "< 0.01%"
                return f"{p:.2f}%"
            summary_df['AMOUNT_PERCENTAGE'] = summary_df['AMOUNT_PERCENTAGE'].apply(format_percentage)
        else:
            summary_df['AMOUNT_PERCENTAGE'] = '0.00%'

        summary_df = summary_df.sort_values(by='TOTAL_AMOUNT', ascending=False)
        for col in ['TOTAL_AMOUNT', 'MINIMUM_AMOUNT', 'AVERAGE_AMOUNT', 'MAXIMUM_AMOUNT']:
            summary_df[col] = summary_df[col].map('{:,.2f}'.format)
        
        summary_db_name = f"{base_name}_Profile_SUMMARY"
        ideaLib.py2idea(dataframe=summary_df, databaseName=summary_db_name, client=idea_client, createUniqueFile=False)

    if create_separate_files:
        if profiler_settings['user_selected_columns']:
            focused_cols = profiler_settings['user_selected_columns']
        else:
            desc_col = next((c for c in CONFIG['common_description_cols'] if c in original_columns), None)
            focused_cols = original_columns[:CONFIG['key_column_count_for_detail']]
            if desc_col and desc_col not in focused_cols: focused_cols.append(desc_col)
        
        if selected_col in focused_cols: focused_cols.remove(selected_col)
        focused_cols.insert(0, selected_col)
        focused_cols = list(dict.fromkeys(focused_cols))

        for anomaly in profiler_settings['anomalies_to_export']:
            anomaly_df = result_df[result_df['PROFILE_TYPE'] == anomaly]
            if not anomaly_df.empty:
                queue.put(('STATUS', f"Creating file for '{anomaly}'..."))
                safe_name = re.sub(r'\W+', '', anomaly)
                db_name = f"{base_name}_Profile_{safe_name}"
                ideaLib.py2idea(dataframe=anomaly_df[focused_cols], databaseName=db_name, client=idea_client, createUniqueFile=False)
    
    queue.put(('STATUS', "Generating full data reference file..."))
    other_columns = [col for col in original_columns if col != selected_col]
    new_column_order = ['PROFILE_TYPE', selected_col] + other_columns
    full_db_name = f"{base_name}_Profile_ALL_DATA"
    ideaLib.py2idea(dataframe=result_df[new_column_order], databaseName=full_db_name, client=idea_client, createUniqueFile=False)

    return summary_db_name or full_db_name

# =============================================================================
# 5. WORKER THREAD
# =============================================================================
def analysis_worker_thread(db_path, selected_col, create_separate_files, queue):
    pythoncom.CoInitialize()
    worker_idea = None
    try:
        queue.put(('STATUS', "Connecting to IDEA in background..."))
        worker_idea = win32ComClient.Dispatch("Idea.IdeaClient")

        queue.put(('STATUS', "Reading data from IDEA..."))
        source_df = ideaLib.idea2py(database=db_path, client=worker_idea)
        if source_df is None or source_df.empty:
            raise ConnectionError("Could not read data from IDEA or database is empty.")
        
        queue.put(('STATUS', "Profiling data..."))
        result_df = run_profiling(source_df, selected_col)

        base_name = os.path.basename(db_path).split('.')[0]
        final_db_to_open = generate_reports(
            result_df, selected_col, source_df.columns.tolist(), 
            base_name, create_separate_files, worker_idea, queue
        )

        if final_db_to_open:
            worker_idea.OpenDatabase(final_db_to_open)
        worker_idea.RefreshFileExplorer()
        queue.put(('DONE', final_db_to_open))

    except Exception as e:
        error_details = traceback.format_exc()
        logging.critical(f"Critical error during analysis: {error_details}")
        queue.put(('ERROR', e))
    finally:
        worker_idea = None
        pythoncom.CoUninitialize()

# =============================================================================
# 6. GRAPHICAL USER INTERFACE (GUI)
# =============================================================================
class ProfilerApp:
    def __init__(self, root, idea_instance, db_name):
        self.root = root; self.idea_instance = idea_instance; self.db_name = db_name
        self.queue = Queue(); self.all_db_columns = []
        self._setup_ui()
        self._load_initial_data()

    def _setup_ui(self):
        self.root.title("IDEA Numeric Profiler")
        self.root.geometry("550x240"); self.root.resizable(False, False)
        
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        db_frame = ttk.LabelFrame(main_frame, text="Active Database")
        db_frame.pack(fill=tk.X, padx=5, pady=5)
        self.db_label_text = tk.StringVar()
        ttk.Label(db_frame, textvariable=self.db_label_text, foreground="blue").pack(side=tk.LEFT, padx=5, pady=5)
        
        control_frame = ttk.LabelFrame(main_frame, text="Analysis Options")
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        field_frame = ttk.Frame(control_frame)
        field_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(field_frame, text="Numeric Field:").pack(side=tk.LEFT, padx=(5,0))
        self.combobox_fields = ttk.Combobox(field_frame, state="readonly", width=40)
        self.combobox_fields.pack(side=tk.LEFT, padx=5, pady=5, expand=True, fill=tk.X)
        self.combobox_fields.bind("<<ComboboxSelected>>", self._on_field_change)
        
        options_frame = ttk.Frame(control_frame)
        options_frame.pack(fill=tk.X, padx=5, pady=5)
        self.chk_var = tk.BooleanVar(value=True)
        self.chk_separate_files = ttk.Checkbutton(options_frame, text="Create Detailed Reports", variable=self.chk_var, command=self._toggle_column_button)
        self.chk_separate_files.pack(side=tk.LEFT, padx=5)

        button_container = ttk.Frame(options_frame)
        button_container.pack(side=tk.RIGHT, padx=5, pady=5)
        self.btn_select_cols = ttk.Button(button_container, text="Select Columns...", command=self._open_column_selection_window, state=tk.DISABLED)
        self.btn_select_cols.pack(side=tk.LEFT, padx=(0, 5))
        self.btn_settings = ttk.Button(button_container, text="Settings", command=self._open_settings_window)
        self.btn_settings.pack(side=tk.LEFT, padx=(0, 5))
        self.btn_analyze = ttk.Button(button_container, text="Run Profile", state=tk.DISABLED, command=self._run_analysis)
        self.btn_analyze.pack(side=tk.LEFT)
        
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=5, pady=5)
        self.status_label = ttk.Label(status_frame, text="Ready.")
        self.status_label.pack(side=tk.LEFT)
        self.progress_bar = ttk.Progressbar(status_frame, orient='horizontal', mode='indeterminate', length=150)
        self.progress_bar.pack(side=tk.RIGHT)

    def _load_initial_data(self):
        if self.db_name:
            self.db_label_text.set(os.path.basename(self.db_name))
            try:
                db = self.idea_instance.OpenDatabase(self.db_name)
                table = db.TableDef()
                self.all_db_columns = [table.GetFieldAt(i).Name for i in range(1, int(table.Count) + 1)]
                numeric_fields = [col for col in self.all_db_columns if table.GetField(col).Type in [2, 4]]
                db.Close()
                if numeric_fields:
                    self.combobox_fields['values'] = numeric_fields
                    self.combobox_fields.current(0)
                    self._set_ui_state(tk.NORMAL)
                    self._on_field_change(None)
                else:
                    self._set_ui_state(tk.DISABLED, "Error: No numeric fields found.")
            except Exception as e:
                self._set_ui_state(tk.DISABLED, f"Error: {e}")
        else:
            self._set_ui_state(tk.DISABLED, "Connection failed.", "Please open a database in IDEA.")

    def _on_field_change(self, event):
        profiler_settings['user_selected_columns'] = None
        self._toggle_column_button()
    
    def _toggle_column_button(self):
        self.btn_select_cols.config(state=tk.NORMAL if self.chk_var.get() else tk.DISABLED)
    
    def _run_analysis(self):
        self._set_ui_state(tk.DISABLED, "Starting analysis...")
        threading.Thread(
            target=analysis_worker_thread,
            args=(self.db_name, self.combobox_fields.get(), self.chk_var.get(), self.queue),
            daemon=True).start()
        self.root.after(100, self._process_queue)

    def _process_queue(self):
        try:
            msg_type, msg_content = self.queue.get_nowait()
            if msg_type == 'STATUS':
                self.status_label.config(text=str(msg_content))
            elif msg_type == 'DONE':
                messagebox.showinfo("Success", "Analysis complete!")
                self._set_ui_state(tk.NORMAL, "Ready.")
                return
            elif msg_type == 'ERROR':
                messagebox.showerror("Critical Error", f"{msg_content}")
                self._set_ui_state(tk.NORMAL, "Error occurred.")
                return
        except Exception:
            pass
        self.root.after(100, self._process_queue)

    def _open_settings_window(self):
        win = Toplevel(self.root)
        win.title("Advanced Settings")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        
        tab_control = ttk.Notebook(win)
        tab_control.pack(expand=1, fill="both", padx=10, pady=10)
        
        tab1 = ttk.Frame(tab_control); tab_control.add(tab1, text='Analyses')
        ttk.Label(tab1, text="Which profile analyses to run?", wraplength=380).pack(pady=5, padx=5)
        profile_vars = {p: tk.BooleanVar(value=(p in profiler_settings['profiles_to_run'])) for p in ALL_PROFILES}
        for p, v in profile_vars.items():
            ttk.Checkbutton(tab1, text=p, variable=v).pack(anchor='w', padx=10)

        tab2 = ttk.Frame(tab_control); tab_control.add(tab2, text='Detailed Reports')
        ttk.Label(tab2, text="Create separate IDEA files for which profiles?", wraplength=380).pack(pady=5, padx=5)
        export_vars = {p: tk.BooleanVar(value=(p in profiler_settings['anomalies_to_export'])) for p in ALL_PROFILES}
        for p, v in export_vars.items():
            ttk.Checkbutton(tab2, text=p, variable=v).pack(anchor='w', padx=10)
            
        tab3 = ttk.Frame(tab_control); tab_control.add(tab3, text='Thresholds')
        ttk.Label(tab3, text="Number endings to check (comma-separated):").pack(pady=(10,5))
        entry_var = tk.StringVar(value=", ".join(profiler_settings['threshold_endings']))
        entry = ttk.Entry(tab3, textvariable=entry_var, width=40)
        entry.pack(pady=5, padx=10)
        
        def save_settings():
            profiler_settings['profiles_to_run'] = [p for p, v in profile_vars.items() if v.get()]
            profiler_settings['anomalies_to_export'] = [p for p, v in export_vars.items() if v.get()]
            raw_vals = entry_var.get().strip()
            val_list = tuple([v.strip() for v in raw_vals.split(',') if v.strip().isdigit()])
            profiler_settings['threshold_endings'] = val_list or CONFIG['default_threshold_endings']
            logging.info(f"Settings updated: {profiler_settings}")
            win.destroy()

        btn_frame = ttk.Frame(win); btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Save", command=save_settings).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Cancel", command=win.destroy).pack(side=tk.LEFT, padx=10)

    def _open_column_selection_window(self):
        selected_field = self.combobox_fields.get()
        if not selected_field: return
        
        win = Toplevel(self.root)
        win.title("Select Report Columns")
        win.geometry("600x400")
        win.transient(self.root)
        win.grab_set()
        
        frame = ttk.Frame(win, padding="10")
        frame.pack(expand=True, fill=tk.BOTH)
        
        available_cols = [c for c in self.all_db_columns if c != selected_field]
        chosen_cols = [c for c in profiler_settings['user_selected_columns'] if c != selected_field] if profiler_settings['user_selected_columns'] else []

        source_list = Listbox(frame, selectmode=tk.EXTENDED, exportselection=False)
        for col in available_cols: source_list.insert(tk.END, col)
        
        chosen_list = Listbox(frame, selectmode=tk.EXTENDED, exportselection=False)
        chosen_list.insert(tk.END, f"{selected_field} (Fixed)")
        chosen_list.itemconfig(0, {'bg':'lightgrey'})
        for col in chosen_cols: chosen_list.insert(tk.END, col)
        
        btn_frame = ttk.Frame(frame)
        def move(src, dst, all_items=False):
            items = src.get(0, tk.END) if all_items else [src.get(i) for i in src.curselection()]
            if all_items: src.delete(0, tk.END)
            else: [src.delete(i) for i in sorted(src.curselection(), reverse=True)]
            for item in items:
                if "(Fixed)" not in item: dst.insert(tk.END, item)

        ttk.Button(btn_frame, text=">>", command=lambda: move(source_list, chosen_list)).pack(pady=2)
        ttk.Button(btn_frame, text="<<", command=lambda: move(chosen_list, source_list)).pack(pady=2)
        
        ttk.Label(frame, text="Available Fields").grid(row=0, column=0)
        ttk.Label(frame, text="Fields in Report").grid(row=0, column=2)
        source_list.grid(row=1, column=0, sticky="nsew")
        btn_frame.grid(row=1, column=1, padx=10)
        chosen_list.grid(row=1, column=2, sticky="nsew")
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(2, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        def save():
            profiler_settings['user_selected_columns'] = [selected_field] + [chosen_list.get(i) for i in range(1, chosen_list.size())]
            win.destroy()
        
        ttk.Button(frame, text="Save", command=save).grid(row=2, column=2, pady=10, sticky="e")
        
    def _set_ui_state(self, state, status_text=None, db_text=None):
        is_normal = (state == tk.NORMAL)
        for widget in [self.btn_analyze, self.btn_settings, self.chk_separate_files]:
            widget.config(state=state)
        self.combobox_fields.config(state="readonly" if is_normal else tk.DISABLED)
        self.btn_select_cols.config(state=tk.NORMAL if (is_normal and self.chk_var.get()) else tk.DISABLED)
        if status_text: self.status_label.config(text=status_text)
        if db_text: self.db_label_text.set(db_text)
        if not is_normal: self.progress_bar.start(10)
        else: self.progress_bar.stop()

# =============================================================================
# 7. MAIN EXECUTION BLOCK
# =============================================================================
if __name__ == "__main__":
    setup_logging()
    
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\CaseWare IDEA\CaseWare IDEA\InstallInfo") as hKey:
            idea_version_str = winreg.QueryValueEx(hKey, "Version")[0]
        if int(idea_version_str.split('.')[0]) < 11:
            messagebox.showerror("Version Error", "IDEA version 11 or higher is required."); exit()
    except Exception:
        messagebox.showerror("Installation Error", "Could not find IDEA installation."); exit()
    
    idea_main_instance, database_selected = None, ''
    try:
        pythoncom.CoInitialize()
        idea_main_instance = win32ComClient.Dispatch("Idea.IdeaClient")
        db = idea_main_instance.CurrentDatabase()
        database_selected = db.Name
    except Exception as e:
        logging.warning(f"Connection issue: {e}")
    
    root = tk.Tk()
    app = ProfilerApp(root, idea_main_instance, database_selected)
    root.mainloop()