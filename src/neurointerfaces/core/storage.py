# сохранение в CSV
from abc import ABC, abstractmethod
from typing import Iterable, Any, List, Tuple
import pandas as pd


class IStorage(ABC):
    @abstractmethod
    def save_csv(self, path: str, header: Iterable[str], rows: Iterable[Iterable[Any]]) -> None:
        pass

    @abstractmethod
    def load_csv_preview(self, path: str, nrows: int = 10) -> Tuple[List[str], List[List[str]]]:
        """Возвращает (header, data)"""
        pass

    @abstractmethod
    def load_csv_columns(self, path: str, columns: List[str]) -> pd.DataFrame:
        """Загружает только указанные столбцы из CSV"""
        pass


class PandasStorage(IStorage):

    def save_csv(self, path: str, header: Iterable[str], rows: Iterable[Iterable[Any]]) -> None:
        try:
            df = pd.DataFrame(data=list(rows), columns=list(header))
            df.to_csv(path, index=False)
        except Exception as e:
            print(f"Ошибка сохранения CSV: {e}")
            # В реальном приложении здесь должен быть raise или логгирование

    def load_csv_preview(self, path: str, nrows: int = 10) -> Tuple[List[str], List[List[str]]]:
        try:
            df = pd.read_csv(path, nrows=nrows, dtype=str)
            header = df.columns.tolist()
            data = df.values.tolist()
            return header, data
        except Exception as e:
            print(f"Ошибка загрузки превью CSV: {e}")
            return [], []

    def load_csv_columns(self, path: str, columns: List[str]) -> pd.DataFrame:
        try:
            # Загружаем только нужные столбцы для экономии памяти
            df = pd.read_csv(path, usecols=columns)
            # Приводим к числовому формату, заменяя ошибки на NaN
            for col in columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            return df
        except Exception as e:
            print(f"Ошибка загрузки столбцов CSV: {e}")
            return pd.DataFrame(columns=columns)
