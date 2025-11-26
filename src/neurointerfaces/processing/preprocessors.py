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
    def interpolate(self, data: pd.Series) -> pd.Series:
        """Линейная интерполяция пропущенных значений (NaN)."""
        pass


class DataPreprocessor(IPreprocessor):

    def remove_nans(self, data: pd.DataFrame) -> pd.DataFrame:
        """Удаляет любые строки, содержащие NaN."""
        return data.dropna()

    # TODO: Verify if spikes removal is correct
    def remove_spikes(self, data: np.ndarray, threshold: float = 3.5) -> np.ndarray:
        """
        Заменяет выбросы (пики) медианным значением.
        Выброс определяется с помощью Median Absolute Deviation (MAD).
        Порог (threshold) - это Z-оценка на основе MAD. 3.5 - стандартное значение.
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
        # 0.6745 - это 0.75 квантиль нормального распределения,
        # который делает MAD Z-score ~ Standard Z-score
        z_score_mad = 0.6745 * abs_deviation / mad

        # Находим индексы выбросов
        spike_indices = np.where(z_score_mad > threshold)[0]

        # Заменяем выбросы медианой
        # (Можно также интерполировать, но замена медианой проще)
        data_clean[spike_indices] = median

        return data_clean

    def interpolate(self, data: pd.Series) -> pd.Series:
        """Линейная интерполяция."""
        ret = data
        ret.interpolate(method='linear', limit_direction='both')
        return ret