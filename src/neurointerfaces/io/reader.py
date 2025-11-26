# QThread/Worker для чтения с Arduino
from abc import ABC, abstractmethod


class IReaderWorker(ABC):
    """Абстрактный QThread-подобный воркер, который читает данные из IProtocol и кидает в IDataBuffer.

    В реальной реализации — наследовать от QThread и использовать Qt signals.
    """

    @abstractmethod
    def start(self) -> None:
        pass

    @abstractmethod
    def stop(self) -> None:
        pass

    @abstractmethod
    def is_running(self) -> bool:
        pass