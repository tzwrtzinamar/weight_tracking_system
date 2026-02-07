from .colors import *
from .constants import (
    BORDER_RADIUS_SM,
    BORDER_RADIUS_LG,
    BORDER_RADIUS_ROUND,
    FONT_SIZE_SM,
    FONT_SIZE_MD,
    FONT_SIZE_XL
)


def get_calendar_container_style() -> str:
    """Get calendar container stylesheet"""
    return f"""
        QFrame {{
            background-color: {WHITE};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_LG}px;
        }}
    """


def get_calendar_nav_button_style() -> str:
    """Get calendar navigation button stylesheet"""
    return f"""
        QPushButton {{
            background-color: {WHITE};
            border: 1px solid {BORDER_COLOR};
            border-radius: {BORDER_RADIUS_SM}px;
            font-size: {FONT_SIZE_MD}px;
            color: {TEXT_PRIMARY};
        }}
        QPushButton:hover {{
            background-color: {PRIMARY_COLOR};
            color: {WHITE};
            border: 1px solid {PRIMARY_COLOR};
        }}
    """


def get_calendar_month_label_style() -> str:
    """Get calendar month label stylesheet"""
    return f"""
        QLabel {{
            color: {TEXT_PRIMARY};
            font-size: {FONT_SIZE_XL}px;
            font-weight: 600;
        }}
    """


def get_calendar_day_header_style() -> str:
    """Get calendar day header stylesheet"""
    return f"""
        QLabel {{
            color: {TEXT_PRIMARY};
            font-size: {FONT_SIZE_SM}px;
            font-weight: 600;
        }}
    """


def get_calendar_day_button_style(
        is_selected: bool = False,
        is_in_range: bool = False,
        is_today: bool = False,
        is_other_month: bool = False
) -> str:
    """Get calendar day button stylesheet"""
    if is_other_month:
        return f"""
            QPushButton {{
                background-color: transparent;
                color: #C7C7CC;
                border: none;
                border-radius: {BORDER_RADIUS_ROUND}px;
                font-size: {FONT_SIZE_MD}px;
            }}
            QPushButton:hover {{
                background-color: {BACKGROUND_COLOR};
                color: #A0A0A0;
            }}
        """

    if is_selected:
        return f"""
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: {WHITE};
                border: none;
                border-radius: {BORDER_RADIUS_ROUND}px;
                font-size: {FONT_SIZE_MD}px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {PRIMARY_DARK};
            }}
        """

    if is_in_range:
        return f"""
            QPushButton {{
                background-color: {PRIMARY_PALE};
                color: {TEXT_PRIMARY};
                border: none;
                border-radius: 0px;
                font-size: {FONT_SIZE_MD}px;
            }}
            QPushButton:hover {{
                background-color: {PRIMARY_LIGHTER};
            }}
        """

    if is_today:
        return f"""
            QPushButton {{
                background-color: {PRIMARY_PALE};
                color: {PRIMARY_COLOR};
                border: none;
                border-radius: {BORDER_RADIUS_ROUND}px;
                font-size: {FONT_SIZE_MD}px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {PRIMARY_LIGHTER};
            }}
        """

    # Regular day
    return f"""
        QPushButton {{
            background-color: transparent;
            color: {TEXT_PRIMARY};
            border: none;
            border-radius: {BORDER_RADIUS_ROUND}px;
            font-size: {FONT_SIZE_MD}px;
        }}
        QPushButton:hover {{
            background-color: {BACKGROUND_COLOR};
        }}
    """


def get_calendar_divider_style() -> str:
    """Get calendar divider stylesheet"""
    return f"background-color: {BORDER_COLOR};"