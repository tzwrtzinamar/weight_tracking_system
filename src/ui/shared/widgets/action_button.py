"""
Styled action buttons
"""
from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import Qt

from src.ui.styles import (
    BUTTON_HEIGHT,
    BUTTON_WIDTH_STANDARD,
    BUTTON_WIDTH_ICON,
    get_icon_button_style,
    get_primary_button_style,
    get_secondary_button_style,
    get_destructive_button_style
)


class ActionButton(QPushButton):
    """Base styled action button"""

    def __init__(
        self,
        text: str = "",
        tooltip: str = "",
        width: int = BUTTON_WIDTH_STANDARD,
        height: int = BUTTON_HEIGHT,
        parent=None
    ):
        super().__init__(text, parent)

        self.setFixedWidth(width)
        self.setFixedHeight(height)
        self.setToolTip(tooltip)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class IconButton(ActionButton):
    """Square icon-only button"""

    def __init__(
        self,
        icon: str,
        tooltip: str = "",
        parent=None
    ):
        super().__init__(
            text=icon,
            tooltip=tooltip,
            width=BUTTON_WIDTH_ICON,
            height=BUTTON_HEIGHT,
            parent=parent
        )
        self.setStyleSheet(get_icon_button_style())


class PrimaryButton(ActionButton):
    """Primary styled button - main actions (Search, Submit, Save)"""

    def __init__(
        self,
        text: str,
        tooltip: str = "",
        width: int = BUTTON_WIDTH_STANDARD,
        parent=None
    ):
        super().__init__(
            text=text,
            tooltip=tooltip,
            width=width,
            parent=parent
        )
        self.setStyleSheet(get_primary_button_style())


class SecondaryButton(ActionButton):
    """Secondary styled button - supporting actions (Reset, Export, Print, Cancel)"""

    def __init__(
        self,
        text: str,
        tooltip: str = "",
        width: int = BUTTON_WIDTH_STANDARD,
        parent=None
    ):
        super().__init__(
            text=text,
            tooltip=tooltip,
            width=width,
            parent=parent
        )
        self.setStyleSheet(get_secondary_button_style())


class DestructiveButton(ActionButton):
    """Destructive styled button - dangerous actions (Delete, Remove)"""

    def __init__(
        self,
        text: str,
        tooltip: str = "",
        width: int = BUTTON_WIDTH_STANDARD,
        parent=None
    ):
        super().__init__(
            text=text,
            tooltip=tooltip,
            width=width,
            parent=parent
        )
        self.setStyleSheet(get_destructive_button_style())