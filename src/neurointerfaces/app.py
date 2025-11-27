import sys
from PySide6.QtWidgets import QApplication

from src.neurointerfaces.gui.main_window import MainWindow
from src.neurointerfaces.gui.theme_manager import ThemeManager
from src.neurointerfaces.core.storage import PandasStorage
from src.neurointerfaces.core.protocols import ProtocolFactory
from src.neurointerfaces.processing.preprocessors import DataPreprocessor
from src.neurointerfaces.processing.filters import BandpassFilter, NotchFilter
from src.neurointerfaces.processing.transforms import SpectralTransformer
from src.neurointerfaces.processing.feature_calc import FeatureCalculator


def main():
    """
    Главная точка входа в приложение.
    Инициализирует все зависимости и запускает MainWindow.
    """
    app = QApplication(sys.argv)

    # 1. Инициализация основных сервисов
    storage = PandasStorage()
    protocol_factory = ProtocolFactory()

    # 2. Инициализация сервисов анализа
    preprocessor = DataPreprocessor()
    b_filter = BandpassFilter()
    notch_filter = NotchFilter()
    transformer = SpectralTransformer()
    feature_calc = FeatureCalculator()

    # 3. Сборка зависимостей для вкладки анализа
    analysis_services = {
        "storage": storage,
        "preprocessor": preprocessor,
        "filter": b_filter,
        "broad_filter": b_filter,
        "notch_filter": notch_filter,
        "transformer": transformer,
        "feature_calc": feature_calc
    }

    # 4. Сборка зависимостей для вкладки записи
    record_services = {
        "storage": storage,
        "protocol_factory": protocol_factory
    }

    theme_manager = ThemeManager()

    try:
        window = MainWindow(
            record_services=record_services,
            analysis_services=analysis_services,
            theme_manager=theme_manager
        )

        # Применение темы
        theme_manager.apply_theme()

        window.show()
    except Exception as e:
        print(f"Ошибка при инициализации MainWindow: {e}")
        # В реальном приложении здесь должен быть QErrorMessage
        sys.exit(1)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()