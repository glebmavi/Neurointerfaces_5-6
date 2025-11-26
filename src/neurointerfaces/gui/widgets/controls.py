# UI-элементы для управления (start/stop, sliders)
# (Вся логика UI-элементов была встроена напрямую
# во вкладки `record_tab.py` и `analyze_tab.py`
# для упрощения. Этот файл можно использовать
# для создания кастомных виджетов, если потребуется.)

from PySide6.QtWidgets import QPushButton # TODO: Unresolved reference 'QPushButton'

class StartButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("START", parent)
        self.setObjectName("startButton")

class StopButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("STOP", parent)
        self.setObjectName("stopButton")
        self.setEnabled(False)