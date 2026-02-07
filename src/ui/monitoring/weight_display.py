"""
Weight display widget for real-time weight visualization
"""
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt

from src.ui.styles import (
    WEIGHT_DISPLAY_HEIGHT,
    get_weight_display_container_style,
    get_weight_value_style,
    get_weight_unit_style
)


class WeightDisplay(QFrame):
    """Large display for current weight value"""

    def __init__(self, unit: str = "kg", parent=None):
        super().__init__(parent)
        self.unit = unit
        self.weight_label: QLabel | None = None
        self.stable_indicator: QLabel | None = None

        self._init_ui()

    def _init_ui(self):
        """Initialize the weight display UI"""
        self.setStyleSheet(get_weight_display_container_style())
        self.setFixedHeight(WEIGHT_DISPLAY_HEIGHT)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # Stable indicator (optional - shows when weight is stable)
        self.stable_indicator = QLabel("")
        self.stable_indicator.setStyleSheet("font-size: 14px; color: #27ae60;")
        self.stable_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.stable_indicator)

        # Weight value
        self.weight_label = QLabel("---")
        self.weight_label.setStyleSheet(get_weight_value_style())
        self.weight_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.weight_label)

        # Unit label
        unit_label = QLabel(self.unit)
        unit_label.setStyleSheet(get_weight_unit_style())
        unit_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(unit_label)

    def set_weight(self, weight: str):
        """Update displayed weight value"""
        self.weight_label.setText(weight)

    def set_stable(self, is_stable: bool):
        """Update stable indicator"""
        if is_stable:
            self.stable_indicator.setText("● STABLE")
            self.stable_indicator.setStyleSheet("font-size: 14px; color: #27ae60;")
        else:
            self.stable_indicator.setText("○ UNSTABLE")
            self.stable_indicator.setStyleSheet("font-size: 14px; color: #f39c12;")

    def set_unit(self, unit: str):
        """Update weight unit"""
        self.unit = unit