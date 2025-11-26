# bandpass и пр.
from abc import ABC, abstractmethod
from typing import List


class IFilter(ABC):
    """Bandpass filter и др."""

    @abstractmethod
    def configure(self, low_hz: float, high_hz: float, fs: float) -> None:
        pass

    @abstractmethod
    def apply(self, data: List[float]) -> List[float]:
        pass