# thread-safe буфер/очередь
from abc import ABC, abstractmethod
from typing import Tuple, List


class IDataBuffer(ABC):
    """Интерфейс потокобезопасного буфера/кольцевого буфера для сырых/промежуточных данных"""

    @abstractmethod
    def push(self, timestamp: float, values: dict) -> None:
        pass

    @abstractmethod
    def pop_all(self) -> List[Tuple[float, dict]]:
        pass

    @abstractmethod
    def clear(self) -> None:
        pass