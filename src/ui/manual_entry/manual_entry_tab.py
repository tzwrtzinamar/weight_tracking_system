"""
Manual Entry tab - form for manual weight entry and printing
"""
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QFrame, QScrollArea, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIntValidator

from src.ui.shared.widgets import Dropdown, PrimaryButton, SecondaryButton
from src.ui.styles import SPACING_LG, SPACING_XL, BACKGROUND_COLOR
from src.queue_structure import get_queue


class ManualEntryTab(QWidget):
    """Manual entry form for weight data and printing"""

    # Dropdown options
    PRINTER_OPTIONS = ["All Printers", "Custom Printer", "Epson Printer"]
    PRINTING_TYPE_OPTIONS = ["1st Weight Printing", "2nd Weight Printing"]

    # Field dimensions
    FIELD_WIDTH = 280
    FIELD_HEIGHT = 42

    def __init__(self, parent=None):
        super().__init__(parent)

        # Form fields
        self._first_weight_input: QLineEdit | None = None
        self._second_weight_input: QLineEdit | None = None
        self._start_date_input: QLineEdit | None = None
        self._end_date_input: QLineEdit | None = None
        self._vehicle_id_input: QLineEdit | None = None
        self._bucket_id_input: QLineEdit | None = None
        self._tare_bucket_input: QLineEdit | None = None
        self._printer_dropdown: Dropdown | None = None
        self._printing_type_dropdown: Dropdown | None = None

        self._init_ui()

    def _init_ui(self):
        """Initialize the manual entry tab UI"""
        self.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")

        # Main layout with scroll area for smaller screens
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        # Content widget
        content_widget = QWidget()
        content_widget.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")

        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(SPACING_XL, SPACING_XL, SPACING_XL, SPACING_XL)
        layout.setSpacing(SPACING_LG)

        # Page header
        self._add_page_header(layout)

        # Form card
        form_card = self._create_form_card()
        layout.addWidget(form_card)

        layout.addStretch()

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)

    def _add_page_header(self, layout: QVBoxLayout):
        """Add page title and subtitle"""
        title_label = QLabel("Manual Entry")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a1a1a;")
        layout.addWidget(title_label)

        subtitle_label = QLabel("Enter weight data manually and print tickets")
        subtitle_label.setStyleSheet("font-size: 14px; color: #535c68;")
        layout.addWidget(subtitle_label)

    def _create_form_card(self) -> QFrame:
        """Create the form card with all input fields"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame#formCard {
                background-color: #ffffff;
                border: 1px solid #e9ecef;
                border-radius: 12px;
            }
        """)
        card.setObjectName("formCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(30)

        # Two columns layout
        columns_layout = QHBoxLayout()
        columns_layout.setSpacing(80)
        columns_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        # Left column - Main fields
        left_column = self._create_left_column()
        columns_layout.addLayout(left_column)

        # Right column - Dates + Buttons
        right_column = self._create_right_column()
        columns_layout.addLayout(right_column)

        columns_layout.addStretch()

        card_layout.addLayout(columns_layout)

        return card

    def _create_left_column(self) -> QVBoxLayout:
        """Create left column with main fields"""
        layout = QVBoxLayout()
        layout.setSpacing(5)

        # 1st Weight
        layout.addLayout(self._create_field_group(
            "1st Weight (kg): *",
            self._create_number_input("Enter first weight")
        ))
        self._first_weight_input = self._last_input

        # 2nd Weight
        layout.addLayout(self._create_field_group(
            "2nd Weight (kg):",
            self._create_number_input("Enter second weight")
        ))
        self._second_weight_input = self._last_input

        # Vehicle ID
        layout.addLayout(self._create_field_group(
            "Vehicle ID: *",
            self._create_text_input("Enter vehicle ID")
        ))
        self._vehicle_id_input = self._last_input

        # Bucket ID
        layout.addLayout(self._create_field_group(
            "Bucket ID:",
            self._create_text_input("Enter bucket ID")
        ))
        self._bucket_id_input = self._last_input

        # Tare Bucket
        layout.addLayout(self._create_field_group(
            "Tare Bucket (kg):",
            self._create_number_input("Enter tare bucket")
        ))
        self._tare_bucket_input = self._last_input

        # Printer
        self._printer_dropdown = Dropdown(
            self.PRINTER_OPTIONS,
            placeholder="Select printer",
            width=self.FIELD_WIDTH,
            height=self.FIELD_HEIGHT
        )
        layout.addLayout(self._create_field_group_widget("Printer: *", self._printer_dropdown))

        # Printing Type
        self._printing_type_dropdown = Dropdown(
            self.PRINTING_TYPE_OPTIONS,
            placeholder="Select type",
            width=self.FIELD_WIDTH,
            height=self.FIELD_HEIGHT
        )
        layout.addLayout(self._create_field_group_widget("Printing Type: *", self._printing_type_dropdown))

        layout.addStretch()

        return layout

    def _create_right_column(self) -> QVBoxLayout:
        """Create right column with date fields and buttons"""
        layout = QVBoxLayout()
        layout.setSpacing(5)

        # Start Date
        layout.addLayout(self._create_field_group(
            "Start Date: *",
            self._create_datetime_input()
        ))
        self._start_date_input = self._last_input

        # End Date
        layout.addLayout(self._create_field_group(
            "End Date:",
            self._create_datetime_input()
        ))
        self._end_date_input = self._last_input

        # Buttons row
        button_layout = QVBoxLayout()
        button_layout.setSpacing(8)
        button_layout.setContentsMargins(0, 15, 0, 15)

        # Submit button
        submit_btn = PrimaryButton("🖨️ Submit & Print")
        submit_btn.setFixedSize(self.FIELD_WIDTH, self.FIELD_HEIGHT)
        submit_btn.clicked.connect(self._on_submit)
        button_layout.addWidget(submit_btn)

        # Reset button
        reset_btn = SecondaryButton("🔄 Reset")
        reset_btn.setFixedSize(self.FIELD_WIDTH, self.FIELD_HEIGHT)
        reset_btn.clicked.connect(self._on_reset)
        button_layout.addWidget(reset_btn)

        layout.addLayout(button_layout)

        layout.addStretch()

        return layout

    def _create_field_group(self, label_text: str, input_field: QLineEdit) -> QVBoxLayout:
        """Create a label + input field group"""
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 15)

        label = self._create_label(label_text)
        layout.addWidget(label)
        layout.addWidget(input_field)

        # Store reference to last input
        self._last_input = input_field

        return layout

    def _create_field_group_widget(self, label_text: str, widget: QWidget) -> QVBoxLayout:
        """Create a label + widget group"""
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 15)

        label = self._create_label(label_text)
        layout.addWidget(label)
        layout.addWidget(widget)

        return layout

    def _create_label(self, text: str) -> QLabel:
        """Create a form label"""
        label = QLabel(text)
        label.setStyleSheet("""
            font-size: 14px;
            font-weight: 500;
            color: #495057;
            background: transparent;
        """)
        return label

    def _create_text_input(self, placeholder: str) -> QLineEdit:
        """Create a text input field"""
        input_field = QLineEdit()
        input_field.setPlaceholderText(placeholder)
        input_field.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                font-size: 14px;
                background-color: #ffffff;
                color: #1a1a1a;
            }
            QLineEdit:focus {
                border: 2px solid #007FB6;
            }
            QLineEdit::placeholder {
                color: #adb5bd;
            }
        """)
        input_field.setFixedSize(self.FIELD_WIDTH, self.FIELD_HEIGHT)
        return input_field

    def _create_number_input(self, placeholder: str) -> QLineEdit:
        """Create a number-only input field"""
        input_field = self._create_text_input(placeholder)
        # Only allow integers (positive numbers)
        validator = QIntValidator(0, 999999999)
        input_field.setValidator(validator)
        return input_field

    def _create_datetime_input(self) -> QLineEdit:
        """Create a datetime input field with current datetime as default"""
        input_field = self._create_text_input("")
        # Set current datetime as default
        current_datetime = datetime.now().strftime("%d/%m/%Y %H:%M")
        input_field.setText(current_datetime)
        return input_field

    def _validate_form(self) -> tuple[bool, str]:
        """
        Validate form data based on printing type

        Returns:
            tuple: (is_valid, error_message)
        """
        printing_type = self._printing_type_dropdown.get_current_item()

        # Check printing type selected
        if not printing_type:
            return False, "Please select a Printing Type"

        # Check printer selected
        if not self._printer_dropdown.get_current_item():
            return False, "Please select a Printer"

        # Required for both: first_weight, vehicle_id, start_date
        if not self._first_weight_input.text().strip():
            return False, "1st Weight is required"

        if not self._vehicle_id_input.text().strip():
            return False, "Vehicle ID is required"

        if not self._start_date_input.text().strip():
            return False, "Start Date is required"

        # Additional required for 2nd Weight Printing
        if printing_type == "2nd Weight Printing":
            if not self._second_weight_input.text().strip():
                return False, "2nd Weight is required for 2nd Weight Printing"

            if not self._end_date_input.text().strip():
                return False, "End Date is required for 2nd Weight Printing"

        # Validate date format
        date_format = "%d/%m/%Y %H:%M"
        try:
            datetime.strptime(self._start_date_input.text().strip(), date_format)
        except ValueError:
            return False, "Invalid Start Date format. Use: dd/mm/yyyy HH:MM"

        if self._end_date_input.text().strip():
            try:
                datetime.strptime(self._end_date_input.text().strip(), date_format)
            except ValueError:
                return False, "Invalid End Date format. Use: dd/mm/yyyy HH:MM"

        return True, ""

    def _on_submit(self):
        """Handle submit button click"""
        # Validate form
        is_valid, error_message = self._validate_form()

        if not is_valid:
            QMessageBox.warning(self, "Validation Error", error_message)
            return

        # Get form data
        form_data = self.get_form_data()

        # Add to queue
        try:
            get_queue().add_manual_entry(form_data)
            QMessageBox.information(
                self,
                "Success",
                "Manual entry has been added to the queue for processing."
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to add manual entry to queue: {str(e)}"
            )

    def _on_reset(self):
        """Handle reset button click"""
        self.clear_form()

    def get_form_data(self) -> dict:
        """Get all form data as dictionary"""
        return {
            "first_weight": self._first_weight_input.text().strip(),
            "second_weight": self._second_weight_input.text().strip(),
            "start_date": self._start_date_input.text().strip(),
            "end_date": self._end_date_input.text().strip(),
            "vehicle_id": self._vehicle_id_input.text().strip(),
            "bucket_id": self._bucket_id_input.text().strip(),
            "tare_bucket": self._tare_bucket_input.text().strip(),
            "printer": self._printer_dropdown.get_current_item(),
            "printing_type": self._printing_type_dropdown.get_current_item(),
        }

    def clear_form(self):
        """Clear all form fields"""
        self._first_weight_input.clear()
        self._second_weight_input.clear()
        self._start_date_input.setText(datetime.now().strftime("%d/%m/%Y %H:%M"))
        self._end_date_input.setText(datetime.now().strftime("%d/%m/%Y %H:%M"))
        self._vehicle_id_input.clear()
        self._bucket_id_input.clear()
        self._tare_bucket_input.clear()
        self._printer_dropdown.reset()
        self._printing_type_dropdown.reset()