from abc import ABC, abstractmethod


class IMainWindow(ABC):
    @abstractmethod
    def show(self) -> None:
        pass

    @abstractmethod
    def close(self) -> None:
        pass