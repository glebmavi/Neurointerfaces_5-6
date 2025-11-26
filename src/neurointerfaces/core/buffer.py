# thread-safe буфер/очередь
from abc import ABC, abstractmethod
from typing import Tuple, List, Dict, Any
from PySide6.QtCore import QMutex, QMutexLocker


class IDataBuffer(ABC):
    """Интерфейс потокобезопасного буфера/кольцевого буфера для сырых/промежуточных данных"""

    @abstractmethod
    def push(self, timestamp: float, values: dict) -> None:
        pass

    @abstractmethod
    def pop_all(self) -> List[Tuple[float, dict]]:
        """Извлекает все данные из буфера и очищает его."""
        pass

    @abstractmethod
    def get_all_data(self) -> List[Tuple[float, dict]]:
        """Возвращает копию всех данных, не очищая буфер."""
        pass

    @abstractmethod
    def clear(self) -> None:
        pass


class ThreadSafeBuffer(IDataBuffer):
    """
    Реализация IDataBuffer с использованием QMutex для потокобезопасности.
    """
    def __init__(self):
        self.buffer: List[Tuple[float, Dict[str, Any]]] = []
        self.mutex = QMutex()

    def push(self, timestamp: float, values: dict) -> None:
        with QMutexLocker(self.mutex):
            self.buffer.append((timestamp, values))

    def pop_all(self) -> List[Tuple[float, dict]]:
        with QMutexLocker(self.mutex):
            data = list(self.buffer)  # Создаем копию
            self.buffer.clear()
            return data

    def get_all_data(self) -> List[Tuple[float, dict]]:
        with QMutexLocker(self.mutex):
            return list(self.buffer) # Возвращаем копию

    def clear(self) -> None:
        with QMutexLocker(self.mutex):
            self.buffer.clear()