# сохранение в CSV
from abc import ABC, abstractmethod
from typing import Iterable, Any, List


class IStorage(ABC):
    @abstractmethod
    def save_csv(self, path: str, header: Iterable[str], rows: Iterable[Iterable[Any]]) -> None:
        pass

    @abstractmethod
    def load_csv_preview(self, path: str, nrows: int = 10) -> List[List[str]]:
        pass