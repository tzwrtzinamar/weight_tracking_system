"""
Custom dropdown widget with placeholder support
"""
from PyQt6.QtWidgets import QPushButton, QMenu, QLabel, QFrame
from PyQt6.QtCore import Qt

from src.ui.styles import (
    INPUT_HEIGHT,
    DROPDOWN_WIDTH,
    DROPDOWN_ARROW_WIDTH,
    DROPDOWN_ARROW_HEIGHT,
    DROPDOWN_ARROW_MARGIN,
    get_dropdown_button_style,
    get_dropdown_arrow_section_style,
    get_dropdown_arrow_label_style,
    get_dropdown_menu_style
)


class Dropdown(QPushButton):
    """Beautiful custom dropdown widget with placeholder support"""

    def __init__(self, items: list, placeholder: str = None, width: int = None, height: int = None, parent=None):
        """
        Initialize dropdown

        Args:
            items: List of selectable items
            placeholder: Placeholder text shown when nothing selected (not in list)
            width: Custom width (default: DROPDOWN_WIDTH from styles)
            height: Custom height (default: INPUT_HEIGHT from styles)
            parent: Parent widget
        """
        super().__init__(parent)
        self.items = items
        self.placeholder = placeholder
        self.current_item = None if placeholder else (items[0] if items else "")

        # Store dimensions
        self._width = width or DROPDOWN_WIDTH
        self._height = height or INPUT_HEIGHT

        self._init_ui()

    def _init_ui(self):
        """Initialize the dropdown UI"""
        self.setFixedSize(self._width, self._height)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Set initial text and style
        self._update_display()

        # Calculate arrow position based on actual width
        arrow_x = self._width - DROPDOWN_ARROW_WIDTH - DROPDOWN_ARROW_MARGIN

        # Create arrow section background
        self.arrow_section = QFrame(self)
        self.arrow_section.setStyleSheet(get_dropdown_arrow_section_style())
        self.arrow_section.setFixedSize(DROPDOWN_ARROW_WIDTH, DROPDOWN_ARROW_HEIGHT)
        self.arrow_section.move(arrow_x, DROPDOWN_ARROW_MARGIN)
        self.arrow_section.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        # Create arrow label overlay
        self.arrow_label = QLabel("▼", self)
        self.arrow_label.setStyleSheet(get_dropdown_arrow_label_style())
        self.arrow_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.arrow_label.setFixedSize(DROPDOWN_ARROW_WIDTH, DROPDOWN_ARROW_HEIGHT)
        self.arrow_label.move(arrow_x, DROPDOWN_ARROW_MARGIN)
        self.arrow_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        # Create menu
        self.menu = QMenu(self)
        self.menu.setMinimumWidth(self._width)
        self.menu.setStyleSheet(get_dropdown_menu_style())

        # Add items to menu (placeholder is NOT added to menu)
        for item in self.items:
            action = self.menu.addAction(item)
            action.triggered.connect(lambda checked, text=item: self._item_selected(text))

        self.clicked.connect(self._show_menu)

    def _update_display(self):
        """Update button text and style based on selection state"""
        if self.current_item is None and self.placeholder:
            # Show placeholder (grayed out)
            self.setText(self.placeholder)
            self.setStyleSheet(get_dropdown_button_style(is_placeholder=True))
        else:
            # Show selected item (normal)
            self.setText(self.current_item or "")
            self.setStyleSheet(get_dropdown_button_style(is_placeholder=False))

    def _show_menu(self):
        """Show the dropdown menu"""
        pos = self.mapToGlobal(self.rect().bottomLeft())
        self.menu.exec(pos)

    def _item_selected(self, text: str):
        """Handle item selection"""
        self.current_item = text
        self._update_display()

    def get_current_item(self) -> str | None:
        """Get the currently selected item (None if placeholder showing)"""
        return self.current_item

    def set_current_item(self, text: str):
        """Set the selected item programmatically"""
        if text in self.items:
            self.current_item = text
            self._update_display()

    def reset(self):
        """Reset to placeholder state"""
        if self.placeholder:
            self.current_item = None
            self._update_display()
        elif self.items:
            self.current_item = self.items[0]
            self._update_display()