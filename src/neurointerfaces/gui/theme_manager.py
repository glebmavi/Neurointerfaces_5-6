# src/neurointerfaces/gui/theme_manager.py
from enum import Enum
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QObject, Signal


class Theme(Enum):
    DARK = "dark"
    LIGHT = "light"


class ThemeManager(QObject):
    """Manages application themes with light/dark mode support."""

    theme_changed = Signal(Theme)

    def __init__(self):
        super().__init__()
        self._current_theme = Theme.DARK

    @property
    def current_theme(self) -> Theme:
        return self._current_theme

    def toggle_theme(self):
        """Toggle between light and dark themes."""
        if self._current_theme == Theme.DARK:
            self.set_theme(Theme.LIGHT)
        else:
            self.set_theme(Theme.DARK)

    def set_theme(self, theme: Theme):
        """Set the application theme."""
        if self._current_theme != theme:
            self._current_theme = theme
            self.apply_theme()
            self.theme_changed.emit(theme)

    def apply_theme(self):
        """Apply the current theme to the application."""
        app = QApplication.instance()
        if app:
            stylesheet = self._get_dark_stylesheet() if self._current_theme == Theme.DARK else self._get_light_stylesheet()
            app.setStyleSheet(stylesheet)

    def _get_dark_stylesheet(self) -> str:
        """Modern dark theme with glassmorphism effects."""
        return """
/* ========================================
   DARK THEME - Modern & Professional
   ======================================== */

* {
    font-family: 'Segoe UI', 'San Francisco', 'Helvetica Neue', Arial, sans-serif;
}

/* Main Window & Base Widgets */
QMainWindow, QWidget {
    background-color: #1a1a1a;
    color: #e8e8e8;
}

/* Tab Widget */
QTabWidget::pane {
    border: none;
    background-color: #1e1e1e;
    border-radius: 8px;
}

QTabBar::tab {
    background: rgba(45, 45, 45, 0.6);
    color: #b0b0b0;
    border: none;
    padding: 12px 24px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-size: 11pt;
    font-weight: 500;
    transition: all 0.3s ease;
}

QTabBar::tab:selected {
    background: #1e1e1e;
    color: #ffffff;
    font-weight: 600;
    border-bottom: 3px solid #0d7377;
}

QTabBar::tab:!selected:hover {
    background: rgba(60, 60, 60, 0.8);
    color: #e0e0e0;
}

/* Group Box */
QGroupBox {
    background: rgba(30, 30, 30, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    margin-top: 16px;
    padding-top: 24px;
    font-size: 11pt;
    font-weight: 600;
    color: #e8e8e8;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    left: 16px;
    top: 8px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #0d7377, stop:1 #14ffec);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    border-radius: 4px;
}

/* Labels */
QLabel {
    font-size: 10pt;
    padding: 4px;
    color: #d0d0d0;
}

/* Input Fields */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: rgba(45, 45, 45, 0.8);
    color: #e8e8e8;
    border: 2px solid rgba(255, 255, 255, 0.1);
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 10pt;
    selection-background-color: #0d7377;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #0d7377;
    background-color: rgba(50, 50, 50, 0.9);
}

QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover {
    border: 2px solid rgba(13, 115, 119, 0.5);
}

/* ComboBox Dropdown */
QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #b0b0b0;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #2d2d2d;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    selection-background-color: #0d7377;
    color: #e8e8e8;
    padding: 4px;
}

/* Buttons */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #3a3a3a, stop:1 #2d2d2d);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.15);
    padding: 10px 20px;
    border-radius: 8px;
    font-size: 10pt;
    font-weight: 600;
    min-height: 36px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #454545, stop:1 #383838);
    border: 1px solid rgba(255, 255, 255, 0.25);
}

QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #2a2a2a, stop:1 #1f1f1f);
    padding-top: 11px;
    padding-bottom: 9px;
}

QPushButton:disabled {
    background: rgba(45, 45, 45, 0.5);
    color: #666666;
    border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Start Button */
QPushButton[objectName="startButton"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #0d7377, stop:1 #0a9396);
    border: 1px solid #0d7377;
    color: #ffffff;
    font-weight: 700;
}

QPushButton[objectName="startButton"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #0a9396, stop:1 #14ffec);
    box-shadow: 0 4px 15px rgba(13, 115, 119, 0.4);
}

QPushButton[objectName="startButton"]:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #0a5c5f, stop:1 #087174);
}

/* Stop Button */
QPushButton[objectName="stopButton"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #c41e3a, stop:1 #e94560);
    border: 1px solid #c41e3a;
    color: #ffffff;
    font-weight: 700;
}

QPushButton[objectName="stopButton"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #e94560, stop:1 #ff6b6b);
    box-shadow: 0 4px 15px rgba(196, 30, 58, 0.4);
}

QPushButton[objectName="stopButton"]:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #a01628, stop:1 #c41e3a);
}

QPushButton[objectName="stopButton"]:disabled {
    background: rgba(196, 30, 58, 0.3);
    border: 1px solid rgba(196, 30, 58, 0.2);
    color: #666666;
}

/* Theme Toggle Button */
QPushButton[objectName="themeToggleButton"] {
    background: rgba(45, 45, 45, 0.8);
    border: 2px solid rgba(255, 255, 255, 0.15);
    border-radius: 20px;
    padding: 8px 16px;
    min-width: 80px;
}

QPushButton[objectName="themeToggleButton"]:hover {
    background: rgba(60, 60, 60, 0.9);
    border: 2px solid rgba(255, 255, 255, 0.25);
}

/* Table Widget */
QTableWidget {
    background-color: rgba(30, 30, 30, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    gridline-color: rgba(255, 255, 255, 0.05);
    color: #e8e8e8;
}

QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #3a3a3a, stop:1 #2d2d2d);
    color: #ffffff;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #0d7377;
    font-weight: 600;
    font-size: 10pt;
}

QHeaderView::section:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #454545, stop:1 #383838);
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

QTableWidget::item:selected {
    background-color: rgba(13, 115, 119, 0.4);
    color: #ffffff;
}

QTableWidget::item:hover {
    background-color: rgba(255, 255, 255, 0.05);
}

/* Scrollbars */
QScrollBar:vertical {
    background: rgba(30, 30, 30, 0.5);
    width: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: rgba(255, 255, 255, 0.3);
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: rgba(30, 30, 30, 0.5);
    height: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 6px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background: rgba(255, 255, 255, 0.3);
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Spin Box Buttons */
QSpinBox::up-button, QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid rgba(255, 255, 255, 0.1);
    border-top-right-radius: 4px;
    background: rgba(60, 60, 60, 0.5);
}

QSpinBox::down-button, QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 20px;
    border-left: 1px solid rgba(255, 255, 255, 0.1);
    border-bottom-right-radius: 4px;
    background: rgba(60, 60, 60, 0.5);
}

QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
    background: rgba(80, 80, 80, 0.7);
}

QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {
    image: none;
    border-left: 3px solid transparent;
    border-right: 3px solid transparent;
    border-bottom: 4px solid #b0b0b0;
}

QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {
    image: none;
    border-left: 3px solid transparent;
    border-right: 3px solid transparent;
    border-top: 4px solid #b0b0b0;
}
"""

    def _get_light_stylesheet(self) -> str:
        """Modern light theme with clean aesthetics."""
        return """
/* ========================================
   LIGHT THEME - Modern & Professional
   ======================================== */

* {
    font-family: 'Segoe UI', 'San Francisco', 'Helvetica Neue', Arial, sans-serif;
}

/* Main Window & Base Widgets */
QMainWindow, QWidget {
    background-color: #f5f5f7;
    color: #1d1d1f;
}

/* Tab Widget */
QTabWidget::pane {
    border: none;
    background-color: #ffffff;
    border-radius: 8px;
}

QTabBar::tab {
    background: rgba(255, 255, 255, 0.6);
    color: #6e6e73;
    border: none;
    padding: 12px 24px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-size: 11pt;
    font-weight: 500;
}

QTabBar::tab:selected {
    background: #ffffff;
    color: #1d1d1f;
    font-weight: 600;
    border-bottom: 3px solid #0d7377;
}

QTabBar::tab:!selected:hover {
    background: rgba(255, 255, 255, 0.9);
    color: #1d1d1f;
}

/* Group Box */
QGroupBox {
    background: rgba(255, 255, 255, 0.9);
    border: 1px solid rgba(0, 0, 0, 0.08);
    border-radius: 10px;
    margin-top: 16px;
    padding-top: 24px;
    font-size: 11pt;
    font-weight: 600;
    color: #1d1d1f;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    left: 16px;
    top: 8px;
    color: #0d7377;
    border-radius: 4px;
}

/* Labels */
QLabel {
    font-size: 10pt;
    padding: 4px;
    color: #1d1d1f;
}

/* Input Fields */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #ffffff;
    color: #1d1d1f;
    border: 2px solid rgba(0, 0, 0, 0.12);
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 10pt;
    selection-background-color: #0d7377;
    selection-color: #ffffff;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #0d7377;
    background-color: #ffffff;
}

QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover {
    border: 2px solid rgba(13, 115, 119, 0.3);
}

/* ComboBox Dropdown */
QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #6e6e73;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    border: 1px solid rgba(0, 0, 0, 0.12);
    border-radius: 6px;
    selection-background-color: #0d7377;
    selection-color: #ffffff;
    color: #1d1d1f;
    padding: 4px;
}

/* Buttons */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #ffffff, stop:1 #f5f5f7);
    color: #1d1d1f;
    border: 1px solid rgba(0, 0, 0, 0.12);
    padding: 10px 20px;
    border-radius: 8px;
    font-size: 10pt;
    font-weight: 600;
    min-height: 36px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #ffffff, stop:1 #ebebed);
    border: 1px solid rgba(0, 0, 0, 0.18);
}

QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #ebebed, stop:1 #e5e5e7);
    padding-top: 11px;
    padding-bottom: 9px;
}

QPushButton:disabled {
    background: rgba(245, 245, 247, 0.5);
    color: #86868b;
    border: 1px solid rgba(0, 0, 0, 0.06);
}

/* Start Button */
QPushButton[objectName="startButton"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #0d7377, stop:1 #0a9396);
    border: 1px solid #0d7377;
    color: #ffffff;
    font-weight: 700;
}

QPushButton[objectName="startButton"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #0a9396, stop:1 #0cb5ba);
    box-shadow: 0 4px 15px rgba(13, 115, 119, 0.3);
}

QPushButton[objectName="startButton"]:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #0a5c5f, stop:1 #087174);
}

/* Stop Button */
QPushButton[objectName="stopButton"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #c41e3a, stop:1 #e94560);
    border: 1px solid #c41e3a;
    color: #ffffff;
    font-weight: 700;
}

QPushButton[objectName="stopButton"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #e94560, stop:1 #ff6b6b);
    box-shadow: 0 4px 15px rgba(196, 30, 58, 0.3);
}

QPushButton[objectName="stopButton"]:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #a01628, stop:1 #c41e3a);
}

QPushButton[objectName="stopButton"]:disabled {
    background: rgba(196, 30, 58, 0.3);
    border: 1px solid rgba(196, 30, 58, 0.2);
    color: #86868b;
}

/* Theme Toggle Button */
QPushButton[objectName="themeToggleButton"] {
    background: rgba(255, 255, 255, 0.9);
    border: 2px solid rgba(0, 0, 0, 0.12);
    border-radius: 20px;
    padding: 8px 16px;
    min-width: 80px;
}

QPushButton[objectName="themeToggleButton"]:hover {
    background: #ffffff;
    border: 2px solid rgba(0, 0, 0, 0.18);
}

/* Table Widget */
QTableWidget {
    background-color: #ffffff;
    border: 1px solid rgba(0, 0, 0, 0.08);
    border-radius: 8px;
    gridline-color: rgba(0, 0, 0, 0.06);
    color: #1d1d1f;
}

QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #f5f5f7, stop:1 #ebebed);
    color: #1d1d1f;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #0d7377;
    font-weight: 600;
    font-size: 10pt;
}

QHeaderView::section:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #ffffff, stop:1 #f5f5f7);
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid rgba(0, 0, 0, 0.06);
}

QTableWidget::item:selected {
    background-color: rgba(13, 115, 119, 0.2);
    color: #1d1d1f;
}

QTableWidget::item:hover {
    background-color: rgba(0, 0, 0, 0.03);
}

/* Scrollbars */
QScrollBar:vertical {
    background: rgba(0, 0, 0, 0.04);
    width: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: rgba(0, 0, 0, 0.2);
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: rgba(0, 0, 0, 0.3);
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: rgba(0, 0, 0, 0.04);
    height: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background: rgba(0, 0, 0, 0.2);
    border-radius: 6px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background: rgba(0, 0, 0, 0.3);
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Spin Box Buttons */
QSpinBox::up-button, QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid rgba(0, 0, 0, 0.12);
    border-top-right-radius: 4px;
    background: rgba(245, 245, 247, 0.8);
}

QSpinBox::down-button, QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 20px;
    border-left: 1px solid rgba(0, 0, 0, 0.12);
    border-bottom-right-radius: 4px;
    background: rgba(245, 245, 247, 0.8);
}

QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
    background: rgba(235, 235, 237, 1);
}

QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {
    image: none;
    border-left: 3px solid transparent;
    border-right: 3px solid transparent;
    border-bottom: 4px solid #6e6e73;
}

QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {
    image: none;
    border-left: 3px solid transparent;
    border-right: 3px solid transparent;
    border-top: 4px solid #6e6e73;
}
"""