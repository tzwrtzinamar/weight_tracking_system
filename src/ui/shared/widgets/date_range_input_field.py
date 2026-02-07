"""
Date Range Input Field Component
"""
from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QLabel, QPushButton,
                              QVBoxLayout, QDialog, QFrame)
from PyQt6.QtCore import Qt, QDate, pyqtSignal, QPoint

from src.ui.shared.widgets.date_range_picker import DateRangePicker
from src.ui.styles import (
    INPUT_HEIGHT,
    SPACING_XS,
    SPACING_MD,
    DATE_INPUT_MIN_WIDTH,
    DATE_INPUT_ARROW_WIDTH,
    DATE_INPUT_ARROW_HEIGHT,
    DATE_INPUT_INNER_PADDING,
    get_date_input_button_style,
    get_date_input_icon_style,
    get_date_input_label_style,
    get_dropdown_arrow_section_style,
    get_dropdown_arrow_label_style,
)


class DateRangeInputField(QWidget):
    """Input field that opens date range picker on click"""

    date_range_changed = pyqtSignal(QDate, QDate)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.start_date = None
        self.end_date = None
        self.picker_dialog = None
        self._init_ui()

    def _init_ui(self):
        """Initialize the input field UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Main button
        self.button = QPushButton()
        self.button.setFixedHeight(INPUT_HEIGHT)
        self.button.setMinimumWidth(DATE_INPUT_MIN_WIDTH)
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.clicked.connect(self._open_picker)
        self.button.setStyleSheet(get_date_input_button_style())

        # Inner container for icon and text
        inner_container = QWidget(self.button)
        inner_layout = QHBoxLayout(inner_container)
        inner_layout.setContentsMargins(0, 0, 0, 0)
        inner_layout.setSpacing(SPACING_MD)

        # Calendar icon
        self.icon_label = QLabel("📅", inner_container)
        self.icon_label.setStyleSheet(get_date_input_icon_style())
        inner_layout.addWidget(self.icon_label)

        # Date text
        self.date_label = QLabel("Select date range", inner_container)
        self.date_label.setStyleSheet(get_date_input_label_style(is_selected=False))
        inner_layout.addWidget(self.date_label, 1)

        inner_width = DATE_INPUT_MIN_WIDTH - DATE_INPUT_ARROW_WIDTH - DATE_INPUT_INNER_PADDING
        inner_container.setGeometry(DATE_INPUT_INNER_PADDING, 0, inner_width, INPUT_HEIGHT)

        # Arrow section
        arrow_x = DATE_INPUT_MIN_WIDTH - DATE_INPUT_ARROW_WIDTH - 1

        self.arrow_section = QFrame(self.button)
        self.arrow_section.setStyleSheet(get_dropdown_arrow_section_style())
        self.arrow_section.setFixedSize(DATE_INPUT_ARROW_WIDTH, DATE_INPUT_ARROW_HEIGHT)
        self.arrow_section.move(arrow_x, 1)
        self.arrow_section.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        # Arrow label
        self.arrow_label = QLabel("▼", self.button)
        self.arrow_label.setStyleSheet(get_dropdown_arrow_label_style())
        self.arrow_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.arrow_label.setFixedSize(DATE_INPUT_ARROW_WIDTH, DATE_INPUT_ARROW_HEIGHT)
        self.arrow_label.move(arrow_x, 1)
        self.arrow_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        layout.addWidget(self.button)

    def _open_picker(self):
        """Open the date range picker in a dialog"""
        self.picker_dialog = QDialog(self)
        self.picker_dialog.setWindowFlags(
            Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint
        )
        self.picker_dialog.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        dialog_layout = QVBoxLayout(self.picker_dialog)
        dialog_layout.setContentsMargins(0, 0, 0, 0)

        picker = DateRangePicker()
        picker.start_date = None
        picker.end_date = None
        picker.original_start_date = self.start_date
        picker.original_end_date = self.end_date
        picker.refresh_calendar()

        picker.date_range_changed.connect(self._on_date_selected)

        for widget in picker.findChildren(QPushButton):
            if widget.text() == "Cancel":
                widget.clicked.connect(self.picker_dialog.close)
                break

        dialog_layout.addWidget(picker)

        button_pos = self.button.mapToGlobal(QPoint(0, self.button.height() + SPACING_XS))
        self.picker_dialog.move(button_pos)
        self.picker_dialog.exec()

    def _on_date_selected(self, start_date: QDate, end_date: QDate):
        """Handle date range selection from picker"""
        self.start_date = start_date
        self.end_date = end_date

        start_str = start_date.toString("MMM d, yyyy")
        end_str = end_date.toString("MMM d, yyyy")
        self.date_label.setText(f"{start_str} - {end_str}")
        self.date_label.setStyleSheet(get_date_input_label_style(is_selected=True))

        self.date_range_changed.emit(start_date, end_date)

        if self.picker_dialog:
            self.picker_dialog.close()

    def get_date_range(self) -> tuple:
        """Get the selected date range"""
        return (self.start_date, self.end_date)

    def set_date_range(self, start_date: QDate, end_date: QDate):
        """Set the date range programmatically"""
        self.start_date = start_date
        self.end_date = end_date

        start_str = start_date.toString("MMM d, yyyy")
        end_str = end_date.toString("MMM d, yyyy")
        self.date_label.setText(f"{start_str} - {end_str}")
        self.date_label.setStyleSheet(get_date_input_label_style(is_selected=True))

    def clear_selection(self):
        """Clear the selected date range"""
        self.start_date = None
        self.end_date = None
        self.date_label.setText("Select date range")
        self.date_label.setStyleSheet(get_date_input_label_style(is_selected=False))