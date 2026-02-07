from .colors import *
from .constants import (
    BORDER_RADIUS_SM,
    BORDER_RADIUS_MD,
    FONT_SIZE_STANDARD,
    FONT_SIZE_XS,
    FONT_SIZE_XXL,
    PADDING_INPUT,
    PADDING_MENU_ITEM
)


def get_input_style() -> str:
    """Get input field stylesheet"""
    return f"""
        QLineEdit, QComboBox {{
            background-color: {BACKGROUND_CARD};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
            padding: {PADDING_INPUT};
            color: {TEXT_PRIMARY};
            font-size: {FONT_SIZE_STANDARD}px;
        }}
        QLineEdit:focus, QComboBox:focus {{
            border: 2px solid {PRIMARY_COLOR};
            background-color: {PRIMARY_PALE};
        }}
        QLineEdit:hover, QComboBox:hover {{
            border: 1px solid {PRIMARY_SOFT};
        }}
    """


def get_text_edit_style() -> str:
    """Get text edit/area stylesheet"""
    return f"""
        QTextEdit {{
            background-color: {BACKGROUND_CARD};
            color: {TEXT_PRIMARY};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
            padding: 10px;
            font-size: {FONT_SIZE_STANDARD}px;
        }}
        QTextEdit:focus {{
            border: 2px solid {PRIMARY_COLOR};
            background-color: {PRIMARY_PALE};
        }}
        QTextEdit:hover {{
            border: 1px solid {PRIMARY_SOFT};
        }}
    """


def get_dropdown_button_style(is_placeholder: bool = False) -> str:
    """Get dropdown button stylesheet

    Args:
        is_placeholder: If True, shows grayed out placeholder text
    """
    text_color = TEXT_SECONDARY if is_placeholder else TEXT_PRIMARY

    return f"""
        QPushButton {{
            background-color: {BACKGROUND_CARD};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
            padding-left: 16px;
            padding-right: 35px;
            text-align: left;
            color: {text_color};
            font-size: {FONT_SIZE_STANDARD}px;
        }}
        QPushButton:hover {{
            border: 1px solid {PRIMARY_SOFT};
            background-color: {PRIMARY_PALE};
        }}
        QPushButton:focus {{
            border: 2px solid {PRIMARY_COLOR};
            background-color: {PRIMARY_PALE};
        }}
    """


def get_dropdown_arrow_section_style() -> str:
    """Get dropdown arrow section stylesheet"""
    return f"""
        QFrame {{
            background-color: {BACKGROUND_COLOR};
            border-left: 1px solid {BORDER_COLOR};
            border-top-right-radius: {BORDER_RADIUS_SM}px;
            border-bottom-right-radius: {BORDER_RADIUS_SM}px;
        }}
    """


def get_dropdown_arrow_label_style() -> str:
    """Get dropdown arrow label stylesheet"""
    return f"""
        QLabel {{
            color: {TEXT_SECONDARY};
            font-size: {FONT_SIZE_XS}px;
            background: transparent;
            padding: 0px;
        }}
    """


def get_dropdown_menu_style() -> str:
    """Get dropdown menu stylesheet"""
    return f"""
        QMenu {{
            background-color: {WHITE};
            border: 1px solid {PRIMARY_COLOR};
            border-radius: {BORDER_RADIUS_MD}px;
            padding: {BORDER_RADIUS_SM}px;
        }}
        QMenu::item {{
            background-color: transparent;
            color: {TEXT_PRIMARY};
            padding: {PADDING_MENU_ITEM};
            border-radius: {BORDER_RADIUS_SM}px;
            margin: 1px 0px;
            font-size: {FONT_SIZE_STANDARD}px;
        }}
        QMenu::item:selected {{
            background-color: {PRIMARY_PALE};
            color: {PRIMARY_COLOR};
        }}
        QMenu::item:hover {{
            background-color: {PRIMARY_COLOR};
            color: {WHITE};
        }}
    """


def get_date_input_button_style() -> str:
    """Get date input button stylesheet"""
    return f"""
        QPushButton {{
            background-color: {BACKGROUND_CARD};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
            text-align: left;
            padding-left: 12px;
            padding-right: 35px;
        }}
        QPushButton:hover {{
            border: 1px solid {PRIMARY_SOFT};
            background-color: {PRIMARY_PALE};
        }}
        QPushButton:focus {{
            border: 2px solid {PRIMARY_COLOR};
            background-color: {PRIMARY_PALE};
        }}
    """


def get_date_input_icon_style() -> str:
    """Get date input icon stylesheet"""
    return f"""
        QLabel {{
            font-size: {FONT_SIZE_XXL}px;
            background: transparent;
        }}
    """


def get_date_input_label_style(is_selected: bool = False) -> str:
    """Get date input label stylesheet"""
    if is_selected:
        return f"""
            QLabel {{
                color: {TEXT_PRIMARY};
                font-size: {FONT_SIZE_STANDARD}px;
                font-weight: 500;
                background: transparent;
            }}
        """
    return f"""
        QLabel {{
            color: {TEXT_SECONDARY};
            font-size: {FONT_SIZE_STANDARD}px;
            background: transparent;
        }}
    """