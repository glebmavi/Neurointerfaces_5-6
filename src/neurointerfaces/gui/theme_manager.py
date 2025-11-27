# src/neurointerfaces/gui/theme_manager.py
import os
from enum import Enum
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QObject, Signal


class Theme(Enum):
    DARK = "dark"
    LIGHT = "light"


class ThemeManager(QObject):
    """Manages application themes with light/dark mode support."""

    theme_changed = Signal(Theme)

    def __init__(self, styles_dir: str = None):
        super().__init__()
        self._current_theme = Theme.DARK

        # Determine styles directory
        if styles_dir is None:
            # Default: assume styles are in the same directory as this file
            script_dir = os.path.dirname(os.path.realpath(__file__))
            self.styles_dir = script_dir
        else:
            self.styles_dir = styles_dir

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
            stylesheet = self._load_stylesheet()
            if stylesheet:
                app.setStyleSheet(stylesheet)
            else:
                print(f"Warning: Failed to load stylesheet for {self._current_theme.value} theme")

    def _load_stylesheet(self) -> str:
        """Load the appropriate stylesheet file based on current theme."""
        filename = f"styles_{self._current_theme.value}.qss"
        filepath = os.path.join(self.styles_dir, filename)

        if not os.path.exists(filepath):
            print(f"Warning: Stylesheet file not found at: {filepath}")
            return ""

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading stylesheet from {filepath}: {e}")
            return ""