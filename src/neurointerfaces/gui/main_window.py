from PySide6.QtWidgets import QMainWindow, QTabWidget, QPushButton
from PySide6.QtCore import Qt

from src.neurointerfaces.gui.tabs.record_tab import RecordTabWidget
from src.neurointerfaces.gui.tabs.analyze_tab import AnalysisTabWidget
from src.neurointerfaces.gui.theme_manager import ThemeManager


class MainWindow(QMainWindow):
    def __init__(self, record_services, analysis_services, theme_manager: ThemeManager):
        super().__init__()
        self.setWindowTitle("NeuroInterfaces")
        self.theme_manager = theme_manager

        # Central widget: QTabWidget
        self.tab_widget = QTabWidget()

        # Record Tab
        self.record_tab = RecordTabWidget(
            storage=record_services["storage"],
            protocol_factory=record_services["protocol_factory"]
        )

        # Analysis Tab
        self.analysis_tab = AnalysisTabWidget(
            storage=analysis_services["storage"],
            preprocessor=analysis_services["preprocessor"],
            bandpass_filter=analysis_services["filter"],
            broad_bandpass_filter=analysis_services["broad_filter"],
            notch_filter=analysis_services["notch_filter"],
            transformer=analysis_services["transformer"],
            feature_calc=analysis_services["feature_calc"]
        )

        self.tab_widget.addTab(self.record_tab, "🔴 Запись")
        self.tab_widget.addTab(self.analysis_tab, "📊 Анализ")

        # Theme Toggle Button
        self.theme_toggle_button = QPushButton()
        self.theme_toggle_button.setObjectName("themeToggleButton")
        self._update_theme_button_text()
        self.theme_toggle_button.clicked.connect(self._on_theme_toggle)

        # Place the theme toggle button in the top-right corner of the tab bar
        self.tab_widget.setCornerWidget(self.theme_toggle_button, Qt.Corner.TopRightCorner)

        self.setCentralWidget(self.tab_widget)

    def _update_theme_button_text(self):
        """Изменение текста кнопки."""
        from src.neurointerfaces.gui.theme_manager import Theme
        if self.theme_manager.current_theme == Theme.DARK:
            self.theme_toggle_button.setText("☀️")
        else:
            self.theme_toggle_button.setText("🌙")

    def _on_theme_toggle(self):
        """Нажатие на кнопку."""
        self.theme_manager.toggle_theme()
        self._update_theme_button_text()

    def closeEvent(self, event):
        self.record_tab.shutdown()
        self.analysis_tab.shutdown()
        super().closeEvent(event)