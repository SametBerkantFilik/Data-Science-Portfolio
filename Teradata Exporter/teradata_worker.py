import pandas as pd
import teradatasql
import traceback
import os
import tempfile
import time
from lxml import etree

try:
    import pyodbc

    ODBC_ENABLED = True
except ImportError:
    ODBC_ENABLED = False


from PySide6.QtCore import QObject, Signal, Slot


class TeradataWorker(QObject):
    # Arayüze gönderilecek tüm sinyaller
    connection_result = Signal(bool, str)
    databases_ready = Signal(list)
    tables_ready_for_db = Signal(str, list)
    columns_ready = Signal(list)
    preview_ready = Signal(pd.DataFrame)
    advanced_query_ready = Signal(pd.DataFrame)
    query_error = Signal(str)
    export_progress = Signal(int)
    export_finished = Signal(bool, str)

    def __init__(self):
        super().__init__()
        self.conn = None
        self.db_user_for_query = ""
        self._is_cancelled = False

    @Slot()
    def cancel_operation(self):
        """İptal bayrağını True olarak ayarlar."""
        self._is_cancelled = True

    @Slot(dict)
    def connect_to_db_native(self, connection_params):
        """Doğrudan (Native) bağlantı kurar. (TD2, LDAP, Kerberos)"""
        self.close_connection()
        self._is_cancelled = False
        try:
            host = connection_params.get("host")
            user = connection_params.get("user")
            password = connection_params.get("password")
            logmech = connection_params.get("logmech")
            connect_args = {"host": host, "encryptdata": "true", "connect_timeout": 60}
            if logmech:
                connect_args["logmech"] = logmech
            if user:
                connect_args["user"] = user
                self.db_user_for_query = user
            if password:
                connect_args["password"] = password

            self.conn = teradatasql.connect(**connect_args)

            if not self.db_user_for_query and self.conn:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT USER")
                    self.db_user_for_query = cur.fetchone()[0].strip()

            self.connection_result.emit(True, self.db_user_for_query)

        except Exception as e:
            self.connection_result.emit(
                False,
                f"Doğrudan Bağlantı Hatası: {e}\n\nTraceback:\n{traceback.format_exc()}",
            )

    @Slot(dict)
    def connect_to_db_odbc(self, connection_params):
        """ODBC DSN kullanarak bağlantı kurar."""
        self.close_connection()
        self._is_cancelled = False
        if not ODBC_ENABLED:
            self.connection_result.emit(False, "Hata: 'pyodbc' kütüphanesi bulunamadı.")
            return

        try:
            dsn = connection_params.get("dsn")
            uid = connection_params.get("user")
            pwd = connection_params.get("password")
            conn_str = f"DSN={dsn};"
            if uid:
                conn_str += f"UID={uid};"
            if pwd:
                conn_str += f"PWD={pwd};"

            self.conn = pyodbc.connect(conn_str, autocommit=True)

            with self.conn.cursor() as cur:
                cur.execute("SELECT USER")
                self.db_user_for_query = cur.fetchone()[0].strip()

            self.connection_result.emit(True, self.db_user_for_query)

        except pyodbc.Error as ex:
            self.connection_result.emit(
                False,
                f"ODBC Bağlantı Hatası: {ex}\n\n(DSN/Sürücü yapılandırmasını kontrol edin.)",
            )
        except Exception as e:
            self.connection_result.emit(
                False, f"Beklenmedik Hata: {e}\n\nTraceback:\n{traceback.format_exc()}"
            )

    @Slot()
    def fetch_databases(self):
        """Kullanıcının erişebildiği veritabanlarını çeker."""
        if not self.conn:
            self.query_error.emit("Veritabanı bağlantısı yok.")
            return
        try:
            query = "SELECT DataBaseName FROM DBC.DatabasesV ORDER BY DataBaseName"
            with self.conn.cursor() as cur:
                cur.execute(query)
                databases = [row[0].strip() for row in cur.fetchall()]
            self.databases_ready.emit(databases)
        except Exception as e:
            self.query_error.emit(f"Veritabanları alınamadı: {e}")

    @Slot(str)
    def fetch_tables_for_db(self, db_name):
        """Belirtilen bir veritabanı için tabloları çeker."""
        if not self.conn:
            self.query_error.emit("Veritabanı bağlantısı yok.")
            return
        try:
            query = "SELECT TableName FROM dbc.TablesV WHERE DataBaseName = ? AND TableKind = 'T' ORDER BY TableName"
            with self.conn.cursor() as cur:
                cur.execute(query, (db_name,))
                tables = [row[0].strip() for row in cur.fetchall()]
            self.tables_ready_for_db.emit(db_name, tables)
        except Exception as e:
            self.query_error.emit(f"'{db_name}' için tablolar alınamadı: {e}")

    @Slot(str, str)
    def fetch_columns(self, db_name, table_name):
        """Seçilen tablonun sütunlarını çeker."""
        if not self.conn:
            self.query_error.emit("Veritabanı bağlantısı yok.")
            return
        try:
            query = f'SELECT * FROM "{db_name}"."{table_name}" SAMPLE 0'
            df = pd.read_sql(query, self.conn)
            self.columns_ready.emit(list(df.columns))
        except Exception as e:
            self.query_error.emit(
                f"Sütunlar alınamadı: {e}\n\nDetay: {traceback.format_exc()}"
            )

    @Slot(str, str, list)
    def run_preview_query(self, db_name, table, columns):
        """Verinin ilk 20 satırını önizleme için çeker."""
        self._is_cancelled = False
        if not all([self.conn, db_name, table, columns]):
            self.query_error.emit("Veritabanı, tablo ve sütun seçimi yapılmalı.")
            return

        cols_str = ", ".join(f'"{col}"' for col in columns)
        query = f'SELECT TOP 20 {cols_str} FROM "{db_name}"."{table}"'
        try:
            df = pd.read_sql(query, self.conn)
            if self._is_cancelled:
                self.query_error.emit("Önizleme işlemi iptal edildi.")
                return
            self.preview_ready.emit(df)
        except Exception as e:
            if not self._is_cancelled:
                self.query_error.emit(f"Önizleme hatası: {e}")

    @Slot(str, str, list, str, str)
    def export_data(self, db_name, table_name, columns, file_path, file_format):
        """Veriyi CSV veya Excel olarak dışa aktarır."""
        self._is_cancelled = False
        cols_str = ", ".join(f'"{col}"' for col in columns)
        query = f'SELECT {cols_str} FROM "{db_name}"."{table_name}"'
        try:
            with self.conn.cursor() as cur:
                cur.execute(f'SELECT COUNT(*) FROM "{db_name}"."{table_name}"')
                total_rows = cur.fetchone()[0]
                if total_rows == 0:
                    self.export_finished.emit(
                        True, "Tablo boş. Dışa aktarılacak veri yok."
                    )
                    return

            self.export_progress.emit(5)
            chunk_size = 20000
            rows_processed = 0
            writer = (
                pd.ExcelWriter(file_path, engine="openpyxl")
                if file_format == "excel"
                else None
            )
            df_iterator = pd.read_sql(query, self.conn, chunksize=chunk_size)

            for i, chunk_df in enumerate(df_iterator):
                if self._is_cancelled:
                    if writer:
                        writer.close()
                    self.export_finished.emit(
                        False, f"İşlem kullanıcı tarafından iptal edildi."
                    )
                    return

                if file_format == "csv":
                    chunk_df.to_csv(
                        file_path,
                        mode="a",
                        index=False,
                        header=(i == 0),
                        encoding="utf-8-sig",
                    )
                elif writer:
                    chunk_df.to_excel(
                        writer,
                        sheet_name="Data",
                        startrow=rows_processed,
                        index=False,
                        header=(i == 0),
                    )

                rows_processed += len(chunk_df)
                progress = 5 + int(90 * (rows_processed / total_rows))
                self.export_progress.emit(progress)

            if writer:
                writer.close()
            self.export_progress.emit(100)
            message = f"Başarılı!\n\n'{table_name}' tablosundan {rows_processed} satır\n'{file_path}' dosyasına aktarıldı."
            self.export_finished.emit(True, message)
        except Exception as e:
            if not self._is_cancelled:
                self.export_finished.emit(
                    False, f"Aktarım hatası: {e}\n\nDetay: {traceback.format_exc()}"
                )


    @Slot(str)
    def run_advanced_query(self, sql):
        """Gelişmiş Sorgu penceresinden gelen SQL'i çalıştırır."""
        self._is_cancelled = False
        if not self.conn:
            self.query_error.emit("Veritabanı bağlantısı yok.")
            return
        try:
            df = pd.read_sql(sql, self.conn)
            if self._is_cancelled:
                self.query_error.emit("Gelişmiş sorgu işlemi iptal edildi.")
                return
            self.advanced_query_ready.emit(df)
        except Exception as e:
            if not self._is_cancelled:
                self.query_error.emit(f"Gelişmiş sorgu hatası: {e}")

    @Slot()
    def close_connection(self):
        """Mevcut bağlantıyı güvenli bir şekilde kapatır."""
        if self.conn:
            try:
                self.conn.close()
                print("Mevcut veritabanı bağlantısı kapatıldı.")
            except Exception as e:
                print(f"Bağlantı kapatılırken hata: {e}")
            finally:
                self.conn = None
