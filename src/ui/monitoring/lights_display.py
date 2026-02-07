"""
Lights display widget - shows green and red light status
"""
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QWidget
from PyQt6.QtCore import Qt


class LightIndicator(QFrame):
    """Single light indicator - styled circle with color"""

    def __init__(self, color_on: str, color_off: str = "#495057", parent=None):
        super().__init__(parent)
        self._on = False
        self._color_on = color_on
        self._color_off = color_off
        self.setFixedSize(50, 50)
        self._update_style()

    def set_on(self, on: bool):
        """Set light state"""
        self._on = on
        self._update_style()

    def _update_style(self):
        """Update visual style based on state"""
        if self._on:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {self._color_on};
                    border: 3px solid {self._color_on};
                    border-radius: 25px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {self._color_off};
                    border: 3px solid #343a40;
                    border-radius: 25px;
                }}
            """)


class LightsDisplay(QFrame):
    """Visual representation of green and red lights"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self._green_indicator: LightIndicator | None = None
        self._red_indicator: LightIndicator | None = None

        # State tracking
        self._green_state = False
        self._red_state = False

        self._init_ui()

    def _init_ui(self):
        """Initialize the lights display UI"""
        self.setStyleSheet("""
                QFrame#lightsContainer {
                    background-color: #f8f9fa;
                    border: 1px solid #e9ecef;
                    border-radius: 8px;
                }
            """)
        self.setObjectName("lightsContainer")

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 25, 30, 25)

        # Title
        title = QLabel("💡 Traffic Lights")
        title.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #495057;
            background: transparent;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Lights indicators row
        indicators_layout = QHBoxLayout()
        indicators_layout.setSpacing(50)
        indicators_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Green light
        green_container = self._create_light("Green", "#27ae60")
        self._green_indicator = green_container.findChild(LightIndicator)
        indicators_layout.addWidget(green_container)

        # Red light
        red_container = self._create_light("Red", "#e74c3c")
        self._red_indicator = red_container.findChild(LightIndicator)
        indicators_layout.addWidget(red_container)

        layout.addLayout(indicators_layout)

        # Add spacer to match photocell height
        layout.addSpacing(20)

    def _create_light(self, label_text: str, color: str) -> QWidget:
        """Create a single light indicator with label"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(container)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Indicator circle
        indicator = LightIndicator(color_on=color)
        layout.addWidget(indicator, alignment=Qt.AlignmentFlag.AlignCenter)

        # Label
        label = QLabel(label_text)
        label.setStyleSheet("""
            font-size: 13px;
            font-weight: 500;
            color: #6c757d;
        """)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        return container

    def set_green(self, on: bool):
        """Set green light state"""
        self._green_state = on
        self._green_indicator.set_on(on)

    def set_red(self, on: bool):
        """Set red light state"""
        self._red_state = on
        self._red_indicator.set_on(on)

    def set_both(self, green: bool, red: bool):
        """Set both light states at once"""
        self.set_green(green)
        self.set_red(red)

    def set_disconnected(self):
        """Show disconnected state - all lights off"""
        self._green_state = False
        self._red_state = False

        self._green_indicator.set_on(False)
        self._red_indicator.set_on(False)
