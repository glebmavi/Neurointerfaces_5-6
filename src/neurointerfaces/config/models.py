# dataclasses для настроек
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class ProtocolConfig:
    protocol: str  # 'pyserial' | 'firmata' | 'simulator'
    port: str
    baudrate: int = 115200
    extra: Optional[Dict[str, Any]] = None  # место для protocol-specific настроек


@dataclass
class SignalChannelConfig:
    name: str            # 'alpha', 'beta', 'channel_1' и т.д.
    arduino_pin: str     # 'A0', 'A1' ...
    enabled: bool = True

@dataclass
class AcquisitionConfig:
    refresh_ms: int = 50
    plot_window_s: float = 10.0
    channels: List[SignalChannelConfig] = field(default_factory=list)
    protocol: ProtocolConfig = None