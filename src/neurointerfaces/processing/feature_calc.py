# абсолютная/относительная мощность
from abc import ABC, abstractmethod
from typing import List, Tuple


class IFeatureCalculator(ABC):
    @abstractmethod
    def absolute_power(self, freqs: List[float], power: List[float], band: Tuple[float, float]) -> float:
        pass

    @abstractmethod
    def relative_power(self, freqs: List[float], power: List[float], band: Tuple[float, float]) -> float:
        pass