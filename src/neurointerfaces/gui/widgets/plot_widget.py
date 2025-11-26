# обёртка вокруг pyqtgraph
from abc import ABC, abstractmethod
from typing import List


class IPlotWidget(ABC):
    """Обёртка над pyqtgraph для realtime- и статичных графиков"""

    @abstractmethod
    def plot_timeseries(self, times: List[float], values: List[float]) -> None:
        pass

    @abstractmethod
    def clear(self) -> None:
        pass

    @abstractmethod
    def set_x_range(self, start: float, end: float) -> None:
        pass