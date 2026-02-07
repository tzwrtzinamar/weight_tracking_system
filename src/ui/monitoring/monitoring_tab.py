"""
Monitoring tab - displays real-time weight, photocells, and lights
Read-only display - no connection buttons
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtCore import QTimer

from src.core import get_hardware_state
from src.ui.monitoring.weight_display import WeightDisplay
from src.ui.monitoring.photocell_display import PhotocellDisplay
from src.ui.monitoring.lights_display import LightsDisplay
from src.ui.monitoring.status_bar import StatusBar
from src.ui.styles import SPACING_LG, SPACING_XL, BACKGROUND_COLOR


class MonitoringTab(QWidget):
    """Main monitoring tab widget - read-only display from hardware_state"""

    def __init__(self, parent=None):
        super().__init__(parent)

        # Widgets
        self._status_bar: StatusBar | None = None
        self._weight_display: WeightDisplay | None = None
        self._photocell_display: PhotocellDisplay | None = None
        self._lights_display: LightsDisplay | None = None

        # Hardware state reference
        self._hardware_state = get_hardware_state()

        # Update timer
        self._update_timer: QTimer | None = None

        self._init_ui()
        self._start_updates()

    def _init_ui(self):
        """Initialize the monitoring tab UI"""
        self.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(SPACING_XL, SPACING_XL, SPACING_XL, SPACING_XL)
        layout.setSpacing(SPACING_LG)

        # Page header
        self._add_page_header(layout)

        # Status bar (connection status)
        self._status_bar = StatusBar()
        layout.addWidget(self._status_bar)

        # Weight display
        self._weight_display = WeightDisplay(unit="kg")
        layout.addWidget(self._weight_display)

        # Photocells and Lights row
        io_layout = QHBoxLayout()
        io_layout.setSpacing(SPACING_LG)

        # Photocell display
        self._photocell_display = PhotocellDisplay()
        io_layout.addWidget(self._photocell_display)

        # Lights display
        self._lights_display = LightsDisplay()
        io_layout.addWidget(self._lights_display)

        layout.addLayout(io_layout)

        layout.addStretch()

    def _add_page_header(self, layout: QVBoxLayout):
        """Add page title and subtitle"""
        title_label = QLabel("Weight Tracking System")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a1a1a;")
        layout.addWidget(title_label)

        subtitle_label = QLabel("Real-time monitoring")
        subtitle_label.setStyleSheet("font-size: 14px; color: #535c68;")
        layout.addWidget(subtitle_label)

    def _start_updates(self):
        """Start the update timer to refresh UI from hardware_state"""
        self._update_timer = QTimer(self)
        self._update_timer.timeout.connect(self._update_display)
        self._update_timer.start(100)  # Update UI every 100ms

    def _update_display(self):
        """Update all displays from hardware_state"""
        state = self._hardware_state.get_state()

        # Update status bar
        self._status_bar.set_scale_connected(state['scale_connected'])
        self._status_bar.set_adam_connected(state['adam_connected'])

        # Update weight display
        if state['scale_connected']:
            self._weight_display.set_weight(str(state['weight']))
            self._weight_display.set_stable(state['is_stable'])
        else:
            self._weight_display.set_weight("---")

        # Update photocells
        if state['adam_connected']:
            self._photocell_display.set_all(
                di0=state['di0'],
                di1=state['di1'],
                di2=state['di2']
            )
        else:
            self._photocell_display.set_disconnected()

        # Update lights
        if state['adam_connected']:
            self._lights_display.set_both(
                green=state['green_light'],
                red=state['red_light']
            )
        else:
            self._lights_display.set_disconnected()

    def stop_updates(self):
        """Stop the update timer"""
        if self._update_timer:
            self._update_timer.stop()