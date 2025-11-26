# абсолютная/относительная мощность
from abc import ABC, abstractmethod
from typing import List, Tuple
import numpy as np
from scipy.integrate import simpson  # Метод Симпсона для интегрирования


class IFeatureCalculator(ABC):
    @abstractmethod
    def absolute_power(self, freqs: List[float], power: List[float], band: Tuple[float, float]) -> float:
        pass

    @abstractmethod
    def relative_power(self, freqs: List[float], power: List[float], band: Tuple[float, float]) -> float:
        pass


class FeatureCalculator(IFeatureCalculator):

    def _find_band_indices(self, freqs: np.ndarray, band: Tuple[float, float]) -> np.ndarray:
        """Находит индексы частот, входящих в диапазон (band)."""
        low, high = band
        # Находим индексы, где (freqs >= low) И (freqs <= high)
        indices = np.where((freqs >= low) & (freqs <= high))[0]
        return indices

    def absolute_power(self, freqs: List[float], power: List[float], band: Tuple[float, float]) -> float:
        """Вычисляет абсолютную мощность (площадь под кривой) в заданном диапазоне."""
        freqs_np = np.asarray(freqs)
        power_np = np.asarray(power)

        band_indices = self._find_band_indices(freqs_np, band)

        if len(band_indices) < 2:
            # Недостаточно точек для интегрирования
            return 0.0

        # Интегрируем (вычисляем площадь) методом Симпсона
        abs_power = simpson(power_np[band_indices], freqs_np[band_indices])
        return float(abs_power)

    def relative_power(self, freqs: List[float], power: List[float], band: Tuple[float, float]) -> float:
        """Вычисляет относительную мощность (долю в общем спектре)."""

        band_power = self.absolute_power(freqs, power, band)

        # Общая мощность во всем доступном диапазоне частот
        # (Обычно ограничивают, например, 0.5-40 Гц, но здесь берем все)
        freqs_np = np.asarray(freqs)
        power_np = np.asarray(power)

        if len(freqs_np) < 2:
            return 0.0

        total_power = simpson(power_np, freqs_np)

        if total_power == 0:
            return 0.0

        return band_power / total_power