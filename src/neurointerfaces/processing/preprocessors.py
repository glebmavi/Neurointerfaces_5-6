# очистка NaN, выбросы, интерполяция
from abc import ABC, abstractmethod
import numpy as np
import pandas as pd


class IPreprocessor(ABC):
    """Чистка (удаление NaN, выбросы, интерполяция)"""

    @abstractmethod
    def remove_nans(self, data: pd.DataFrame) -> pd.DataFrame:
        """Удаляет строки с NaN."""
        pass

    @abstractmethod
    def remove_spikes(self, data: np.ndarray, threshold: float = 3.5) -> np.ndarray:
        """Удаляет (или сглаживает) сильные выбросы."""
        pass

    @abstractmethod
    def interpolate(self, data: pd.DataFrame, signal_col: str) -> pd.DataFrame:
        """Линейная интерполяция пропущенных значений (NaN)."""
        pass


class DataPreprocessor(IPreprocessor):

    def remove_nans(self, data: pd.DataFrame) -> pd.DataFrame:
        """Удаляет любые строки, содержащие NaN."""
        return data.dropna()

    def remove_spikes(self, data: np.ndarray, threshold: float = 5.0) -> np.ndarray:
        """
        Заменяет выбросы (пики) средним значением в окне i-2,i-1,i,i+1,i+2.
        Выброс определяется с помощью Median Absolute Deviation (MAD).
        Порог (threshold) - это Z-оценка на основе MAD.
        """
        if data.ndim != 1:
            raise ValueError("Данные должны быть одномерным массивом.")

        data_clean = data.copy()

        # Вычисляем MAD
        median = np.median(data_clean)
        abs_deviation = np.abs(data_clean - median)
        mad = np.median(abs_deviation)

        if mad == 0:
            # Если MAD = 0 (например, массив констант), заменяем его на
            # эквивалент стандартного отклонения, чтобы избежать деления на ноль
            mad_equivalent = np.mean(abs_deviation) * 1.4826
            if mad_equivalent == 0:
                return data  # Все значения одинаковы, выбросов нет
            mad = mad_equivalent

        # Вычисляем Z-оценку на основе MAD
        z_score_mad = 0.6745 * abs_deviation / mad

        # Находим индексы выбросов с увеличенным порогом
        spike_indices = np.where(z_score_mad > threshold)[0]

        # Заменяем выбросы средним значением в окрестности
        for i in spike_indices:
            # Определяем границы окна
            left = max(0, i - 2)
            right = min(len(data_clean), i + 3)

            # Создаем массив индексов окна, исключая сам экстремум
            window_indices = list(range(left, right))
            if i in window_indices:
                window_indices.remove(i)

            # Вычисляем среднее значение в окне (без экстремума)
            if window_indices:
                window_values = data_clean[window_indices]
                mean_value = np.mean(window_values)
                data_clean[i] = mean_value

        return data_clean

    def interpolate(self, data: pd.DataFrame, signal_col: str) -> pd.DataFrame:
        """Линейная интерполяция."""
        ret = data.copy()
        ret[signal_col] = ret[signal_col].interpolate(method='linear', limit_direction='both')
        return ret