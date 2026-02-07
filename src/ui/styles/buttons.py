from .colors import *
from .constants import (
    BORDER_RADIUS_SM,
    FONT_SIZE_STANDARD,
    PADDING_BUTTON,
    PADDING_NAV
)


def get_nav_button_active_style() -> str:
    """Get active navigation button stylesheet"""
    return f"""
        QPushButton {{
            background-color: transparent;
            color: {PRIMARY_COLOR};
            font-weight: bold;
            font-size: {FONT_SIZE_STANDARD}px;
            border: none;
            border-bottom: 3px solid {PRIMARY_COLOR};
            border-radius: 0px;
            padding: {PADDING_NAV};
        }}
        QPushButton:hover {{
            background-color: {PRIMARY_PALE};
        }}
    """


def get_nav_button_inactive_style() -> str:
    """Get inactive navigation button stylesheet"""
    return f"""
        QPushButton {{
            background-color: transparent;
            color: {TEXT_SECONDARY};
            font-size: {FONT_SIZE_STANDARD}px;
            border: none;
            border-bottom: 3px solid transparent;
            border-radius: 0px;
            padding: {PADDING_NAV};
        }}
        QPushButton:hover {{
            color: {PRIMARY_COLOR};
            background-color: {PRIMARY_PALE};
            border-bottom: 3px solid {PRIMARY_SOFT};
        }}
    """


def get_primary_button_style() -> str:
    """Get primary button stylesheet - main actions (Search, Submit)"""
    return f"""
        QPushButton {{
            background-color: {PRIMARY_COLOR};
            color: {WHITE};
            font-size: {FONT_SIZE_STANDARD}px;
            font-weight: 500;
            border: none;
            border-radius: {BORDER_RADIUS_SM}px;
            padding: {PADDING_BUTTON};
        }}
        QPushButton:hover {{
            background-color: {PRIMARY_DARK};
        }}
        QPushButton:pressed {{
            background-color: #005580;
        }}
        QPushButton:disabled {{
            background-color: {TEXT_DISABLED};
            color: {WHITE};
        }}
    """


def get_secondary_button_style() -> str:
    """Get secondary button stylesheet - supporting actions (Reset, Export, Print)"""
    return f"""
        QPushButton {{
            background-color: transparent;
            color: {PRIMARY_COLOR};
            font-size: {FONT_SIZE_STANDARD}px;
            font-weight: 500;
            border: 1px solid {PRIMARY_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
            padding: {PADDING_BUTTON};
        }}
        QPushButton:hover {{
            background-color: {PRIMARY_PALE};
        }}
        QPushButton:pressed {{
            background-color: {PRIMARY_LIGHTER};
        }}
        QPushButton:disabled {{
            border: 1px solid {TEXT_DISABLED};
            color: {TEXT_DISABLED};
        }}
    """


def get_destructive_button_style() -> str:
    """Get destructive button stylesheet - dangerous actions (Delete, Remove)"""
    return f"""
        QPushButton {{
            background-color: {ERROR_COLOR};
            color: {WHITE};
            font-size: {FONT_SIZE_STANDARD}px;
            font-weight: 500;
            border: none;
            border-radius: {BORDER_RADIUS_SM}px;
            padding: {PADDING_BUTTON};
        }}
        QPushButton:hover {{
            background-color: #c0392b;
        }}
        QPushButton:pressed {{
            background-color: #a93226;
        }}
        QPushButton:disabled {{
            background-color: {TEXT_DISABLED};
            color: {WHITE};
        }}
    """


def get_icon_button_style() -> str:
    """Get icon button stylesheet for toolbar actions"""
    return f"""
        QPushButton {{
            background-color: {WHITE};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
        }}
        QPushButton:hover {{
            background-color: {PRIMARY_PALE};
            border: 1px solid {PRIMARY_SOFT};
        }}
        QPushButton:pressed {{
            background-color: {PRIMARY_LIGHTER};
        }}
        QPushButton:disabled {{
            background-color: {BACKGROUND_COLOR};
            border: 1px solid {BORDER_COLOR};
            opacity: 0.5;
        }}
    """


def get_help_center_button_style() -> str:
    """Get help center button stylesheet"""
    return f"""
        QPushButton {{
            background-color: transparent;
            color: {TEXT_SECONDARY};
            font-size: {FONT_SIZE_STANDARD}px;
            font-weight: 500;
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
            padding: {PADDING_BUTTON};
        }}
        QPushButton:hover {{
            background-color: {PRIMARY_PALE};
            color: {PRIMARY_COLOR};
            border: 1px solid {PRIMARY_COLOR};
        }}
    """