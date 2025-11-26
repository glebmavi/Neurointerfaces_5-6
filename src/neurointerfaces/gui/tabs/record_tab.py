from abc import ABC, abstractmethod


class IRecordTab(ABC):
    @abstractmethod
    def start_acquisition(self) -> None:
        pass

    @abstractmethod
    def stop_acquisition(self) -> None:
        pass

    @abstractmethod
    def save_current_buffer(self, path: str) -> None:
        pass