from abc import ABC, abstractmethod
from typing import List


class IAnalyzeTab(ABC):
    @abstractmethod
    def import_csv(self, path: str) -> None:
        pass

    @abstractmethod
    def preview_columns(self, nrows: int) -> List[str]:
        pass

    @abstractmethod
    def run_preprocessing(self) -> None:
        pass

    @abstractmethod
    def run_analysis(self) -> None:
        pass