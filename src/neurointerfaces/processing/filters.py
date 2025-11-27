# bandpass и пр.
from abc import ABC, abstractmethod
from typing import List
import numpy as np
from scipy.signal import butter, sosfiltfilt, sosfreqz, iirnotch, filtfilt


class IFilter(ABC):
    """Bandpass filter и др."""

    @abstractmethod
    def configure(self, low_hz: float, high_hz: float, fs: float, order: int = 4) -> None:
        """Конфигурирует параметры фильтра."""
        pass

    @abstractmethod
    def apply(self, data: List[float]) -> List[float]:
        """Применяет настроенный фильтр к данным."""
        pass


class BandpassFilter(IFilter):
    """
    Реализация Bandpass фильтра Баттерворта.
    Использует 'sos' (second-order sections) для численной стабильности.
    """

    def __init__(self):
        self.sos = None
        self.fs = None

    def configure(self, low_hz: float, high_hz: float, fs: float, order: int = 4) -> None:
        """
        Создает коэффициенты фильтра.
        fs: Частота дискретизации (Sample rate)
        """
        self.fs = fs
        nyquist = 0.5 * fs
        low = low_hz / nyquist
        high = high_hz / nyquist

        # 'sos' (second-order sections)
        self.sos = butter(order, [low, high], btype='band', analog=False, output='sos')

    def apply(self, data: List[float]) -> List[float]:
        """
        Применяет фильтр (filtfilt - zero-phase filtering).
        """
        if self.sos is None:
            raise ValueError("Фильтр не сконфигурирован. Вызовите configure() сначала.")

        data_np = np.asarray(data)

        # sosfiltfilt - это zero-phase фильтр (не сдвигает фазу)
        # Он применяет фильтр вперед и назад
        filtered_data = sosfiltfilt(self.sos, data_np)

        return filtered_data.tolist()

    def get_frequency_response(self):
        """Вспомогательная функция для визуализации АЧХ фильтра (если нужно)."""
        if self.sos is None:
            return None, None
        w, h = sosfreqz(self.sos, worN=2000, fs=self.fs)
        return w, np.abs(h)

class NotchFilter:
    """
    Реализация Notch фильтра для удаления шума на конкретной частоте (например, 50 Hz).
    """
    def __init__(self):
        self.b = None
        self.a = None
        self.fs = None

    def configure(self, notch_freq: float, fs: float, q: float = 30.0) -> None:
        """
        Создает коэффициенты фильтра.
        notch_freq: Частота для удаления (Hz)
        q: Качество (quality factor)
        fs: Частота дискретизации
        """
        self.fs = fs
        self.b, self.a = iirnotch(notch_freq, q, fs)

    def apply(self, data: List[float]) -> List[float]:
        """
        Применяет фильтр (filtfilt - zero-phase filtering).
        """
        if self.b is None or self.a is None:
            raise ValueError("Фильтр не сконфигурирован. Вызовите configure() сначала.")

        data_np = np.asarray(data)

        filtered_data = filtfilt(self.b, self.a, data_np)

        return filtered_data.tolist()