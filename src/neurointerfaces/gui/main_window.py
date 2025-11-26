from abc import ABC, abstractmethod
from PySide6.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget


class IMainWindow(ABC):
    @abstractmethod
    def show(self) -> None:
        pass

    @abstractmethod
    def close(self) -> None:
        pass


class MainWindow(QMainWindow, IMainWindow, ABC):
    def __init__(self, record_services: dict, analysis_services: dict, parent: QWidget = None):
        super().__init__(parent)

        # Импортируем вкладки здесь, чтобы избежать циклических импортов
        from src.neurointerfaces.gui.tabs.record_tab import RecordTabWidget
        from src.neurointerfaces.gui.tabs.analyze_tab import AnalysisTabWidget

        self.setWindowTitle("NeuroInterfaces v1.0")
        self.setGeometry(100, 100, 1200, 800)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.tab_widget = QTabWidget()
        self.layout.addWidget(self.tab_widget)

        # Создание вкладок и передача им необходимых сервисов
        self.record_tab = RecordTabWidget(
            storage=record_services.get("storage"),
            protocol_factory=record_services.get("protocol_factory")
        )
        self.analysis_tab = AnalysisTabWidget(
            storage=analysis_services.get("storage"),
            preprocessor=analysis_services.get("preprocessor"),
            bandpass_filter=analysis_services.get("filter"),
            transformer=analysis_services.get("transformer"),
            feature_calc=analysis_services.get("feature_calc")
        )

        self.tab_widget.addTab(self.record_tab, "🔴 Запись")
        self.tab_widget.addTab(self.analysis_tab, "📊 Анализ")

        # При закрытии окна мы должны убедиться, что все потоки остановлены
        self.closing = False

    def closeEvent(self, event):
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