# FFT, Welch
from abc import ABC, abstractmethod
from typing import List, Tuple


class ITransform(ABC):
    @abstractmethod
    def compute_fft(self, data: List[float], fs: float) -> Tuple[List[float], List[float]]:
        """Возвращает (freqs, power_spectrum)"""

    @abstractmethod
    def compute_welch(self, data: List[float], fs: float) -> Tuple[List[float], List[float]]:
        pass