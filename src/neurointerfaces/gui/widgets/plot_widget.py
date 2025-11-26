# обёртка вокруг pyqtgraph
from abc import ABC, abstractmethod
from typing import List
import pyqtgraph as pg

from PySide6.QtWidgets import QWidget, QVBoxLayout


class IPlotWidget(ABC):
    """Обёртка над pyqtgraph для realtime- и статичных графиков"""

    @abstractmethod
    def plot_timeseries(self, times: List[float], values: List[float], pen='g') -> None:
        pass

    @abstractmethod
    def clear(self) -> None:
        pass

    @abstractmethod
    def set_x_range(self, start: float, end: float) -> None:
        pass

    @abstractmethod
    def set_labels(self, left: str, bottom: str) -> None:
        pass


class PlotWidget(QWidget, IPlotWidget):
    """
    Кастомный виджет-обёртка для pyqtgraph.PlotWidget.
    """

    def __init__(self, title: str = "", parent: QWidget = None):
        if pg is None:
            raise ImportError("pyqtgraph не установлен. Невозможно создать PlotWidget.")

        super().__init__(parent)

        # Устанавливаем глобальные настройки pyqtgraph для тёмной темы
        pg.setConfigOption('background', '#383838')
        pg.setConfigOption('foreground', 'w')

        self.layout = QVBoxLayout(self)
        self.plot_widget = pg.PlotWidget(title=title)
        self.layout.addWidget(self.plot_widget)

        self.plot_item = self.plot_widget.getPlotItem()

        # Сохраняем главный элемент данных для простого обновления
        # (Для мультиканальности это не используется, см. record_tab)
        self.main_data_item = self.plot_item.plot(pen='g')

    def plot_timeseries(self, times: List[float], values: List[float], pen='g') -> None:
        """
        Устанавливает данные для *главной* кривой графика.
        """
        self.main_data_item.setData(x=times, y=values, pen=pen)

    def clear(self) -> None:
        self.plot_item.clearPlots()
        # Восстанавливаем главный элемент, т.к. clearPlots() его удаляет
        self.main_data_item = self.plot_item.plot(pen='g')

    def set_x_range(self, start: float, end: float) -> None:
        self.plot_item.setXRange(start, end, padding=0)

    def set_labels(self, left: str, bottom: str) -> None:
        self.plot_item.setLabel('left', left)
        self.plot_item.setLabel('bottom', bottom)

    def get_plot_item(self) -> pg.PlotItem:
        """
        Прямой доступ к PlotItem для добавления нескольких кривых (легенды и т.д.)
        """
        return self.plot_item