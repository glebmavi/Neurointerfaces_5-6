# интерфейсы и фабрика протоколов (pySerial, Firmata)
from abc import ABC, abstractmethod
from typing import Optional

from src.neurointerfaces.config.models import ProtocolConfig


class IProtocol(ABC):
    """Абстрактный интерфейс для протоколов связи с Arduino.

    Реализации: PySerialProtocol, FirmataProtocol
    """

    @abstractmethod
    def connect(self) -> None:
        """Установить соединение с устройством"""

    @abstractmethod
    def disconnect(self) -> None:
        """Закрыть соединение"""

    @abstractmethod
    def is_connected(self) -> bool:
        """Статус соединения"""

    @abstractmethod
    def read_raw(self, timeout_ms: Optional[int] = None) -> Optional[bytes]:
        """Считать один фрейм/пакет/строку сырых данных из устройства"""

    @abstractmethod
    def configure(self, config: ProtocolConfig) -> None:
        """Применить/обновить конфигурацию"""


class IProtocolFactory(ABC):
    @abstractmethod
    def create(self, config: ProtocolConfig) -> IProtocol:
        """Создать объект протокола по конфигурации"""