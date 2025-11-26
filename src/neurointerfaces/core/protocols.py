# интерфейсы и фабрика протоколов (pySerial, Firmata)
from abc import ABC, abstractmethod
from typing import Optional, List, Dict

import serial
import serial.tools.list_ports
import numpy as np
import time
import pyfirmata


from src.neurointerfaces.config.models import ProtocolConfig


class IProtocol(ABC):
    """Абстрактный интерфейс для протоколов связи с Arduino."""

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
    def configure(self, config: ProtocolConfig, channels: List[str]) -> None:
        """Применить/обновить конфигурацию"""

    @staticmethod
    def list_available_ports() -> List[str]:
        """Статический метод для получения списка доступных COM-портов."""
        ports = serial.tools.list_ports.comports()
        return [port.device for port in ports]


class PySerialProtocol(IProtocol):
    """Реализация протокола через pySerial."""

    def __init__(self):
        self.serial_conn: Optional[serial.Serial] = None
        self.config: Optional[ProtocolConfig] = None

    def configure(self, config: ProtocolConfig, channels: List[str] = None) -> None:
        self.config = config

    def connect(self) -> None:
        if not self.config:
            raise ValueError("Конфигурация не установлена. Вызовите configure().")
        try:
            self.serial_conn = serial.Serial(
                port=self.config.port,
                baudrate=self.config.baudrate,
                timeout=1.0  # 1 секунда таймаут на чтение
            )
        except serial.SerialException as e:
            raise ConnectionError(f"Не удалось подключиться к {self.config.port}: {e}")

    def disconnect(self) -> None:
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
        self.serial_conn = None

    def is_connected(self) -> bool:
        return self.serial_conn is not None and self.serial_conn.is_open

    def read_raw(self, timeout_ms: Optional[int] = None) -> Optional[bytes]:
        # pySerial timeout уже установлен в connect(), но можно его временно изменить
        if timeout_ms is not None:
            self.serial_conn.timeout = timeout_ms / 1000.0

        if self.is_connected():
            try:
                # Читаем одну строку (до '\n')
                line = self.serial_conn.readline()
                return line if line else None
            except serial.SerialException:
                self.disconnect()  # Ошибка при чтении, разрываем соединение
                return None
        return None


class FirmataProtocol(IProtocol):
    """Реализация протокола через Firmata."""

    def __init__(self):
        if pyfirmata is None:
            raise ImportError("pyfirmata не установлена. Пожалуйста, установите: pip install pyfirmata")
        self.board: Optional[pyfirmata.Arduino] = None
        self.config: Optional[ProtocolConfig] = None
        self.pins: Dict[str, pyfirmata.Pin] = {}
        self.channels: List[str] = []  # Имена пинов, 'A0', 'A1'
        self.iterator: Optional[pyfirmata.util.Iterator] = None # TODO: Cannot find reference 'util' in '__init__.py'

    def configure(self, config: ProtocolConfig, channels: List[str]) -> None:
        self.config = config
        self.channels = channels  # 'A0', 'A1' etc.

    def connect(self) -> None:
        if not self.config:
            raise ValueError("Конфигурация не установлена.")
        try:
            self.board = pyfirmata.Arduino(self.config.port)
            self.iterator = pyfirmata.util.Iterator(self.board) # TODO: Cannot find reference 'util' in '__init__.py'
            self.iterator.start()

            for pin_name in self.channels:
                pin = self.board.get_pin(f'a:{int(pin_name[1:])}:i')  # 'a:0:i'
                pin.enable_reporting()
                self.pins[pin_name] = pin
                time.sleep(0.1)  # Даем время пину инициализироваться

        except Exception as e:
            raise ConnectionError(f"Не удалось подключиться к Firmata {self.config.port}: {e}")

    def disconnect(self) -> None:
        if self.iterator:
            self.iterator.stop()
        if self.board:
            self.board.exit()
        self.board = None
        self.pins = {}

    def is_connected(self) -> bool:
        return self.board is not None

    def read_raw(self, timeout_ms: Optional[int] = None) -> Optional[bytes]:
        """
        Для Firmata 'read_raw' не совсем подходит, т.к. она event-driven.
        Мы симулируем 'read_raw' чтением текущих значений всех пинов.
        Возвращаем строку в том же формате, что и pySerial "val1,val2\n"
        """
        if not self.is_connected():
            return None

        values = []
        for pin_name in self.channels:
            val = self.pins[pin_name].read()  # Читает значение [0.0, 1.0]
            if val is None:
                values.append("0.0")  # или 'NaN'
            else:
                values.append(f"{val * 1023:.0f}")  # Приводим к 10-bit ADC формату

        # Arduino (Serial.println()) добавляет \r\n
        raw_line = (",".join(values) + "\r\n").encode('utf-8')

        # Firmata очень быстрая, добавим небольшую задержку,
        # чтобы не перегружать CPU в цикле ReaderWorker
        time.sleep(0.001)

        return raw_line


class SimulatorProtocol(IProtocol):
    """Протокол-симулятор для генерации тестовых данных (синус + шум)."""

    def __init__(self):
        self.config = None
        self.channels = []
        self.start_time = 0
        self.freqs = {}  # 'A0': 1 Hz, 'A1': 5 Hz

    def configure(self, config: ProtocolConfig, channels: List[str]) -> None:
        self.config = config
        self.channels = channels
        # Назначаем разные частоты для разных каналов
        base_freqs = [1, 5, 8, 12]
        for i, pin_name in enumerate(self.channels):
            self.freqs[pin_name] = base_freqs[i % len(base_freqs)]

    def connect(self) -> None:
        self.start_time = time.time()
        print("Симулятор запущен.")

    def disconnect(self) -> None:
        print("Симулятор остановлен.")

    def is_connected(self) -> bool:
        return self.start_time > 0

    def read_raw(self, timeout_ms: Optional[int] = None) -> Optional[bytes]:
        t = time.time() - self.start_time
        values = []

        for pin_name in self.channels:
            freq = self.freqs[pin_name]
            # Сигнал от 0 до 1023 (как у Arduino ADC)
            # 512 (центр) + 511 (амплитуда)
            signal = 512 + 511 * np.sin(2 * np.pi * freq * t)
            noise = np.random.normal(0, 20)  # Добавляем шум
            val = np.clip(signal + noise, 0, 1023)
            values.append(f"{val:.0f}")

        # Имитируем задержку чтения
        time.sleep(0.002)  # 2 мс

        raw_line = (",".join(values) + "\r\n").encode('utf-8')
        return raw_line


class IProtocolFactory(ABC):
    @abstractmethod
    def create(self, config: ProtocolConfig) -> IProtocol:
        """Создать объект протокола по конфигурации"""


class ProtocolFactory(IProtocolFactory):
    def create(self, config: ProtocolConfig) -> IProtocol:
        if config.protocol == 'pyserial':
            return PySerialProtocol()
        elif config.protocol == 'firmata':
            return FirmataProtocol()
        elif config.protocol == 'simulator':
            return SimulatorProtocol()
        else:
            raise ValueError(f"Неизвестный протокол: {config.protocol}")