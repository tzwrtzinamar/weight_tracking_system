"""
Empty state placeholder widget
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt

from src.ui.styles import (
    get_empty_state_icon_style,
    get_empty_state_title_style,
    get_empty_state_subtitle_style
)


class EmptyState(QWidget):
    """Displays a message when no data is available"""

    def __init__(
        self,
        icon: str = "🔍",
        title: str = "No data to display",
        subtitle: str = "",
        parent=None
    ):
        super().__init__(parent)

        self._init_ui(icon, title, subtitle)

    def _init_ui(self, icon: str, title: str, subtitle: str):
        """Initialize the empty state UI"""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Icon
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(get_empty_state_icon_style())
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(get_empty_state_title_style())
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Subtitle
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setStyleSheet(get_empty_state_subtitle_style())
            subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(subtitle_label)