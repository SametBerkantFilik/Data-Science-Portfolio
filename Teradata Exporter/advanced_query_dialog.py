from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QTextEdit,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QHBoxLayout,
    QLabel,
    QTableView,
    QStyle,
    QHeaderView,
)
from PySide6.QtCore import Slot, Signal, Qt
import pandas as pd
from pandas_model import PandasModel
import qtawesome as qta


class AdvancedQueryDialog(QDialog):
    run_query_signal = Signal(str)
    export_to_idea_signal = Signal(pd.DataFrame, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gelişmiş SQL Sorgusu")
        self.setGeometry(200, 200, 800, 600)
        self.df_result = None
        self.setup_ui()
        self.run_button.clicked.connect(self.handle_run_query)
        self.export_button.clicked.connect(self.export_result)
        self.export_idea_button.clicked.connect(self.export_to_idea)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("SELECT sorgunuzu buraya yazın:"))
        self.sql_input = QTextEdit()
        self.sql_input.setPlaceholderText(
            "SELECT * FROM tablo_adi WHERE ...\n(Not: Sorgu, ana ekranda seçili olan veritabanı bağlamında çalıştırılacaktır.)"
        )
        self.sql_input.setFixedHeight(150)
        layout.addWidget(self.sql_input)
        button_layout = QHBoxLayout()
        self.run_button = QPushButton(
            self.style().standardIcon(QStyle.SP_MediaPlay), "Sorguyu Çalıştır"
        )
        self.export_button = QPushButton(
            self.style().standardIcon(QStyle.SP_DialogSaveButton), "Sonucu Dışa Aktar"
        )
        self.export_idea_button = QPushButton(
            qta.icon("fa5s.lightbulb"), "Sonucu IDEA'ya Aktar"
        )
        self.export_button.setEnabled(False)
        self.export_idea_button.setEnabled(False)
        button_layout.addWidget(self.run_button)
        button_layout.addWidget(self.export_button)
        button_layout.addWidget(self.export_idea_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        layout.addWidget(QLabel("Sonuç Önizlemesi:"))
        self.preview_table = QTableView()
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.setSortingEnabled(True)
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.preview_table)

    @Slot()
    def handle_run_query(self):
        sql = self.sql_input.toPlainText().strip()
        if not sql:
            QMessageBox.warning(self, "Boş Sorgu", "Lütfen bir SQL sorgusu yazın.")
            return
        self.preview_table.setModel(None)
        self.run_button.setEnabled(False)
        self.run_button.setText("Sorgu çalıştırılıyor...")
        self.export_button.setEnabled(False)
        self.export_idea_button.setEnabled(False)
        self.df_result = None
        self.run_query_signal.emit(sql)

    @Slot(PandasModel)
    def update_preview_table(self, model):
        self.preview_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Interactive
        )
        self.preview_table.setModel(model)
        self.preview_table.resizeColumnsToContents()
        self.df_result = model._dataframe
        has_results = not self.df_result.empty
        self.export_button.setEnabled(has_results)
        self.export_idea_button.setEnabled(has_results)
        self.run_button.setEnabled(True)
        self.run_button.setText("Sorguyu Çalıştır")

    @Slot(str)
    def show_error(self, error_message):
        self.run_button.setEnabled(True)
        self.run_button.setText("Sorguyu Çalıştır")
        self.export_button.setEnabled(False)
        self.export_idea_button.setEnabled(False)
        self.df_result = None
        QMessageBox.critical(self, "Sorgu Hatası", error_message)

    @Slot()
    def export_to_idea(self):
        if self.df_result is None or self.df_result.empty:
            QMessageBox.warning(
                self, "Veri Yok", "IDEA'ya aktarılacak bir sonuç bulunamadı."
            )
            return
        self.export_to_idea_signal.emit(self.df_result, "AdvQueryResult")
        QMessageBox.information(
            self,
            "İstek Gönderildi",
            "Gelişmiş sorgu sonucu IDEA'ya aktarılmak üzere gönderildi.\nİlerleme için ana pencereyi takip edin.",
        )
        self.close()

    @Slot()
    def export_result(self):
        if self.df_result is None or self.df_result.empty:
            QMessageBox.warning(
                self, "Veri Yok", "Dışa aktarılacak bir sonuç bulunamadı."
            )
            return
        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Sonucu Kaydet",
            "advanced_query_result.csv",
            "Excel Dosyası (*.xlsx);;CSV Dosyası (*.csv)",
        )
        if not file_path:
            return
        try:
            self.setCursor(Qt.WaitCursor)
            if "xlsx" in selected_filter:
                self.df_result.to_excel(file_path, index=False, engine="openpyxl")
            else:
                self.df_result.to_csv(file_path, index=False, encoding="utf-8-sig")
            QMessageBox.information(
                self, "Başarılı", f"Sonuç başarıyla kaydedildi:\n{file_path}"
            )
        except Exception as e:
            QMessageBox.critical(
                self, "Dışa Aktarma Hatası", f"Dosya kaydedilirken bir hata oluştu: {e}"
            )
        finally:
            self.unsetCursor()
