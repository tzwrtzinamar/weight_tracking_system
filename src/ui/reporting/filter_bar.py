"""
Filter bar component with search and date controls
"""
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout
from PyQt6.QtCore import pyqtSignal

from src.ui.shared.widgets import (
    DateRangeInputField,
    Dropdown,
    TextInput,
    PrimaryButton,
    SecondaryButton
)


class FilterBar(QFrame):
    """Filter bar with dropdown, text fields, and date pickers"""

    # Action signals
    search_clicked = pyqtSignal()
    reset_clicked = pyqtSignal()

    # Configuration
    VEHICLE_TYPES = ["All", "V", "VKT", "CV", "Manual"]
    STATUS_OPTIONS = ["All", "Finished", "Pending", "WaitingForBucket", "Manual"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: transparent;")

        # Filter widgets (public for external access)
        self.date_input: DateRangeInputField | None = None
        self.vehicle_type_dropdown: Dropdown | None = None
        self.status_dropdown: Dropdown | None = None
        self.text_fields: list[TextInput] = []

        self._init_ui()

    def _init_ui(self):
        """Initialize the filter bar UI components"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 10, 0, 10)
        main_layout.setSpacing(20)

        main_layout.addLayout(self._create_filters_row())

    def _create_filters_row(self) -> QHBoxLayout:
        """Create the main filter controls row"""
        layout = QHBoxLayout()
        layout.setSpacing(10)

        # Date range filter
        self.date_input = DateRangeInputField()
        layout.addWidget(self.date_input)

        # Vehicle type dropdown with placeholder
        self.vehicle_type_dropdown = Dropdown(self.VEHICLE_TYPES, placeholder="Vehicle Type")
        layout.addWidget(self.vehicle_type_dropdown)

        # Status dropdown with placeholder
        self.status_dropdown = Dropdown(self.STATUS_OPTIONS, placeholder="Status")
        layout.addWidget(self.status_dropdown)

        # Text fields
        self._add_text_fields(layout)

        layout.addStretch()

        # Action buttons
        self._add_action_buttons(layout)

        return layout

    def _add_text_fields(self, layout: QHBoxLayout):
        """Add text filter fields to layout"""
        # Vehicle Identifier
        vehicle_field = TextInput(placeholder="Vehicle ID")
        self.text_fields.append(vehicle_field)
        layout.addWidget(vehicle_field)

        # Record ID
        record_field = TextInput(placeholder="Record ID")
        self.text_fields.append(record_field)
        layout.addWidget(record_field)

    def _add_action_buttons(self, layout: QHBoxLayout):
        """Add filter action buttons (search, reset)"""
        search_btn = PrimaryButton("🔍 Search")
        search_btn.clicked.connect(self.search_clicked.emit)
        layout.addWidget(search_btn)

        reset_btn = SecondaryButton("🔄 Reset")
        reset_btn.clicked.connect(self.reset_clicked.emit)
        layout.addWidget(reset_btn)