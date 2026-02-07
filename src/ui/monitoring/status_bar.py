"""
Status bar showing connection status for Scale and ADAM
"""
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt


class StatusBar(QFrame):
    """Simple status bar showing connection status"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self._scale_indicator: QLabel | None = None
        self._adam_indicator: QLabel | None = None

        self._init_ui()

    def _init_ui(self):
        """Initialize the status bar UI"""
        self.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 8px;
            }
        """)
        self.setFixedHeight(50)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(10)

        # Scale status
        scale_label = QLabel("Scale:")
        scale_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #495057; border: none;")
        scale_label.setFixedWidth(50)
        layout.addWidget(scale_label)

        self._scale_indicator = QLabel("● Connected")
        self._scale_indicator.setStyleSheet("font-size: 14px; color: #27ae60; border: none;")
        self._scale_indicator.setMinimumWidth(120)
        layout.addWidget(self._scale_indicator)

        layout.addSpacing(30)

        # ADAM status
        adam_label = QLabel("ADAM:")
        adam_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #495057; border: none;")
        adam_label.setFixedWidth(50)
        layout.addWidget(adam_label)

        self._adam_indicator = QLabel("● Connected")
        self._adam_indicator.setStyleSheet("font-size: 14px; color: #27ae60; border: none;")
        self._adam_indicator.setMinimumWidth(120)
        layout.addWidget(self._adam_indicator)

        layout.addStretch()

    def set_scale_connected(self, connected: bool):
        """Update scale connection status"""
        if connected:
            self._scale_indicator.setText("● Connected")
            self._scale_indicator.setStyleSheet("font-size: 14px; color: #27ae60; border: none;")
        else:
            self._scale_indicator.setText("● Disconnected")
            self._scale_indicator.setStyleSheet("font-size: 14px; color: #e74c3c; border: none;")

    def set_adam_connected(self, connected: bool):
        """Update ADAM connection status"""
        if connected:
            self._adam_indicator.setText("● Connected")
            self._adam_indicator.setStyleSheet("font-size: 14px; color: #27ae60; border: none;")
        else:
            self._adam_indicator.setText("● Disconnected")
            self._adam_indicator.setStyleSheet("font-size: 14px; color: #e74c3c; border: none;")