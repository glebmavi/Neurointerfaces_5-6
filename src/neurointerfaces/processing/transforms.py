# FFT, Welch
from abc import ABC, abstractmethod
from typing import List, Tuple
import numpy as np
from scipy.fft import rfft, rfftfreq
from scipy.signal import welch


class ITransform(ABC):
    @abstractmethod
    def compute_fft(self, data: List[float], fs: float) -> Tuple[List[float], List[float]]:
        """Возвращает (freqs, power_spectrum)"""

    @abstractmethod
    def compute_welch(self, data: List[float], fs: float) -> Tuple[List[float], List[float]]:
        """Возвращает (freqs, power_spectral_density)"""
        pass


class SpectralTransformer(ITransform):
    # TODO: More descriptive but shorter comments
    def compute_fft(self, data: List[float], fs: float) -> Tuple[List[float], List[float]]:
        """
        Вычисляет БПФ (FFT) и спектр мощности.
        Использует rfft (Real FFT) для реальных сигналов (быстрее).
        """
        data_np = np.asarray(data)
        N = len(data_np)
        if N == 0:
            return [], []

        # Вычисляем FFT
        # Нормализуем, чтобы амплитуда не зависела от N
        yf = rfft(data_np)
        power_spectrum = (2.0 / N) * np.abs(yf[1:]) ** 2  # [1:] чтобы убрать DC (0 Гц)

        # Вычисляем частоты
        xf = rfftfreq(N, 1.0 / fs)

        return xf[1:].tolist(), power_spectrum.tolist()

    def compute_welch(self, data: List[float], fs: float) -> Tuple[List[float], List[float]]:
        """
        Вычисляет спектральную плотность мощности (PSD) методом Уэлча.
        Метод Уэлча предпочтительнее для шумных сигналов (как ЭЭГ),
        т.к. он усредняет FFT по пересекающимся окнам.
        """
        data_np = np.asarray(data)

        # nperseg - длина сегмента.
        # Если сигнал короткий, Уэлч может упасть.
        # Убедимся, что nperseg не больше длины сигнала.
        nperseg = min(256, len(data_np))
        if nperseg < 2:
            return [], []  # Слишком мало данных

        # 'density' - возвращает V^2/Hz (PSD)
        # 'spectrum' - возвращает V^2 (Power Spectrum)
        # Для расчета мощности нам нужна PSD
        freqs, psd = welch(data_np, fs=fs, nperseg=nperseg, scaling='density')

        return freqs.tolist(), psd.tolist()