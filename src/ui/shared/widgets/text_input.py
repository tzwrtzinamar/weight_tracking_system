"""
Styled text input field
"""
from PyQt6.QtWidgets import QLineEdit

from src.ui.styles import (
    INPUT_HEIGHT,
    INPUT_WIDTH_STANDARD,
    get_input_style
)


class TextInput(QLineEdit):
    """Styled text input field with consistent appearance"""

    def __init__(
        self,
        placeholder: str = "",
        width: int = INPUT_WIDTH_STANDARD,
        height: int = INPUT_HEIGHT,
        parent=None
    ):
        super().__init__(parent)

        self.setPlaceholderText(placeholder)
        self.setFixedWidth(width)
        self.setFixedHeight(height)
        self.setStyleSheet(get_input_style())