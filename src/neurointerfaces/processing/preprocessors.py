# очистка NaN, выбросы, интерполяция
from abc import ABC, abstractmethod
from typing import List


class IPreprocessor(ABC):
    """Чистка (удаление NaN, выбросы, интерполяция)

    Методы принимают и возвращают массивы/серии времени.
    """

    @abstractmethod
    def remove_nans(self, data: List[float]) -> List[float]:
        pass

    @abstractmethod
    def remove_spikes(self, data: List[float]) -> List[float]:
        pass

    @abstractmethod
    def interpolate(self, data: List[float]) -> List[float]:
        pass