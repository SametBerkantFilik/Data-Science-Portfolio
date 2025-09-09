import pandas as pd
import qtawesome as qta
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QStatusBar,
    QStackedWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QGroupBox,
    QFormLayout,
    QTreeWidget,
    QTreeWidgetItem,
    QTableView,
    QRadioButton,
    QProgressBar,
    QMessageBox,
    QFileDialog,
    QHeaderView,
    QComboBox,
    QTabWidget,
    QStyle,
    QTreeWidgetItemIterator,
    QListWidget,
    QListWidgetItem,
    QMenu,
)
from PySide6.QtCore import Qt, QThread, Slot, Signal, QSettings, QSize, QPoint
from PySide6.QtGui import QAction

try:
    import pyodbc

    ODBC_AVAILABLE = True
except ImportError:
    ODBC_AVAILABLE = False

from teradata_worker import TeradataWorker
from advanced_query_dialog import AdvancedQueryDialog
from pandas_model import PandasModel


class MainWindow(QMainWindow):
    connect_native_request = Signal(dict)
    connect_odbc_request = Signal(dict)
    fetch_databases_request = Signal()
    fetch_tables_for_db_request = Signal(str)
    fetch_columns_request = Signal(str, str)
    preview_request = Signal(str, str, list)
    export_request = Signal(str, str, list, str, str)
    export_to_idea_request = Signal(str, str, list)
    export_multiple_to_idea_request = Signal(str, list)
    run_advanced_query_request = Signal(str, str)
    cancel_operation_request = Signal()

    def __init__(self):
        super().__init__()
        self.db_user = None
        self.adv_dialog = None
        self.pandas_model = None
        self.current_selection = {"db": None, "table": None}
        self.load_styles()
        self.setWindowTitle("Teradata Universal Data Suite")
        self.setWindowIcon(qta.icon("fa5s.rocket", color="#0078D4"))
        self.setGeometry(100, 100, 1200, 850)
        self.create_widgets()
        self.setup_layouts()
        self.setup_threading_and_signals()
        self.load_settings()
        self.stacked_widget.setCurrentWidget(self.login_widget)
        self.status_bar.showMessage("Hazır. Lütfen bir veritabanına bağlanın.", 5000)

    def load_styles(self):
        try:
            with open("styles.qss", "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            print("styles.qss bulunamadı. Varsayılan Qt stili kullanılacak.")

    def create_icon_label(self, icon_name, text):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        icon_label = QLabel()
        icon_label.setPixmap(qta.icon(icon_name, color="#3E6488").pixmap(QSize(16, 16)))
        text_label = QLabel(text)
        layout.addWidget(icon_label)
        layout.addWidget(text_label)
        return widget

    def create_widgets(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.stacked_widget = QStackedWidget()
        self.login_widget = QWidget()
        self.login_tab_widget = QTabWidget()
        self.native_tab = QWidget()
        self.auth_mech_combo = QComboBox()
        self.auth_mech_combo.addItems(
            [
                "TD2 (Kullanıcı Adı & Şifre)",
                "LDAP (Network Hesabı)",
                "Kerberos (Windows Oturumu - SSO)",
            ]
        )
        self.native_host_input = QLineEdit()
        self.native_user_input = QLineEdit()
        self.native_pass_input = QLineEdit()
        self.native_pass_input.setEchoMode(QLineEdit.Password)
        self.odbc_tab = QWidget()
        self.dsn_combo = QComboBox()
        self.odbc_user_input = QLineEdit()
        self.odbc_pass_input = QLineEdit()
        self.odbc_pass_input.setEchoMode(QLineEdit.Password)
        self.refresh_dsn_btn = QPushButton(
            qta.icon("fa5s.sync-alt"), " DSN Listesini Yenile"
        )
        self.connect_btn = QPushButton(
            qta.icon("fa5s.sign-in-alt", color="white"), " Bağlan"
        )
        self.main_widget = QWidget()
        self.disconnect_btn = QPushButton(
            qta.icon("fa5s.sign-out-alt", color="#D83B01"), " Bağlantıyı Kes"
        )
        self.adv_query_btn = QPushButton(qta.icon("fa5s.code"), " Gelişmiş SQL Sorgusu")
        self.object_search_input = QLineEdit()
        self.object_search_input.setPlaceholderText("Nesneler içinde ara...")
        self.db_objects_tree = QTreeWidget()
        self.db_objects_tree.setHeaderLabels(["Veritabanı Nesneleri"])
        self.columns_list = QListWidget()
        self.col_select_all_btn = QPushButton("Tümünü Seç")
        self.col_deselect_all_btn = QPushButton("Tümünü Bırak")
        self.preview_btn = QPushButton(qta.icon("fa5s.eye"), " Önizle")
        self.preview_table = QTableView()
        self.preview_table.setSortingEnabled(True)
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.csv_radio = QRadioButton("CSV")
        self.excel_radio = QRadioButton("Excel")
        self.csv_radio.setChecked(True)
        self.progress_bar = QProgressBar()
        self.export_btn = QPushButton(qta.icon("fa5s.file-export"), " Dışa Aktar")
        self.export_idea_btn = QPushButton(qta.icon("fa5s.lightbulb"), " IDEA'ya Aktar")
        self.export_multi_idea_btn = QPushButton(
            qta.icon("fa5s.cubes"), " Seçilileri IDEA'ya Aktar"
        )
        self.cancel_btn = QPushButton(
            qta.icon("fa5s.times-circle", color="white"), " İptal Et"
        )
        self.cancel_btn.setStyleSheet(
            "background-color: #D83B01; color: white; font-weight: 600;"
        )
        self.pagination_widget = QWidget()
        style = self.style()
        self.first_page_btn = QPushButton(
            style.standardIcon(QStyle.SP_MediaSkipBackward), ""
        )
        self.prev_page_btn = QPushButton(
            style.standardIcon(QStyle.SP_MediaSeekBackward), ""
        )
        self.next_page_btn = QPushButton(
            style.standardIcon(QStyle.SP_MediaSeekForward), ""
        )
        self.last_page_btn = QPushButton(
            style.standardIcon(QStyle.SP_MediaSkipForward), ""
        )
        self.page_info_label = QLabel("Sayfa: - / - (Kayıtlar: -)")

    def setup_layouts(self):
        login_layout_v = QVBoxLayout()
        login_layout_v.setAlignment(Qt.AlignCenter)
        login_group = QGroupBox("Veritabanı Bağlantısı")
        login_group.setFixedWidth(450)
        login_group_layout = QVBoxLayout(login_group)
        native_form_layout = QFormLayout(self.native_tab)
        native_form_layout.addRow(
            self.create_icon_label("fa5s.shield-alt", "Kimlik Doğrulama:"),
            self.auth_mech_combo,
        )
        native_form_layout.addRow(
            self.create_icon_label("fa5s.server", "Host:"), self.native_host_input
        )
        self.native_user_row_widget = self.create_icon_label(
            "fa5s.user", "Kullanıcı Adı:"
        )
        self.native_pass_row_widget = self.create_icon_label("fa5s.key", "Şifre:")
        native_form_layout.addRow(self.native_user_row_widget, self.native_user_input)
        native_form_layout.addRow(self.native_pass_row_widget, self.native_pass_input)
        odbc_form_layout = QFormLayout(self.odbc_tab)
        odbc_form_layout.addRow(
            self.create_icon_label("fa5s.cogs", "Sistem Veri Kaynağı (DSN):"),
            self.dsn_combo,
        )
        odbc_form_layout.addRow(
            self.create_icon_label("fa5s.user", "Kullanıcı Adı (Opsiyonel):"),
            self.odbc_user_input,
        )
        odbc_form_layout.addRow(
            self.create_icon_label("fa5s.key", "Şifre (Opsiyonel):"),
            self.odbc_pass_input,
        )
        odbc_form_layout.addRow(self.refresh_dsn_btn)
        self.login_tab_widget.addTab(
            self.native_tab, qta.icon("fa5s.network-wired"), "Doğrudan (Native)"
        )
        self.login_tab_widget.addTab(
            self.odbc_tab, qta.icon("fa5s.database"), "ODBC (DSN)"
        )
        if not ODBC_AVAILABLE:
            self.login_tab_widget.setTabEnabled(1, False)
            self.login_tab_widget.setTabToolTip(
                1, "'pyodbc' kütüphanesi bulunamadığı için bu sekme devre dışı."
            )
        login_group_layout.addWidget(self.login_tab_widget)
        self.connect_btn.setStyleSheet(
            "background-color: #0078D4; color: white; font-weight: 600;"
        )
        login_group_layout.addWidget(self.connect_btn, alignment=Qt.AlignRight)
        login_layout_v.addWidget(login_group)
        self.login_widget.setLayout(login_layout_v)
        main_layout = QHBoxLayout(self.main_widget)
        left_panel = QGroupBox("Veritabanı Gezgini")
        left_layout = QVBoxLayout(left_panel)
        top_button_layout = QHBoxLayout()
        top_button_layout.addWidget(self.adv_query_btn)
        top_button_layout.addStretch()
        top_button_layout.addWidget(self.disconnect_btn)
        left_layout.addLayout(top_button_layout)
        left_layout.addWidget(self.object_search_input)
        left_layout.addWidget(self.db_objects_tree)
        right_panel_vbox = QVBoxLayout()
        columns_group = QGroupBox("Sütunlar")
        columns_layout = QVBoxLayout(columns_group)
        col_buttons_layout = QHBoxLayout()
        col_buttons_layout.addWidget(self.col_select_all_btn)
        col_buttons_layout.addWidget(self.col_deselect_all_btn)
        columns_layout.addLayout(col_buttons_layout)
        columns_layout.addWidget(self.columns_list)
        preview_group = QGroupBox("Veri Önizleme ve Aktarım")
        preview_layout = QVBoxLayout(preview_group)
        preview_buttons_layout = QHBoxLayout()
        preview_buttons_layout.addWidget(self.preview_btn)
        preview_buttons_layout.addStretch()
        preview_layout.addLayout(preview_buttons_layout)
        preview_layout.addWidget(self.preview_table, 1)
        pagination_layout = QHBoxLayout(self.pagination_widget)
        pagination_layout.setContentsMargins(0, 0, 0, 0)
        pagination_layout.addWidget(self.first_page_btn)
        pagination_layout.addWidget(self.prev_page_btn)
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.page_info_label, alignment=Qt.AlignCenter)
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.next_page_btn)
        pagination_layout.addWidget(self.last_page_btn)
        preview_layout.addWidget(self.pagination_widget)
        preview_layout.addWidget(self.progress_bar)
        export_format_box = QGroupBox("Dışa Aktarma Seçenekleri")
        export_format_box_layout = QHBoxLayout(export_format_box)
        export_format_box_layout.addWidget(QLabel("Format:"))
        export_format_box_layout.addWidget(self.csv_radio)
        export_format_box_layout.addWidget(self.excel_radio)
        export_format_box_layout.addStretch()
        export_format_box_layout.addWidget(self.export_btn)
        export_format_box_layout.addWidget(self.export_idea_btn)
        export_format_box_layout.addWidget(self.export_multi_idea_btn)
        export_buttons_layout = QHBoxLayout()
        export_buttons_layout.addStretch()
        export_buttons_layout.addWidget(self.cancel_btn)
        preview_layout.addWidget(export_format_box)
        preview_layout.addLayout(export_buttons_layout)
        right_panel_vbox.addWidget(columns_group, 1)
        right_panel_vbox.addWidget(preview_group, 2)
        main_layout.addWidget(left_panel, 1)
        main_layout.addLayout(right_panel_vbox, 3)
        self.stacked_widget.addWidget(self.login_widget)
        self.stacked_widget.addWidget(self.main_widget)
        self.setCentralWidget(self.stacked_widget)
        self.toggle_main_controls(is_enabled=False)
        self.connect_btn.setDefault(True)

    def setup_threading_and_signals(self):
        self.worker = TeradataWorker()
        self.thread = QThread()
        self.worker.moveToThread(self.thread)
        self.connect_native_request.connect(self.worker.connect_to_db_native)
        self.connect_odbc_request.connect(self.worker.connect_to_db_odbc)
        self.fetch_databases_request.connect(self.worker.fetch_databases)
        self.fetch_tables_for_db_request.connect(self.worker.fetch_tables_for_db)
        self.fetch_columns_request.connect(self.worker.fetch_columns)
        self.preview_request.connect(self.worker.run_preview_query)
        self.export_request.connect(self.worker.export_data)
        self.export_to_idea_request.connect(self.worker.export_to_idea)
        self.export_multiple_to_idea_request.connect(
            self.worker.export_multiple_to_idea
        )
        self.run_advanced_query_request.connect(self.worker.run_advanced_query)
        self.cancel_operation_request.connect(self.worker.cancel_operation)
        self.worker.connection_result.connect(self.on_connection_result)
        self.worker.databases_ready.connect(self.populate_databases_tree)
        self.worker.tables_ready_for_db.connect(self.populate_tables_for_db)
        self.worker.columns_ready.connect(self.populate_columns_list)
        self.worker.preview_ready.connect(self.update_preview_table)
        self.worker.advanced_query_ready.connect(self.on_advanced_query_result)
        self.worker.query_error.connect(self.show_error)
        self.worker.export_progress.connect(self.update_progress_bar)
        self.worker.export_finished.connect(self.on_export_finished)
        self.connect_btn.clicked.connect(self.handle_login)
        self.disconnect_btn.clicked.connect(self.handle_disconnect)
        self.native_pass_input.returnPressed.connect(self.handle_login)
        self.odbc_pass_input.returnPressed.connect(self.handle_login)
        self.db_objects_tree.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.db_objects_tree.itemSelectionChanged.connect(
            self.on_tree_selection_changed
        )
        self.db_objects_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.db_objects_tree.customContextMenuRequested.connect(
            self.show_tree_context_menu
        )
        self.db_objects_tree.itemExpanded.connect(self.on_db_item_expanded)
        self.preview_btn.clicked.connect(self.handle_preview)
        self.export_btn.clicked.connect(self.handle_export)
        self.export_idea_btn.clicked.connect(self.handle_export_to_idea)
        self.export_multi_idea_btn.clicked.connect(self.handle_export_multiple_to_idea)
        self.cancel_btn.clicked.connect(self.cancel_operation_request)
        self.adv_query_btn.clicked.connect(self.open_advanced_query)
        self.col_select_all_btn.clicked.connect(
            lambda: self.set_all_columns_check_state(Qt.Checked)
        )
        self.col_deselect_all_btn.clicked.connect(
            lambda: self.set_all_columns_check_state(Qt.Unchecked)
        )
        self.object_search_input.textChanged.connect(self.filter_tree_widget)
        self.auth_mech_combo.currentIndexChanged.connect(self.update_native_login_form)
        self.refresh_dsn_btn.clicked.connect(self.populate_dsn_list)
        self.thread.start()
        self.update_native_login_form(0)
        self.populate_dsn_list()

    @Slot()
    def handle_disconnect(self):
        self.db_user = None
        self.worker.close_connection()
        self.db_objects_tree.clear()
        self.columns_list.clear()
        self.preview_table.setModel(None)
        self.setWindowTitle("Teradata Universal Data Suite")
        self.stacked_widget.setCurrentWidget(self.login_widget)
        self.status_bar.showMessage("Bağlantı kesildi.", 5000)

    @Slot(list)
    def populate_databases_tree(self, databases):
        self.db_objects_tree.clear()
        for db_name in databases:
            db_item = QTreeWidgetItem(self.db_objects_tree)
            db_item.setText(0, db_name)
            db_item.setIcon(0, qta.icon("fa5s.database", color="#1E90FF"))
            db_item.addChild(QTreeWidgetItem(["Yükleniyor..."]))
        self.status_bar.showMessage(f"{len(databases)} veritabanı bulundu.", 5000)

    @Slot(QTreeWidgetItem)
    def on_db_item_expanded(self, item):
        if item and item.childCount() == 1 and item.child(0).text(0) == "Yükleniyor...":
            db_name = item.text(0)
            self.fetch_tables_for_db_request.emit(db_name)

    @Slot(str, list)
    def populate_tables_for_db(self, db_name, tables):
        root = self.db_objects_tree.invisibleRootItem()
        for i in range(root.childCount()):
            db_item = root.child(i)
            if db_item.text(0) == db_name:
                db_item.takeChildren()
                for table_name in tables:
                    table_item = QTreeWidgetItem(db_item)
                    table_item.setText(0, table_name)
                    table_item.setIcon(0, qta.icon("fa5s.table"))
                break

    @Slot()
    def on_tree_selection_changed(self):
        selected_items = self.db_objects_tree.selectedItems()
        self.columns_list.clear()
        self.preview_table.setModel(None)

        self.toggle_main_controls(is_enabled=False)
        self.export_multi_idea_btn.setVisible(False)

        if not selected_items:
            self.current_selection = {"db": None, "table": None}
            return

        if len(selected_items) == 1:
            item = selected_items[0]
            if item.parent():
                db_name = item.parent().text(0)
                table_name = item.text(0)
                self.current_selection = {"db": db_name, "table": table_name}
                self.columns_list.addItem("Sütunlar yükleniyor...")
                self.fetch_columns_request.emit(db_name, table_name)
            else:
                self.current_selection = {"db": item.text(0), "table": None}

        elif len(selected_items) > 1:
            parent_db_item = selected_items[0].parent()
            if not parent_db_item:
                self.db_objects_tree.clearSelection()
                QMessageBox.warning(
                    self, "Geçersiz Seçim", "Lütfen sadece tabloları seçin."
                )
                return

            is_valid_selection = all(
                item.parent() and item.parent() == parent_db_item
                for item in selected_items
            )

            if is_valid_selection:
                self.current_selection = {"db": parent_db_item.text(0), "table": None}
                self.columns_list.addItem(f"{len(selected_items)} tablo seçildi.")
                self.toggle_main_controls(is_enabled=False)
                self.export_idea_btn.setEnabled(False)
                self.export_multi_idea_btn.setVisible(True)
                self.export_multi_idea_btn.setEnabled(True)
            else:
                self.db_objects_tree.clearSelection()
                QMessageBox.warning(
                    self,
                    "Geçersiz Seçim",
                    "Lütfen aynı veritabanı içinden tablolar seçin.",
                )

    @Slot(QPoint)
    def show_tree_context_menu(self, position):
        item = self.db_objects_tree.itemAt(position)
        if item and not item.parent():
            menu = QMenu(self)
            select_all_action = QAction(f"Bu veritabanındaki tüm tabloları seç", self)
            select_all_action.triggered.connect(
                lambda: self.select_all_tables_in_db(item)
            )
            menu.addAction(select_all_action)
            menu.exec(self.db_objects_tree.mapToGlobal(position))

    def select_all_tables_in_db(self, db_item):
        if db_item.childCount() == 1 and db_item.child(0).text(0) == "Yükleniyor...":
            QMessageBox.information(
                self,
                "Lütfen Bekleyin",
                "Tablolar henüz yüklenmedi. Lütfen veritabanını genişletip bekleyin.",
            )
            return

        self.db_objects_tree.clearSelection()
        for i in range(db_item.childCount()):
            table_item = db_item.child(i)
            table_item.setSelected(True)

    @Slot(str)
    def filter_tree_widget(self, text):
        search_text = text.lower()
        iterator = QTreeWidgetItemIterator(
            self.db_objects_tree, QTreeWidgetItemIterator.All
        )
        while iterator.value():
            iterator.value().setHidden(True)
            iterator += 1
        if not search_text:
            iterator.toFront()
            while iterator.value():
                iterator.value().setHidden(False)
                iterator += 1
            return
        iterator.toFront()
        while iterator.value():
            item = iterator.value()
            if search_text in item.text(0).lower():
                item.setHidden(False)
                parent = item.parent()
                while parent:
                    parent.setHidden(False)
                    parent = parent.parent()
            iterator += 1

    @Slot(int)
    def update_native_login_form(self, index):
        is_kerberos = index == 2
        self.native_user_row_widget.setVisible(not is_kerberos)
        self.native_user_input.setVisible(not is_kerberos)
        self.native_pass_row_widget.setVisible(not is_kerberos)
        self.native_pass_input.setVisible(not is_kerberos)
        if is_kerberos:
            self.native_user_input.clear()
            self.native_pass_input.clear()

    @Slot()
    def populate_dsn_list(self):
        if not ODBC_AVAILABLE:
            return
        self.dsn_combo.clear()
        self.dsn_combo.setEnabled(True)
        try:
            dsn_list = pyodbc.dataSources()
            if dsn_list:
                self.dsn_combo.addItems(dsn_list.keys())
                self.status_bar.showMessage(f"{len(dsn_list)} DSN bulundu.", 3000)
            else:
                self.dsn_combo.addItem("Sistemde DSN bulunamadı")
                self.dsn_combo.setEnabled(False)
        except Exception as e:
            print(f"DSN'ler alınırken hata oluştu: {e}")
            self.dsn_combo.addItem("DSN'ler alınamadı")
            self.dsn_combo.setEnabled(False)

    @Slot()
    def handle_login(self):
        current_tab_index = self.login_tab_widget.currentIndex()
        params = {}
        if current_tab_index == 0:
            auth_index = self.auth_mech_combo.currentIndex()
            params["host"] = self.native_host_input.text().strip()
            if auth_index == 0:
                params.update(
                    {
                        "logmech": "TD2",
                        "user": self.native_user_input.text().strip(),
                        "password": self.native_pass_input.text(),
                    }
                )
            elif auth_index == 1:
                params.update(
                    {
                        "logmech": "LDAP",
                        "user": self.native_user_input.text().strip(),
                        "password": self.native_pass_input.text(),
                    }
                )
            elif auth_index == 2:
                params.update({"logmech": "KRB5"})
            if not params.get("host") or (auth_index != 2 and not params.get("user")):
                QMessageBox.warning(
                    self,
                    "Eksik Bilgi",
                    "Lütfen Host ve Kullanıcı Adı alanlarını doldurun.",
                )
                return
            self.connect_native_request.emit(params)
        elif current_tab_index == 1:
            if self.dsn_combo.count() == 0 or not self.dsn_combo.isEnabled():
                QMessageBox.warning(
                    self, "DSN Yok", "Bağlanılacak geçerli bir DSN bulunamadı."
                )
                return
            params["dsn"] = self.dsn_combo.currentText()
            params["user"] = self.odbc_user_input.text().strip()
            params["password"] = self.odbc_pass_input.text()
            self.connect_odbc_request.emit(params)
        self.connect_btn.setEnabled(False)
        self.status_bar.showMessage("Bağlanılıyor...")

    @Slot(bool, str)
    def on_connection_result(self, success, result_message):
        self.connect_btn.setEnabled(True)
        if success:
            self.db_user = result_message
            self.save_settings()
            self.stacked_widget.setCurrentWidget(self.main_widget)
            self.setWindowTitle(f"TDUDS - {self.db_user} olarak bağlandı")
            self.status_bar.showMessage(
                f"Bağlantı başarılı. Veritabanları getiriliyor...", 5000
            )
            self.fetch_databases_request.emit()
        else:
            self.status_bar.showMessage("Bağlantı kurulamadı.", 7000)
            QMessageBox.critical(
                self,
                "Bağlantı Hatası",
                "Veritabanı bağlantısı kurulamadı.",
                detailedText=result_message,
            )

    @Slot(list)
    def populate_columns_list(self, columns):
        self.columns_list.clear()
        for col in columns:
            item = QListWidgetItem(col)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked)
            self.columns_list.addItem(item)
        self.toggle_main_controls(is_enabled=True)

    @Slot(pd.DataFrame)
    def update_preview_table(self, df):
        self.preview_table.setModel(None)
        self.preview_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Interactive
        )
        if df.empty:
            self.status_bar.showMessage("Önizleme için veri bulunamadı.", 3000)
            return
        self.pandas_model = PandasModel(df)
        self.preview_table.setModel(self.pandas_model)
        self.preview_table.resizeColumnsToContents()
        self.status_bar.showMessage(f"Önizleme için {len(df)} satır yüklendi.", 3000)

    @Slot()
    def handle_preview(self):
        db, table, cols = self.get_current_selection()
        if not all([db, table, cols]):
            return
        self.status_bar.showMessage(f"'{table}' için önizleme getiriliyor...")
        self.preview_request.emit(db, table, cols)

    @Slot()
    def handle_export(self):
        db, table, cols = self.get_current_selection()
        if not all([db, table, cols]):
            return
        file_format = "excel" if self.excel_radio.isChecked() else "csv"
        ext = "xlsx" if file_format == "excel" else "csv"
        default_filename = f"{table}.{ext}"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Dışa Aktar",
            default_filename,
            f"{file_format.upper()} Dosyaları (*.{ext});;Tüm Dosyalar (*)",
        )
        if file_path:
            self.toggle_operation_controls(is_operating=True)
            self.status_bar.showMessage(f"'{table}' dışa aktarılıyor...")
            self.export_request.emit(db, table, cols, file_path, file_format)

    @Slot()
    def handle_export_to_idea(self):
        db, table, cols = self.get_current_selection()
        if not all([db, table, cols]):
            return
        self.toggle_operation_controls(is_operating=True)
        self.status_bar.showMessage(f"'{table}' CaseWare IDEA'ya aktarılıyor...")
        self.export_to_idea_request.emit(db, table, cols)

    @Slot()
    def handle_export_multiple_to_idea(self):
        selected_items = self.db_objects_tree.selectedItems()
        if not selected_items or not selected_items[0].parent():
            QMessageBox.warning(
                self, "Tablo Seçilmedi", "Lütfen IDEA'ya aktarılacak tabloları seçin."
            )
            return

        db_name = selected_items[0].parent().text(0)
        table_names = [item.text(0) for item in selected_items]

        reply = QMessageBox.question(
            self,
            "Toplu Aktarımı Onayla",
            f"'{db_name}' veritabanından {len(table_names)} adet tabloyu CaseWare IDEA'ya aktarmak istediğinizden emin misiniz?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            self.toggle_operation_controls(is_operating=True)
            self.status_bar.showMessage(
                f"{len(table_names)} tablo CaseWare IDEA'ya aktarılıyor..."
            )
            self.export_multiple_to_idea_request.emit(db_name, table_names)

    @Slot(int)
    def update_progress_bar(self, value):
        self.progress_bar.setValue(value)

    @Slot(bool, str)
    def on_export_finished(self, success, message):
        self.toggle_operation_controls(is_operating=False)
        self.progress_bar.setValue(0)
        if "[GELİŞTİRİCİ GÜNLÜĞÜ BAŞLANGICI]" in message:
            parts = message.split("\n\n" + "-" * 50 + "\n", 1)
            main_message = parts[0]
            detailed_log = parts[1] if len(parts) > 1 else "Günlük detayı bulunamadı."
            msgBox = QMessageBox(self)
            msgBox.setWindowTitle("İşlem Tamamlandı")
            msgBox.setIcon(QMessageBox.Information if success else QMessageBox.Warning)
            msgBox.setText(f"İşlem durumu: {'BAŞARILI' if success else 'HATA/İPTAL'}")
            msgBox.setInformativeText(main_message)
            msgBox.setDetailedText(detailed_log)
            msgBox.exec()
        else:
            if success:
                QMessageBox.information(self, "Başarılı", message)
            else:
                QMessageBox.critical(self, "Hata", message)
        status_msg = (
            "İşlem tamamlandı."
            if success
            else "İşlem hata ile bitti veya iptal edildi."
        )
        self.status_bar.showMessage(status_msg, 5000)

    def get_current_selection(self):
        # Bu fonksiyon artık sadece tekil seçimler için kullanılıyor
        selected_items = self.db_objects_tree.selectedItems()
        if len(selected_items) != 1:
            QMessageBox.warning(self, "Uyarı", "Lütfen tek bir tablo seçin.")
            return None, None, None

        item = selected_items[0]
        if not item.parent():
            QMessageBox.warning(self, "Uyarı", "Lütfen bir tablo seçin.")
            return None, None, None

        db = item.parent().text(0)
        table = item.text(0)

        selected_cols = [
            self.columns_list.item(i).text()
            for i in range(self.columns_list.count())
            if self.columns_list.item(i).checkState() == Qt.Checked
        ]
        if not selected_cols:
            QMessageBox.warning(self, "Uyarı", "En az bir sütun seçmelisiniz.")
            return db, table, None
        return db, table, selected_cols

    def toggle_main_controls(self, is_enabled: bool):
        self.columns_list.setEnabled(is_enabled)
        self.preview_btn.setEnabled(is_enabled)
        self.export_btn.setEnabled(is_enabled)
        self.export_idea_btn.setEnabled(is_enabled)
        self.export_multi_idea_btn.setVisible(False)  # Başlangıçta gizli

    def toggle_operation_controls(self, is_operating: bool):
        is_enabled = not is_operating
        self.cancel_btn.setVisible(is_operating)
        self.db_objects_tree.setEnabled(is_enabled)
        self.object_search_input.setEnabled(is_enabled)
        self.adv_query_btn.setEnabled(is_enabled)
        self.disconnect_btn.setEnabled(is_enabled)

        # Seçime göre buton durumlarını yeniden ayarla
        if is_enabled:
            self.on_tree_selection_changed()
        else:
            self.toggle_main_controls(is_enabled=False)
            self.export_multi_idea_btn.setEnabled(False)

    def set_all_columns_check_state(self, state: Qt.CheckState):
        for i in range(self.columns_list.count()):
            self.columns_list.item(i).setCheckState(state)

    def save_settings(self):
        settings = QSettings("MyCompany", "TeradataDataSuite")
        settings.setValue("geometry", self.saveGeometry())
        settings.setValue("native_host", self.native_host_input.text())
        settings.setValue("native_user", self.native_user_input.text())
        settings.setValue("native_auth_mech_index", self.auth_mech_combo.currentIndex())
        settings.setValue("odbc_dsn", self.dsn_combo.currentText())
        settings.setValue("odbc_user", self.odbc_user_input.text())
        settings.setValue("last_tab_index", self.login_tab_widget.currentIndex())

    def load_settings(self):
        settings = QSettings("MyCompany", "TeradataDataSuite")
        geometry = settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        self.native_host_input.setText(settings.value("native_host", ""))
        self.native_user_input.setText(settings.value("native_user", ""))
        self.auth_mech_combo.setCurrentIndex(
            int(settings.value("native_auth_mech_index", 0))
        )
        self.dsn_combo.setCurrentText(settings.value("odbc_dsn", ""))
        self.odbc_user_input.setText(settings.value("odbc_user", ""))
        self.login_tab_widget.setCurrentIndex(int(settings.value("last_tab_index", 0)))

    def closeEvent(self, event):
        self.save_settings()
        self.status_bar.showMessage("Uygulama kapatılıyor...")
        self.cancel_operation_request.emit()
        self.worker.close_connection()
        self.thread.quit()
        if not self.thread.wait(3000):
            print("Uyarı: Worker thread zamanında kapatılamadı.")
        event.accept()

    @Slot()
    def open_advanced_query(self):
        db_context = self.current_selection.get("db") or self.db_user
        if not db_context:
            QMessageBox.warning(
                self,
                "Bağlam Yok",
                "Lütfen önce bir veritabanı seçin veya bir tabloya tıklayın.",
            )
            return
        if not self.adv_dialog:
            self.adv_dialog = AdvancedQueryDialog(self)
            self.worker.advanced_query_ready.connect(self.on_advanced_query_result)
            self.worker.query_error.connect(self.adv_dialog.show_error)
        try:
            self.adv_dialog.run_query_signal.disconnect()
        except (RuntimeError, TypeError):
            pass
        self.adv_dialog.run_query_signal.connect(
            lambda sql: self.run_advanced_query_request.emit(sql, db_context)
        )
        self.adv_dialog.show()
        self.adv_dialog.activateWindow()

    @Slot(pd.DataFrame)
    def on_advanced_query_result(self, df):
        if self.adv_dialog and self.adv_dialog.isVisible():
            model = PandasModel(df)
            self.adv_dialog.update_preview_table(model)

    @Slot(str)
    def show_error(self, message):
        self.status_bar.showMessage("Bir hata oluştu.", 5000)
        self.toggle_operation_controls(is_operating=False)
        if self.adv_dialog and self.adv_dialog.isVisible():
            self.adv_dialog.show_error(message)
        else:
            QMessageBox.warning(self, "Bir Hata Oluştu", message)
