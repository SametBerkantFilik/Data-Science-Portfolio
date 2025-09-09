from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex
import pandas as pd


class PandasModel(QAbstractTableModel):
    """
    Bir pandas DataFrame'ini bir QTableView ile arayüzlemek için bir model.
    Bu model, verinin salt okunur bir görünümünü sağlar.
    """

    def __init__(self, dataframe: pd.DataFrame):
        super().__init__()
        self._dataframe = dataframe

    def rowCount(self, parent=QModelIndex()):
        """DataFrame'deki satır sayısını döndürür."""
        if self._dataframe is None:
            return 0
        return self._dataframe.shape[0]

    def columnCount(self, parent=QModelIndex()):
        """DataFrame'deki sütun sayısını döndürür."""
        if self._dataframe is None:
            return 0
        return self._dataframe.shape[1]

    def data(self, index: QModelIndex, role=Qt.DisplayRole):
        """Belirtilen rol için verilen dizindeki veriyi döndürür."""
        # Eğer indeks geçersizse veya istenen rol 'DisplayRole' (Görüntüleme Rolü) değilse, bir şey yapma
        if not index.isValid() or role != Qt.DisplayRole:
            return None

        # Pandas'ın iloc metodu, tamsayı tabanlı konumlandırma için kullanılır
        # Değeri, görüntülenebileceğinden emin olmak için bir string'e dönüştür
        try:
            value = self._dataframe.iloc[index.row(), index.column()]
            return str(value)
        except IndexError:
            return None

    def headerData(
        self, section: int, orientation: Qt.Orientation, role=Qt.DisplayRole
    ):
        """Verilen bölüm ve yönelim için başlık verisini döndürür."""
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                # Yatay başlıklar için, sütun adını döndür
                return str(self._dataframe.columns[section])
            if orientation == Qt.Vertical:
                # Dikey başlıklar için, satır indeksini (numarasını) döndür
                return str(self._dataframe.index[section])
        return None
