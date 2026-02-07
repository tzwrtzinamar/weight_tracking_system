"""
Photocell display widget - visual representation of vehicle position
"""
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QWidget
from PyQt6.QtCore import Qt


class PhotocellIndicator(QFrame):
    """Single photocell indicator - styled circle"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._active = False
        self.setFixedSize(40, 40)
        self._update_style()

    def set_active(self, active: bool):
        """Set indicator state"""
        self._active = active
        self._update_style()

    def _update_style(self):
        """Update visual style based on state"""
        if self._active:
            self.setStyleSheet("""
                QFrame {
                    background-color: #27ae60;
                    border: 3px solid #1e8449;
                    border-radius: 20px;
                }
            """)
        else:
            self.setStyleSheet("""
                QFrame {
                    background-color: #e9ecef;
                    border: 3px solid #ced4da;
                    border-radius: 20px;
                }
            """)


class PhotocellDisplay(QFrame):
    """Visual representation of photocells showing vehicle position"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self._di0_indicator: PhotocellIndicator | None = None  # Left
        self._di1_indicator: PhotocellIndicator | None = None  # Middle
        self._di2_indicator: PhotocellIndicator | None = None  # Right
        self._status_label: QLabel | None = None

        # State tracking
        self._di0_state = False
        self._di1_state = False
        self._di2_state = False

        self._init_ui()

    def _init_ui(self):
        """Initialize the photocell display UI"""
        self.setStyleSheet("""
               QFrame#photocellContainer {
                   background-color: #f8f9fa;
                   border: 1px solid #e9ecef;
                   border-radius: 8px;
               }
           """)
        self.setObjectName("photocellContainer")

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 25, 30, 25)

        # Title
        title = QLabel("🚗 Vehicle Position")
        title.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #495057;
            background: transparent;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Photocell indicators row
        indicators_layout = QHBoxLayout()
        indicators_layout.setSpacing(30)
        indicators_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Left photocell (DI0)
        di0_container = self._create_photocell("Left")
        self._di0_indicator = di0_container.findChild(PhotocellIndicator)
        indicators_layout.addWidget(di0_container)

        # Middle photocell (DI1)
        di1_container = self._create_photocell("Middle")
        self._di1_indicator = di1_container.findChild(PhotocellIndicator)
        indicators_layout.addWidget(di1_container)

        # Right photocell (DI2)
        di2_container = self._create_photocell("Right")
        self._di2_indicator = di2_container.findChild(PhotocellIndicator)
        indicators_layout.addWidget(di2_container)

        layout.addLayout(indicators_layout)

        # Status text
        self._status_label = QLabel("No connection")
        self._status_label.setStyleSheet("""
            font-size: 13px;
            color: #6c757d;
        """)
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._status_label)

    def _create_photocell(self, label_text: str) -> QWidget:
        """Create a single photocell indicator with label"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(container)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Indicator circle
        indicator = PhotocellIndicator()
        layout.addWidget(indicator, alignment=Qt.AlignmentFlag.AlignCenter)

        # Label
        label = QLabel(label_text)
        label.setStyleSheet("""
            font-size: 12px;
            font-weight: 500;
            color: #6c757d;
        """)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        return container

    def set_di0(self, active: bool):
        """Set left photocell (DI0) state"""
        self._di0_state = active
        self._di0_indicator.set_active(active)
        self._update_status()

    def set_di1(self, active: bool):
        """Set middle photocell (DI1) state"""
        self._di1_state = active
        self._di1_indicator.set_active(active)
        self._update_status()

    def set_di2(self, active: bool):
        """Set right photocell (DI2) state"""
        self._di2_state = active
        self._di2_indicator.set_active(active)
        self._update_status()

    def set_all(self, di0: bool, di1: bool, di2: bool):
        """Set all photocell states at once"""
        self._di0_state = di0
        self._di1_state = di1
        self._di2_state = di2

        self._di0_indicator.set_active(di0)
        self._di1_indicator.set_active(di1)
        self._di2_indicator.set_active(di2)
        self._update_status()

    def _update_status(self):
        """Update status text based on photocell states"""
        di0, di1, di2 = self._di0_state, self._di1_state, self._di2_state

        if not di0 and di1 and not di2:
            # Correct position: 0-1-0
            self._status_label.setText("✓ Vehicle positioned correctly")
            self._status_label.setStyleSheet("""
                font-size: 13px;
                color: #27ae60;
                font-weight: bold;
                background: transparent;
            """)
        elif not di0 and not di1 and not di2:
            # No vehicle: 0-0-0
            self._status_label.setText("No vehicle detected")
            self._status_label.setStyleSheet("""
                font-size: 13px;
                color: #6c757d;
                background: transparent;
            """)
        else:
            # Other states - vehicle moving or mispositioned
            self._status_label.setText("⚠ Vehicle not in position")
            self._status_label.setStyleSheet("""
                font-size: 13px;
                color: #f39c12;
                font-weight: bold;
                background: transparent;
            """)

    def set_disconnected(self):
        """Show disconnected state"""
        self._di0_state = False
        self._di1_state = False
        self._di2_state = False

        self._di0_indicator.set_active(False)
        self._di1_indicator.set_active(False)
        self._di2_indicator.set_active(False)

        self._status_label.setText("No connection")
        self._status_label.setStyleSheet("""
            font-size: 13px;
            color: #6c757d;
            background: transparent;
        """)