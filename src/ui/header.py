"""
Header component for the main window
"""
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, pyqtSignal

from src.ui.styles import (
    get_header_style,
    get_nav_button_active_style,
    get_nav_button_inactive_style,
    get_help_center_button_style,
    BUTTON_HEIGHT
)
from src.utils.paths import get_icon


class HeaderWidget(QFrame):
    """Application header with logo and navigation"""

    # Signal emitted when tab changes
    tab_changed = pyqtSignal(int)

    HEADER_HEIGHT = 60
    LOGO_HEIGHT = 35

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(self.HEADER_HEIGHT)
        self.setStyleSheet(get_header_style())

        self._nav_buttons: list[QPushButton] = []
        self._current_tab = 0

        self._init_ui()

    def _init_ui(self):
        """Initialize the header UI components"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(0)

        self._add_logo(layout)
        layout.addSpacing(10)
        self._add_navigation(layout)
        layout.addStretch()
        self._add_help_button(layout)

    def _add_logo(self, layout: QHBoxLayout):
        """Add the application logo"""
        logo_label = QLabel()
        try:
            logo_pixmap = QPixmap(get_icon("EMMETRON_LOGO.png"))
            if not logo_pixmap.isNull():
                scaled_pixmap = logo_pixmap.scaledToHeight(
                    self.LOGO_HEIGHT,
                    Qt.TransformationMode.SmoothTransformation
                )
                logo_label.setPixmap(scaled_pixmap)
        except Exception:
            logo_label.setText("EMMETRON")
            logo_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #007FB6;")

        logo_label.setStyleSheet("padding: 0px 20px 0px 0px;")
        layout.addWidget(logo_label)

    def _add_navigation(self, layout: QHBoxLayout):
        """Add navigation buttons"""
        nav_items = ["Monitoring", "Manual Entry", "Reporting"]

        for index, item in enumerate(nav_items):
            btn = QPushButton(item)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, i=index: self._on_nav_clicked(i))
            self._nav_buttons.append(btn)
            layout.addWidget(btn)

        self._update_nav_styles()

    def _add_help_button(self, layout: QHBoxLayout):
        """Add help center button"""
        help_btn = QPushButton("🛟 Help Center")
        help_btn.setFixedHeight(BUTTON_HEIGHT)
        help_btn.setStyleSheet(get_help_center_button_style())
        help_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(help_btn)

    def _on_nav_clicked(self, index: int):
        """Handle navigation button click"""
        if index != self._current_tab:
            self._current_tab = index
            self._update_nav_styles()
            self.tab_changed.emit(index)

    def _update_nav_styles(self):
        """Update navigation button styles"""
        for i, btn in enumerate(self._nav_buttons):
            if i == self._current_tab:
                btn.setStyleSheet(get_nav_button_active_style())
            else:
                btn.setStyleSheet(get_nav_button_inactive_style())

    def set_active_tab(self, index: int):
        """Set active tab programmatically"""
        if 0 <= index < len(self._nav_buttons):
            self._current_tab = index
            self._update_nav_styles()