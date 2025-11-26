# QThread/Worker для чтения с Arduino
from abc import ABC, abstractmethod
from typing import List, Optional
import time

from PySide6.QtCore import QObject, Signal, Slot
from src.neurointerfaces.core.protocols import IProtocol
from src.neurointerfaces.core.buffer import IDataBuffer
from src.neurointerfaces.config.models import SignalChannelConfig


class IReaderWorker(ABC):
    """Абстрактный QThread-подобный воркер, который читает данные из IProtocol и кидает в IDataBuffer."""

    @abstractmethod
    def run(self) -> None:
        pass

    @abstractmethod
    def stop(self) -> None:
        pass


class ReaderWorker(QObject, IReaderWorker):
    """
    Воркер, который выполняется в QThread.
    Читает данные из IProtocol и помещает их в IDataBuffer.
    """

    # Сигнал об ошибке (сообщает UI-потоку)
    error = Signal(str)

    def __init__(self,
                 protocol: IProtocol,
                 channels: List[SignalChannelConfig],
                 buffer: IDataBuffer,
                 parent: QObject = None):
        super().__init__(parent)
        self.protocol = protocol
        self.channels = channels
        self.buffer = buffer
        self._is_running = False

        # Ожидаемые имена пинов (для парсинга)
        self.pin_names = [ch.arduino_pin for ch in self.channels]

    @Slot()
    def run(self) -> None:
        if self._is_running:
            return

        self._is_running = True
        start_time = time.time()

        try:
            # Конфигурируем протокол (особенно важно для Firmata)
            self.protocol.configure(self.protocol.config, self.pin_names) # TODO: function arguments wrong
            self.protocol.connect()

            if not self.protocol.is_connected():
                raise ConnectionError("Не удалось установить соединение.")

            while self._is_running:
                raw_line = self.protocol.read_raw()

                if not self._is_running:
                    break

                if raw_line:
                    current_time = time.time() - start_time
                    try:
                        # Парсим данные
                        parsed_values = self._parse_line(raw_line)
                        if parsed_values:
                            # Кладем в буфер
                            self.buffer.push(current_time, parsed_values)

                    except Exception as e:
                        # Локальная ошибка парсинга, не останавливаем поток
                        print(f"Ошибка парсинга: {e} (Строка: {raw_line})")

        except Exception as e:
            # Глобальная ошибка (например, ConnectionError)
            self.error.emit(f"Критическая ошибка чтения: {e}")

        finally:
            if self.protocol.is_connected():
                self.protocol.disconnect()
            self._is_running = False
            print("Поток чтения остановлен.")

    def _parse_line(self, raw_line: bytes) -> Optional[dict]:
        """
        Парсит строку. Ожидаемый формат от Arduino (pySerial): "123,456,789\r\n"
        Значения соответствуют порядку `self.pin_names`.
        """
        try:
            decoded = raw_line.decode('utf-8').strip()
            if not decoded:
                return None

            parts = decoded.split(',')
            if len(parts) != len(self.pin_names):
                # Несоответствие количества каналов
                return None

            values_dict = {}
            for i, pin_name in enumerate(self.pin_names):
                values_dict[pin_name] = float(parts[i])

            return values_dict

        except (UnicodeDecodeError, ValueError) as e:
            # Игнорируем битую строку
            print(f"Ошибка декодирования/парсинга: {e}, строка: {raw_line}")
            return None

    def stop(self) -> None:
        self._is_running = False