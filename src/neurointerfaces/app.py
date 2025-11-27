import sys
import os
from PySide6.QtWidgets import QApplication

from src.neurointerfaces.gui.main_window import MainWindow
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

    # 5. Создание и запуск главного окна
    try:
        window = MainWindow(
            record_services=record_services,
            analysis_services=analysis_services
        )
        window.show()
    except Exception as e:
        print(f"Ошибка при инициализации MainWindow: {e}")
        # В реальном приложении здесь должен быть QErrorMessage
        sys.exit(1)

    # 6. Загрузка стилей
    try:
        # Определение пути к файлу стилей
        # Это предполагает, что app.py запускается из корня проекта,
        # или что 'src/neurointerfaces/gui/styles.qss' находится в CWD.
        # Более надежный способ:
        script_dir = os.path.dirname(os.path.realpath(__file__))
        style_path = os.path.join(script_dir, 'gui', 'styles.qss')

        if not os.path.exists(style_path):
            print(f"Warning: Файл стилей не найден по пути: {style_path}")
            # Попробуем найти относительно CWD, если запуск из корня
            style_path = "src/neurointerfaces/gui/styles.qss"

        if os.path.exists(style_path):
            with open(style_path, 'r') as f:
                app.setStyleSheet(f.read())
        else:
            print(f"Warning: Не удалось загрузить файл стилей. Путь не найден.")

    except Exception as e:
        print(f"Ошибка загрузки QSS: {e}")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()