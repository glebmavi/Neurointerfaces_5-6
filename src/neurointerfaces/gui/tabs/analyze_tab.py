from typing import Optional
import numpy as np

from PySide6.QtCore import QObject, Signal, QThread, Slot
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QAbstractItemView,
    QTableWidgetItem, QComboBox, QFormLayout, QGroupBox, QFileDialog,
    QMessageBox, QLabel
)

from src.neurointerfaces.core.storage import IStorage
from src.neurointerfaces.processing.preprocessors import IPreprocessor
from src.neurointerfaces.processing.filters import IFilter, NotchFilter
from src.neurointerfaces.processing.transforms import SpectralTransformer
from src.neurointerfaces.processing.feature_calc import IFeatureCalculator
from src.neurointerfaces.gui.widgets.plot_widget import PlotWidget
from src.neurointerfaces.config.models import BrainWave, bands_map


class AnalysisWorker(QObject):
    """
    Воркер для выполнения тяжелых вычислений анализа в отдельном потоке.
    """
    # Сигналы: (raw_df, clean_df, freqs, psd, features_dict)
    analysis_complete = Signal(object, object, object, object, dict)
    analysis_error = Signal(str)

    def __init__(self,
                 storage: IStorage,
                 preprocessor: IPreprocessor,
                 bandpass_filter: IFilter,
                 broad_bandpass_filter: IFilter,
                 notch_filter: NotchFilter,
                 transformer: SpectralTransformer,
                 feature_calc: IFeatureCalculator,
                 file_path: str,
                 time_col: str,
                 signal_col: str,
                 band: tuple[float, float]):
        super().__init__()
        self.storage = storage
        self.preprocessor = preprocessor
        self.bandpass_filter = bandpass_filter
        self.broad_bandpass_filter = broad_bandpass_filter
        self.notch_filter = notch_filter
        self.transformer = transformer
        self.feature_calc = feature_calc

        self.file_path = file_path
        self.time_col = time_col
        self.signal_col = signal_col
        self.band = band
        self.is_running = True

    @Slot()
    def run(self):
        try:
            # 1. Загрузка данных
            df = self.storage.load_csv_columns(
                self.file_path, [self.time_col, self.signal_col]
            )
            if not self.is_running: return

            # 2. Предобработка
            df = self.preprocessor.interpolate(df, self.signal_col)
            # Удаляем выбросы только из сигнала
            df[self.signal_col] = self.preprocessor.remove_spikes(
                df[self.signal_col].values, threshold=5.0
            )
            if not self.is_running: return

            raw_data = df.copy()
            signal = df[self.signal_col].values
            time_v = df[self.time_col].values

            # 3. Определение Fs (частоты дискретизации)
            fs = float(1.0 / np.mean(np.diff(time_v)))
            if np.isnan(fs) or fs <= 0:
                raise ValueError("Не удалось определить частоту дискретизации (Fs) из временного столбца.")

            # 4. Фильтрация
            # Notch filter at 50 Hz
            self.notch_filter.configure(50.0, fs)
            signal = self.notch_filter.apply(signal)

            # Broad bandpass 1-40 Hz # TODO: Why 1-40?
            self.broad_bandpass_filter.configure(1.0, 40.0, fs)
            signal = self.broad_bandpass_filter.apply(signal)

            # Target bandpass
            self.bandpass_filter.configure(float(self.band[0]), float(self.band[1]), fs)
            filtered_signal = self.bandpass_filter.apply(signal)
            df['filtered'] = filtered_signal
            if not self.is_running: return

            # 5. Вычисление спектра (Welch)
            freqs, psd = self.transformer.compute_welch(filtered_signal, fs=fs)
            if not self.is_running: return

            # 6. Вычисление мощности
            abs_power = self.feature_calc.absolute_power(freqs, psd, self.band)
            rel_power = self.feature_calc.relative_power(freqs, psd, self.band)

            features = {
                "fs": fs,
                "band": f"{self.band[0]}-{self.band[1]} Hz",
                "abs_power": abs_power,
                "rel_power": rel_power
            }

            if self.is_running:
                self.analysis_complete.emit(raw_data, df, freqs, psd, features)

        except Exception as e:
            self.analysis_error.emit(str(e))

    def stop(self):
        self.is_running = False


