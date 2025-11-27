from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget, QPushButton, QHBoxLayout


class MainWindow(QMainWindow):
    def __init__(self, record_services: dict, analysis_services: dict, theme_manager, parent: QWidget = None):
        super().__init__(parent)

        # Импортируем вкладки здесь, чтобы избежать циклических импортов
        from src.neurointerfaces.gui.tabs.record_tab import RecordTabWidget
        from src.neurointerfaces.gui.tabs.analyze_tab import AnalysisTabWidget

        self.theme_manager = theme_manager
        self.setWindowTitle("NeuroInterfaces v1.0")
        self.setGeometry(100, 100, 1200, 800)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Хедер с изменением темы
        self._create_header()

        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)

        # Создание вкладок и передача им необходимых сервисов
        self.record_tab = RecordTabWidget(
            storage=record_services.get("storage"),
            protocol_factory=record_services.get("protocol_factory")
        )
        self.analysis_tab = AnalysisTabWidget(
            storage=analysis_services.get("storage"),
            preprocessor=analysis_services.get("preprocessor"),
            bandpass_filter=analysis_services.get("filter"),
            broad_bandpass_filter=analysis_services.get("broad_filter"),
            notch_filter=analysis_services.get("notch_filter"),
            transformer=analysis_services.get("transformer"),
            feature_calc=analysis_services.get("feature_calc")
        )

        self.tab_widget.addTab(self.record_tab, "🔴 Запись")
        self.tab_widget.addTab(self.analysis_tab, "📊 Анализ")

        # При закрытии окна мы должны убедиться, что все потоки остановлены
        self.closing = False

    def _create_header(self):
        """оздание хедера с изменением темы."""
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(16, 8, 16, 8)

        # Кнопку на право
        header_layout.addStretch()

        # Кнопка темы
        self.theme_toggle_btn = QPushButton()
        self.theme_toggle_btn.setObjectName("themeToggleButton")
        self._update_theme_button_text()
        self.theme_toggle_btn.clicked.connect(self._on_theme_toggle)
        self.theme_toggle_btn.setFixedHeight(36)
        header_layout.addWidget(self.theme_toggle_btn)

        self.main_layout.addWidget(header_widget)

    def _update_theme_button_text(self):
        """Изменение текста кнопки."""
        from src.neurointerfaces.gui.theme_manager import Theme
        if self.theme_manager.current_theme == Theme.DARK:
            self.theme_toggle_btn.setText("☀️ Light")
        else:
            self.theme_toggle_btn.setText("🌙 Dark")

    def _on_theme_toggle(self):
        """Нажатие на кнопку."""
        self.theme_manager.toggle_theme()
        self._update_theme_button_text()

    def closeEvent(self, event: QCloseEvent) -> None:
        """Переопределяем событие закрытия окна."""
        if not self.closing:
            self.closing = True
            print("Завершение работы...")
            # Говорим вкладке "Запись" остановить все активные потоки
            self.record_tab.shutdown()
            # Говорим вкладке "Анализ" остановить все активные потоки
            self.analysis_tab.shutdown()
            print("Потоки остановлены. Выход.")
        event.accept()