# интерфейсы и фабрика протоколов (pySerial, Firmata)
from abc import ABC, abstractmethod
from typing import Optional, List, Dict

import serial
import serial.tools.list_ports
import numpy as np
import time
from pyfirmata2 import Arduino, Pin
import threading

from src.neurointerfaces.config.models import ProtocolConfig


class IProtocol(ABC):
    """Абстрактный интерфейс для протоколов связи с Arduino."""

    def __init__(self):
        self.config: Optional[ProtocolConfig] = None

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
        super().__init__()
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
    """Firmata implementation using pyFirmata2 (callback-driven)."""

    def __init__(self):
        super().__init__()
        self.board: Optional[Arduino] = None
        self.config: Optional[ProtocolConfig] = None
        self.channels: List[str] = []
        self.pins: Dict[str, object] = {}
        self.latest_values: Dict[str, float] = {}
        self._lock = threading.Lock()

    def configure(self, config: ProtocolConfig, channels: List[str]) -> None:
        self.config = config
        self.channels = channels

    def connect(self) -> None:
        if not self.config:
            raise ValueError("Конфигурация не установлена.")

        try:
            # open board
            self.board = Arduino(self.config.port)

            # sampling interval (ms) — try reading from config.extra or default to 19 ms
            sampling_ms = 19
            if getattr(self.config, "extra", None):
                sampling_ms = int(self.config.extra.get("sampling_ms", sampling_ms))

            # start sampling (this is critical)
            self.board.samplingOn(sampling_ms)

            # register callbacks for each analog channel
            for pin_name in self.channels:
                idx = int(pin_name[1:])  # 'A0' -> 0
                pin = self.board.analog[idx]  # use board.analog[...] as recommended by README

                def make_cb(name):
                    def _cb(value):
                        # callback runs from pyfirmata2 internal thread
                        with self._lock:
                            # value is float in 0..1 or None
                            if value is None:
                                self.latest_values[name] = 0.0
                            else:
                                self.latest_values[name] = float(value)
                            # debug line (optional) - comment out when stable:
                            # print(f"[Firmata callback] {name} -> {self.latest_values[name]:.4f}")
                    return _cb

                pin.register_callback(make_cb(pin_name))
                pin.enable_reporting()

                self.pins[pin_name] = pin
                self.latest_values[pin_name] = 0.0

                # small pause to let reporting start; not strictly necessary per-pin, but safe
                time.sleep(0.02)

            # Let a short time pass so first samples can arrive before the reader starts reading
            time.sleep(0.05)

        except Exception as e:
            # keep the same high-level error behaviour
            raise ConnectionError(f"Не удалось подключиться к Firmata {self.config.port}: {e}")

    def disconnect(self) -> None:
        try:
            if self.board:
                # stop sampling (if available) and exit
                try:
                    self.board.samplingOff()
                except Exception:
                    pass
                try:
                    self.board.exit()
                except Exception:
                    pass
        finally:
            self.board = None
            self.pins.clear()
            with self._lock:
                self.latest_values.clear()

    def is_connected(self) -> bool:
        return self.board is not None

    def read_raw(self, timeout_ms: Optional[int] = None) -> Optional[bytes]:
        """
        Return latest callback-updated values formatted like "val1,val2\r\n"
        Values converted to 10-bit ADC (0..1023).
        """
        if not self.is_connected():
            return None

        with self._lock:
            values = []
            for pin in self.channels:
                v = self.latest_values.get(pin, 0.0)
                adc = int(max(0.0, min(1.0, v)) * 1023)
                values.append(str(adc))

        raw_line = (",".join(values) + "\r\n").encode("utf-8")

        # small throttle so reader loop doesn't spin too hard
        time.sleep(0.001)
        return raw_line


class SimulatorProtocol(IProtocol):
    """Протокол-симулятор для генерации тестовых данных (синус + шум)."""

    def __init__(self):
        super().__init__()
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
