from .colors import *
from .constants import (
    BORDER_RADIUS_SM,
    BORDER_RADIUS_MD,
    FONT_SIZE_MD,
    FONT_SIZE_STANDARD,
    FONT_SIZE_XXL,
    PADDING_CARD,
    SPACING_XS,
    SPACING_MD,
    EMPTY_STATE_ICON_SIZE
)


def get_main_window_style() -> str:
    """Get main window stylesheet"""
    return f"""
        QMainWindow {{
            background-color: {BACKGROUND_MAIN};
        }}
        QLabel {{
            color: {TEXT_PRIMARY};
        }}
        QPushButton {{
            border: none;
            padding: 8px 16px;
            border-radius: {BORDER_RADIUS_SM}px;
            font-size: {FONT_SIZE_MD}px;
        }}
        QPushButton:hover {{
            opacity: 0.8;
        }}
    """


def get_header_style() -> str:
    """Get header stylesheet"""
    return f"""
        QFrame {{
            background-color: {HEADER_COLOR};
            border-bottom: 1px solid {BORDER_COLOR};
        }}
    """


def get_card_style() -> str:
    """Get card/panel stylesheet"""
    return f"""
        QFrame {{
            background-color: {BACKGROUND_CARD};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_MD}px;
            padding: {PADDING_CARD}px;
        }}
    """


def get_empty_state_icon_style() -> str:
    """Get empty state icon stylesheet"""
    return f"""
        font-size: {EMPTY_STATE_ICON_SIZE}px;
    """


def get_empty_state_title_style() -> str:
    """Get empty state title stylesheet"""
    return f"""
        font-size: {FONT_SIZE_XXL}px;
        font-weight: bold;
        color: {TEXT_PRIMARY};
        margin-top: {SPACING_MD}px;
    """


def get_empty_state_subtitle_style() -> str:
    """Get empty state subtitle stylesheet"""
    return f"""
        font-size: {FONT_SIZE_STANDARD}px;
        color: {TEXT_SECONDARY};
        margin-top: {SPACING_XS}px;
    """
