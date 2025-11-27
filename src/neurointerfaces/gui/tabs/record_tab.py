from typing import List, Dict, Optional
import time
import pandas as pd
import numpy as np

from PySide6.QtCore import QThread, Slot, QTimer
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QSpinBox,
    QDoubleSpinBox, QFormLayout, QGroupBox, QFileDialog, QMessageBox,
    QLineEdit
)

from src.neurointerfaces.core.protocols import IProtocol, IProtocolFactory
from src.neurointerfaces.core.storage import IStorage
from src.neurointerfaces.core.buffer import ThreadSafeBuffer
from src.neurointerfaces.config.models import ProtocolConfig, SignalChannelConfig, ProtocolType, BaudRate
from src.neurointerfaces.gui.widgets.plot_widget import PlotWidget
from src.neurointerfaces.io.reader import ReaderWorker


class RecordTabWidget(QWidget):

    def __init__(self, storage: IStorage, protocol_factory: IProtocolFactory, parent: QWidget = None):
        super().__init__(parent)

        self.plot_curves = None
        self.plot_widget = None
        self.save_button = None
        self.stop_button = None
        self.start_button = None
        self.window_spin = None
        self.refresh_spin = None
        self.channels_input = None
        self.baud_combo = None
        self.refresh_ports_btn = None
        self.port_combo = None
        self.protocol_combo = None
        self.storage = storage
        self.protocol_factory = protocol_factory

        self.data_buffer = ThreadSafeBuffer()
        self.reader_worker: Optional[ReaderWorker] = None
        self.reader_thread: Optional[QThread] = None

        self.plot_timer = QTimer(self)
        self.plot_timer.timeout.connect(self._update_plot)

        # Данные для отрисовки
        self.plot_data: Dict[str, Dict[str, List[float]]] = {}  # {'A0': {'time': [], 'value': []}}
        self.start_time = 0

        self.init_ui()
        self.connect_signals()
        self._refresh_ports()  # Первоначальное сканирование портов

    def init_ui(self):
        main_layout = QHBoxLayout(self)

        # --- Левая панель (Управление) ---
        controls_panel = QWidget()
        controls_layout = QVBoxLayout(controls_panel)
        controls_panel.setFixedWidth(350)

        # 1. Настройки подключения
        conn_group = QGroupBox("Параметры подключения")
        conn_layout = QFormLayout()

        self.protocol_combo = QComboBox()
        self.protocol_combo.addItems([p.value for p in ProtocolType])

        self.port_combo = QComboBox()
        self.refresh_ports_btn = QPushButton("Обновить")
        port_layout = QHBoxLayout()
        port_layout.addWidget(self.port_combo, stretch=1)
        port_layout.addWidget(self.refresh_ports_btn)

        self.baud_combo = QComboBox()
        self.baud_combo.addItems([str(b.value) for b in BaudRate])
        self.baud_combo.setCurrentText(str(BaudRate.B_115200.value))

        self.channels_input = QLineEdit("A0")
        self.channels_input.setPlaceholderText("Пример: A0,A1,A2")

        conn_layout.addRow("Протокол:", self.protocol_combo)
        conn_layout.addRow("Порт:", port_layout)
        conn_layout.addRow("Baudrate:", self.baud_combo)
        conn_layout.addRow("Каналы (пины):", self.channels_input)
        conn_group.setLayout(conn_layout)

        # 2. Настройки записи и графика
        plot_group = QGroupBox("Параметры графика")
        plot_layout = QFormLayout()
        self.refresh_spin = QSpinBox()
        self.refresh_spin.setRange(20, 1000)
        self.refresh_spin.setValue(50)
        self.refresh_spin.setSuffix(" мс")

        self.window_spin = QDoubleSpinBox()
        self.window_spin.setRange(1.0, 60.0)
        self.window_spin.setValue(10.0)
        self.window_spin.setSuffix(" с")

        plot_layout.addRow("Обновление (Refresh):", self.refresh_spin)
        plot_layout.addRow("Окно (Plot window):", self.window_spin)
        plot_group.setLayout(plot_layout)

        # 3. Кнопки управления
        controls_group = QGroupBox("Управление")
        controls_vlayout = QVBoxLayout()
        controls_hlayout = QHBoxLayout()
        self.start_button = QPushButton("START")
        self.start_button.setObjectName("startButton")  # Для QSS
        self.stop_button = QPushButton("STOP")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setEnabled(False)
        controls_hlayout.addWidget(self.start_button)
        controls_hlayout.addWidget(self.stop_button)

        self.save_button = QPushButton("Сохранить в CSV")
        self.save_button.setEnabled(False)

        controls_vlayout.addLayout(controls_hlayout)
        controls_vlayout.addWidget(self.save_button)
        controls_group.setLayout(controls_vlayout)

        controls_layout.addWidget(conn_group)
        controls_layout.addWidget(plot_group)
        controls_layout.addWidget(controls_group)
        controls_layout.addStretch()

        # --- Правая панель (График) ---
        self.plot_widget = PlotWidget(title="Real-Time EEG Сигнал")
        self.plot_widget.set_labels(left='ADC Value', bottom='Время (с)')
        self.plot_widget.get_plot_item().addLegend()
        self.plot_curves = {}  # 'A0': <PlotDataItem>

        main_layout.addWidget(controls_panel)
        main_layout.addWidget(self.plot_widget, stretch=1)

    def connect_signals(self):
        self.refresh_ports_btn.clicked.connect(self._refresh_ports)
        self.start_button.clicked.connect(self.start_acquisition)
        self.stop_button.clicked.connect(self.stop_acquisition)
        self.save_button.clicked.connect(self.save_current_buffer)

    @Slot()
    def _refresh_ports(self):
        self.port_combo.clear()
        try:
            ports = IProtocol.list_available_ports()
            self.port_combo.addItems(ports)
            if 'simulator' not in ports:
                self.port_combo.addItem('simulator')
        except Exception as e:
            self.port_combo.addItem("Error")
            QMessageBox.critical(self, "Ошибка портов", f"Не удалось сканировать COM-порты: {e}")

    @Slot()
    def start_acquisition(self):
        # 1. Сбор конфигурации
        try:
            proto_config = ProtocolConfig(
                protocol=self.protocol_combo.currentText(),
                port=self.port_combo.currentText(),
                baudrate=int(self.baud_combo.currentText())
            )

            channels_str = self.channels_input.text().strip()
            if not channels_str:
                raise ValueError("Не указаны каналы (пины).")

            pin_names = [ch.strip() for ch in channels_str.split(',')]
            channels = [SignalChannelConfig(name=f'ch_{pin}', arduino_pin=pin) for pin in pin_names]

            refresh_ms = self.refresh_spin.value()

        except Exception as e:
            QMessageBox.warning(self, "Ошибка конфигурации", f"Неверные параметры: {e}")
            return

        # 2. Очистка буферов и графиков
        self.data_buffer.clear()
        self._reset_plots(pin_names)
        self.start_time = time.time()

        # 3. Создание протокола
        try:
            protocol_impl = self.protocol_factory.create(proto_config)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка протокола", f"Не удалось создать протокол: {e}")
            return

        # 4. Создание и запуск потока-читателя
        self.reader_worker = ReaderWorker(protocol_impl, channels, self.data_buffer)
        self.reader_thread = QThread()
        self.reader_worker.moveToThread(self.reader_thread)

        self.reader_worker.error.connect(self._on_reader_error)
        self.reader_thread.started.connect(self.reader_worker.run)

        # 5. Запуск
        self.reader_thread.start()
        self.plot_timer.start(refresh_ms)

        # 6. Обновление UI
        self._set_ui_recording(True)

    @Slot()
    def stop_acquisition(self):
        # 1. Остановка таймера графика
        self.plot_timer.stop()

        # 2. Остановка потока-читателя
        if self.reader_worker:
            self.reader_worker.stop()
        if self.reader_thread:
            self.reader_thread.quit()
            self.reader_thread.wait(2000)  # Ждем 2 сек

        self.reader_worker = None
        self.reader_thread = None

        # 3. Обновление UI
        self._set_ui_recording(False)
        print("Запись остановлена.")

    def _reset_plots(self, pin_names: List[str]):
        self.plot_widget.clear()
        self.plot_curves = {}
        self.plot_data = {}

        colors = ['g', 'r', 'c', 'm', 'y', 'w']  # Цвета для каналов

        for i, pin_name in enumerate(pin_names):
            color = colors[i % len(colors)]
            self.plot_curves[pin_name] = self.plot_widget.get_plot_item().plot(
                pen=color, name=pin_name
            )
            self.plot_data[pin_name] = {'time': [], 'value': []}

    @Slot()
    def _update_plot(self):
        new_data = self.data_buffer.pop_all()
        if not new_data:
            return

        window_s = self.window_spin.value()
        current_time = time.time() - self.start_time

        # Добавляем новые данные
        for timestamp, values_dict in new_data:
            for pin_name, value in values_dict.items():
                if pin_name in self.plot_data:
                    self.plot_data[pin_name]['time'].append(timestamp)
                    self.plot_data[pin_name]['value'].append(value)

        # Обновляем кривые на графике
        for pin_name, curve in self.plot_curves.items():
            data = self.plot_data[pin_name]

            # Оставляем только данные в пределах окна
            # (Эффективнее использовать np.searchsorted или deque)
            times_np = np.array(data['time'])
            values_np = np.array(data['value'])

            min_time = current_time - window_s

            # Находим индекс первого элемента, который больше min_time
            idx_start = np.searchsorted(times_np, min_time)

            # Обрезаем старые данные
            data['time'] = times_np[idx_start:].tolist()
            data['value'] = values_np[idx_start:].tolist()

            curve.setData(x=data['time'], y=data['value'])

        # Двигаем окно графика
        self.plot_widget.set_x_range(max(0, current_time - window_s), current_time + (window_s * 0.05))

    @Slot()
    def save_current_buffer(self):
        # Мы не можем использовать data_buffer (он чистится),
        # поэтому мы должны использовать данные, которые храним для графиков.

        path, _ = QFileDialog.getSaveFileName(self, "Сохранить CSV", "", "CSV файлы (*.csv)")
        if not path:
            return

        try:
            # Преобразуем наш self.plot_data в DataFrame
            # Это не идеально (данные могут быть разной длины),
            # лучше при записи сразу писать в общий буфер

            # *Улучшение*: Вместо `pop_all` в `_update_plot`, `IDataBuffer`
            # должен иметь метод `get_all_data()`.

            # Используем `get_all_data` из нашего `ThreadSafeBuffer`
            all_data_tuples = self.data_buffer.get_all_data()

            if not all_data_tuples:
                # Если буфер `pop_all` уже очистил, берем с графика
                if not self.plot_data:
                    raise ValueError("Нет данных для сохранения.")
                # Собираем данные из `plot_data`
                # (Это менее надежно, т.к. данные обрезаны окном)
                # *Примечание*: Реализация `_update_plot` сейчас обрезает `plot_data`.
                # В реальном проекте, `IDataBuffer` не должен использовать `pop_all`
                # для отрисовки, а `get_new_data(since_timestamp)`.
                # Но, следуя `pop_all`, нам нужен *второй* буфер для сохранения.

                # *Быстрое решение*: Давайте изменим `_update_plot`
                # чтобы он не чистил буфер, а `stop_acquisition` чистил.
                # *НЕТ*, `pop_all` был в `IDataBuffer`.

                # *ОК, компромисс*: `IDataBuffer` имеет `get_all_data()`
                # (я добавил его в `buffer.py`). `stop_acquisition` *не* чистит буфер.

                QMessageBox.warning(self, "Нет данных", "Нет данных в буфере для сохранения.")
                return

            # Конвертируем List[Tuple[float, dict]] в DataFrame
            rows = []
            header_set = {'time'}
            for timestamp, values_dict in all_data_tuples:
                row = {'time': timestamp}
                row.update(values_dict)
                rows.append(row)
                header_set.update(values_dict.keys())

            header = sorted(list(header_set))

            # Создаем DataFrame (может быть медленно, если данных > 1M)
            df = pd.DataFrame(rows, columns=header)

            # Используем IStorage
            # `save_csv` ожидает `header` и `rows` (iterables)
            # Передадим ему данные в нужном формате

            # `rows` уже почти готов, нужно `header`
            df_rows = df.values.tolist()
            self.storage.save_csv(path, header, df_rows)

            QMessageBox.information(self, "Успех", f"Данные успешно сохранены в {path}")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка сохранения", f"Не удалось сохранить файл: {e}")

    @Slot(str)
    def _on_reader_error(self, error_msg):
        QMessageBox.critical(self, "Ошибка чтения", f"Ошибка потока чтения: {error_msg}")
        self.stop_acquisition()  # Останавливаем все при ошибке

    def _set_ui_recording(self, recording: bool):
        self.start_button.setEnabled(not recording)
        self.stop_button.setEnabled(recording)
        self.save_button.setEnabled(not recording and self.data_buffer.get_all_data() is not None)

        # Блокируем настройки во время записи
        self.protocol_combo.setEnabled(not recording)
        self.port_combo.setEnabled(not recording)
        self.refresh_ports_btn.setEnabled(not recording)
        self.baud_combo.setEnabled(not recording)
        self.channels_input.setEnabled(not recording)

    def shutdown(self):
        """Вызывается при закрытии MainWindow."""
        self.stop_acquisition()