class AnalysisTabWidget(QWidget):

    def __init__(self,
                 storage: IStorage,
                 preprocessor: IPreprocessor,
                 bandpass_filter: IFilter,
                 broad_bandpass_filter: IFilter,
                 notch_filter: NotchFilter,
                 transformer: SpectralTransformer,
                 feature_calc: IFeatureCalculator,
                 parent: QWidget = None):
        super().__init__(parent)

        self.clean_plot = None
        self.spectrum_plot = None
        self.raw_plot = None
        self.rel_power_label = None
        self.abs_power_label = None
        self.fs_label = None
        self.run_analysis_button = None
        self.band_combo = None
        self.preview_table = None
        self.load_button = None
        self.time_col_combo = None
        self.signal_col_combo = None
        self.storage = storage
        self.preprocessor = preprocessor
        self.bandpass_filter = bandpass_filter
        self.broad_bandpass_filter = broad_bandpass_filter
        self.notch_filter = notch_filter
        self.transformer = transformer
        self.feature_calc = feature_calc

        self.current_file_path: Optional[str] = None
        self.worker_thread: Optional[QThread] = None
        self.worker: Optional[AnalysisWorker] = None

        self.init_ui()
        self.connect_signals()

    def init_ui(self):
        main_layout = QHBoxLayout(self)

        # --- Левая панель (Управление) ---
        controls_panel = QWidget()
        controls_layout = QVBoxLayout(controls_panel)
        controls_panel.setFixedWidth(350)

        # 1. Загрузка
        load_group = QGroupBox("1. Загрузка данных")
        load_layout = QVBoxLayout()
        self.load_button = QPushButton("Импорт CSV файла...")
        self.preview_table = QTableWidget(5, 3)  # 5 строк превью
        self.preview_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        load_layout.addWidget(self.load_button)
        load_layout.addWidget(self.preview_table)
        load_group.setLayout(load_layout)

        # 2. Выбор столбцов
        cols_group = QGroupBox("2. Выбор столбцов")
        cols_layout = QFormLayout()
        self.time_col_combo = QComboBox()
        self.signal_col_combo = QComboBox()
        cols_layout.addRow("Столбец времени (Time):", self.time_col_combo)
        cols_layout.addRow("Столбец сигнала (Signal):", self.signal_col_combo)
        cols_group.setLayout(cols_layout)

        # 3. Параметры анализа
        params_group = QGroupBox("3. Параметры анализа")
        params_layout = QFormLayout()
        self.band_combo = QComboBox()
        self.band_combo.addItems([b.value for b in BrainWave])
        self.run_analysis_button = QPushButton("🚀 Запустить анализ")
        self.run_analysis_button.setEnabled(False)
        params_layout.addRow("Ритм (Band):", self.band_combo)
        params_layout.addRow(self.run_analysis_button)
        params_group.setLayout(params_layout)

        # 4. Результаты
        results_group = QGroupBox("4. Результаты")
        results_layout = QFormLayout()
        self.fs_label = QLabel("Fs: -")
        self.abs_power_label = QLabel("Абс. мощность: -")
        self.rel_power_label = QLabel("Отн. мощность: -")
        results_layout.addRow(self.fs_label)
        results_layout.addRow(self.abs_power_label)
        results_layout.addRow(self.rel_power_label)
        results_group.setLayout(results_layout)

        controls_layout.addWidget(load_group)
        controls_layout.addWidget(cols_group)
        controls_layout.addWidget(params_group)
        controls_layout.addWidget(results_group)
        controls_layout.addStretch()

        # --- Правая панель (Графики) ---
        plots_panel = QWidget()
        plots_layout = QVBoxLayout(plots_panel)

        self.raw_plot = PlotWidget(title="Исходный сигнал")
        self.clean_plot = PlotWidget(title="Очищенный и отфильтрованный сигнал")
        self.spectrum_plot = PlotWidget(title="Спектр мощности (Welch)")
        self.spectrum_plot.get_plot_item().setLogMode(x=False, y=True)
        self.spectrum_plot.set_labels(left='Мощность (V^2/Hz)', bottom='Частота (Hz)')

        plots_layout.addWidget(self.raw_plot)
        plots_layout.addWidget(self.clean_plot)
        plots_layout.addWidget(self.spectrum_plot)

        main_layout.addWidget(controls_panel)
        main_layout.addWidget(plots_panel, stretch=1)

    def connect_signals(self):
        self.load_button.clicked.connect(self._on_load_csv)
        self.run_analysis_button.clicked.connect(self.run_analysis)

    @Slot()
    def _on_load_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть CSV", "", "CSV файлы (*.csv)")
        if not path:
            return

        try:
            header, data = self.storage.load_csv_preview(path, nrows=5)
            if not header:
                raise ValueError("Файл пуст или не удалось прочитать заголовок.")

            self.current_file_path = path

            # Обновление таблицы превью
            self.preview_table.clear()
            self.preview_table.setRowCount(len(data))
            self.preview_table.setColumnCount(len(header))
            self.preview_table.setHorizontalHeaderLabels(header)

            for i, row in enumerate(data):
                for j, item in enumerate(row):
                    self.preview_table.setItem(i, j, QTableWidgetItem(str(item)))
            self.preview_table.resizeColumnsToContents()

            # Обновление ComboBox'ов
            self.time_col_combo.clear()
            self.signal_col_combo.clear()
            self.time_col_combo.addItems(header)
            self.signal_col_combo.addItems(header)

            # Попытка угадать столбцы
            for i, col in enumerate(header):
                col_lower = col.lower()
                if 'time' in col_lower:
                    self.time_col_combo.setCurrentIndex(i)
                if 'signal' in col_lower or 'alpha' in col_lower or 'beta' in col_lower or 'a0' in col_lower:
                    self.signal_col_combo.setCurrentIndex(i)

            self.run_analysis_button.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка загрузки", f"Не удалось загрузить превью файла: {e}")
            self.current_file_path = None
            self.run_analysis_button.setEnabled(False)

    @Slot()
    def run_analysis(self):
        if not self.current_file_path:
            QMessageBox.warning(self, "Ошибка", "Сначала загрузите CSV файл.")
            return

        # Останавливаем предыдущий воркер, если он был
        self.shutdown()

        time_col = self.time_col_combo.currentText()
        signal_col = self.signal_col_combo.currentText()
        band_str = self.band_combo.currentText()
        band = bands_map.get(band_str, (8, 13))

        # Создаем воркер и поток
        self.worker = AnalysisWorker(
            self.storage, self.preprocessor, self.bandpass_filter,
            self.broad_bandpass_filter, self.notch_filter,
            self.transformer, self.feature_calc,
            self.current_file_path, time_col, signal_col, band
        )
        self.worker_thread = QThread()
        self.worker.moveToThread(self.worker_thread)

        # Подключаем сигналы
        self.worker_thread.started.connect(self.worker.run)
        self.worker.analysis_complete.connect(self._on_analysis_complete)
        self.worker.analysis_error.connect(self._on_analysis_error)
        self.worker.analysis_complete.connect(self.worker_thread.quit)
        self.worker.analysis_error.connect(self.worker_thread.quit)
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)

        self.run_analysis_button.setText("Обработка...")
        self.run_analysis_button.setEnabled(False)
        self.worker_thread.start()

    @Slot(object, object, object, object, dict)
    def _on_analysis_complete(self, raw_data, clean_data, freqs, psd, features):
        self.run_analysis_button.setText("🚀 Запустить анализ")
        self.run_analysis_button.setEnabled(True)

        time_col = self.time_col_combo.currentText()
        signal_col = self.signal_col_combo.currentText()

        # Отображение графиков
        self.raw_plot.plot_timeseries(raw_data[time_col], raw_data[signal_col], pen='r')
        self.clean_plot.plot_timeseries(clean_data[time_col], clean_data['filtered'], pen='g')
        self.spectrum_plot.plot_timeseries(freqs, psd, pen='c')

        # Отображение результатов
        self.fs_label.setText(f"Fs: {features.get('fs', 0):.2f} Hz")
        self.abs_power_label.setText(f"Абс. мощность: {features.get('abs_power', 0):.2e}")
        self.rel_power_label.setText(f"Отн. мощность: {features.get('rel_power', 0):.3f}")

    @Slot(str)
    def _on_analysis_error(self, error_msg):
        self.run_analysis_button.setText("🚀 Запустить анализ")
        self.run_analysis_button.setEnabled(True)
        QMessageBox.critical(self, "Ошибка анализа", f"Произошла ошибка: {error_msg}")

    def shutdown(self):
        """Останавливает активный поток анализа."""
        if self.worker:
            self.worker.stop()

        if self.worker_thread:
            try:
                if self.worker_thread.isRunning():
                    self.worker_thread.quit()
                    self.worker_thread.wait(2000)
            except RuntimeError:
                pass  # thread already deleted

        # ALWAYS reset references
        self.worker = None
        self.worker_thread = None
