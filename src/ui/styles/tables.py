from .colors import *
from .constants import (
    BORDER_RADIUS_MD,
    BORDER_RADIUS_LG,
    FONT_SIZE_SM,
    FONT_SIZE_LG,
    PADDING_TABLE_CELL,
    WEIGHT_DISPLAY_FONT_SIZE,
    WEIGHT_DISPLAY_UNIT_FONT_SIZE,
    WEIGHT_DISPLAY_HEIGHT
)


def get_table_style() -> str:
    """Get table stylesheet"""
    return f"""
        QTableWidget {{
            background-color: {WHITE};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_MD}px;
            gridline-color: {BACKGROUND_COLOR};
        }}
        QTableWidget::item {{
            padding: {PADDING_TABLE_CELL};
            padding-left: 12px;
            border-bottom: 1px solid {BACKGROUND_COLOR};
            border-right: none;
            border-left: none;
            color: {TEXT_PRIMARY};
        }}
        QTableWidget::item:hover {{
            background-color: {PRIMARY_PALE};
        }}
        QTableWidget::item:selected {{
            background-color: {PRIMARY_LIGHTER};
            color: {TEXT_PRIMARY};
        }}
        QTableWidget::item:alternate {{
            background-color: #FAFAFA;
        }}
        QHeaderView::section {{
            background-color: #F8F9FA;
            color: {TEXT_SECONDARY};
            font-weight: bold;
            font-size: {FONT_SIZE_SM}px;
            padding: 12px;
            padding-left: 16px;
            border: none;
            border-bottom: 2px solid {PRIMARY_COLOR};
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        QHeaderView::section:hover {{
            background-color: {PRIMARY_PALE};
        }}
    """


def get_table_header_style() -> str:
    """Style for table header container"""
    return f"""
        QFrame {{
            background-color: {WHITE};
            border: 1px solid {BORDER_COLOR};
            border-bottom: none;
            border-top-left-radius: {BORDER_RADIUS_LG}px;
            border-top-right-radius: {BORDER_RADIUS_LG}px;
        }}
    """


def get_table_header_label_style() -> str:
    """Style for table header results label"""
    return f"""
        font-size: {FONT_SIZE_LG}px;
        font-weight: 500;
        color: {TEXT_PRIMARY};
        border: none;
        background: transparent;
    """


def get_status_header_style() -> str:
    """Style for status header container (monitoring tab)"""
    return f"""
        QFrame {{
            background-color: {WHITE};
            border: 1px solid {BORDER_COLOR};
            border-bottom: none;
            border-top-left-radius: {BORDER_RADIUS_LG}px;
            border-top-right-radius: {BORDER_RADIUS_LG}px;
        }}
    """


def get_weight_display_container_style() -> str:
    """Style for weight display container"""
    return f"""
        QFrame {{
            background-color: {WHITE};
            border: 1px solid {BORDER_COLOR};
            border-top: none;
            border-bottom-left-radius: {BORDER_RADIUS_LG}px;
            border-bottom-right-radius: {BORDER_RADIUS_LG}px;
        }}
    """


def get_weight_value_style() -> str:
    """Style for weight value label"""
    return f"""
        QLabel {{
            font-size: {WEIGHT_DISPLAY_FONT_SIZE}px;
            font-weight: bold;
            color: {TEXT_PRIMARY};
            background: transparent;
            border: none;
        }}
    """


def get_weight_unit_style() -> str:
    """Style for weight unit label"""
    return f"""
        QLabel {{
            font-size: {WEIGHT_DISPLAY_UNIT_FONT_SIZE}px;
            color: {TEXT_SECONDARY};
            background: transparent;
            border: none;
        }}
    """