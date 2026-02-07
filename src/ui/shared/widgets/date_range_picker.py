"""
Modern Date Range Picker Component
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                              QLabel, QFrame, QGridLayout)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
import calendar

from src.ui.styles import (
    BUTTON_HEIGHT,
    SPACING_XS,
    SPACING_SM,
    SPACING_LG,
    CALENDAR_DAY_SIZE,
    CALENDAR_DAY_HEIGHT,
    CALENDAR_DAY_HEADER_SIZE,
    CALENDAR_NAV_BUTTON_WIDTH,
    CALENDAR_NAV_BUTTON_HEIGHT,
    CALENDAR_CONTAINER_PADDING,
    CALENDAR_ACTION_BUTTON_WIDTH,
    get_calendar_container_style,
    get_calendar_nav_button_style,
    get_calendar_month_label_style,
    get_calendar_day_header_style,
    get_calendar_day_button_style,
    get_calendar_divider_style,
    get_primary_button_style,
    get_secondary_button_style,
)


class DateRangePicker(QWidget):
    """Modern date range picker with dual calendar display"""

    date_range_changed = pyqtSignal(QDate, QDate)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.start_date = None
        self.end_date = None
        self.hover_date = None
        self.is_selecting = False
        self.original_start_date = None
        self.original_end_date = None

        today = QDate.currentDate()
        self.current_month = today.month()
        self.current_year = today.year()

        self._init_ui()

    def _init_ui(self):
        """Initialize the date range picker UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        container = QFrame()
        container.setStyleSheet(get_calendar_container_style())

        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(
            CALENDAR_CONTAINER_PADDING,
            CALENDAR_CONTAINER_PADDING,
            CALENDAR_CONTAINER_PADDING,
            CALENDAR_CONTAINER_PADDING
        )
        container_layout.setSpacing(SPACING_LG)

        self.calendar_widget = self._create_calendar_widget()
        container_layout.addWidget(self.calendar_widget)

        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet(get_calendar_divider_style())
        divider.setFixedHeight(1)
        container_layout.addWidget(divider)

        actions_layout = QHBoxLayout()
        actions_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet(get_secondary_button_style())
        cancel_btn.setFixedSize(CALENDAR_ACTION_BUTTON_WIDTH, BUTTON_HEIGHT)
        cancel_btn.clicked.connect(self._cancel_selection)
        actions_layout.addWidget(cancel_btn)

        apply_btn = QPushButton("Apply")
        apply_btn.setStyleSheet(get_primary_button_style())
        apply_btn.setFixedSize(CALENDAR_ACTION_BUTTON_WIDTH, BUTTON_HEIGHT)
        apply_btn.clicked.connect(self._apply_selection)
        actions_layout.addWidget(apply_btn)

        container_layout.addLayout(actions_layout)
        main_layout.addWidget(container)

    def _create_calendar_widget(self) -> QWidget:
        """Create a single calendar widget"""
        calendar_widget = QWidget()
        layout = QVBoxLayout(calendar_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(SPACING_LG)

        # Header with navigation
        header_layout = QHBoxLayout()
        header_layout.setSpacing(SPACING_SM)

        prev_btn = QPushButton("<<")
        prev_btn.setFixedSize(CALENDAR_NAV_BUTTON_WIDTH, CALENDAR_NAV_BUTTON_HEIGHT)
        prev_btn.setStyleSheet(get_calendar_nav_button_style())
        prev_btn.clicked.connect(lambda: self._change_month(-1))
        header_layout.addWidget(prev_btn)

        month_name = calendar.month_name[self.current_month]
        self.month_label = QLabel(f"{month_name} {self.current_year}")
        self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.month_label.setStyleSheet(get_calendar_month_label_style())
        header_layout.addWidget(self.month_label, 1)

        next_btn = QPushButton(">>")
        next_btn.setFixedSize(CALENDAR_NAV_BUTTON_WIDTH, CALENDAR_NAV_BUTTON_HEIGHT)
        next_btn.setStyleSheet(get_calendar_nav_button_style())
        next_btn.clicked.connect(lambda: self._change_month(1))
        header_layout.addWidget(next_btn)

        layout.addLayout(header_layout)

        # Day headers
        days_header_layout = QHBoxLayout()
        days_header_layout.setSpacing(SPACING_XS)
        day_names = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]

        for day_name in day_names:
            day_label = QLabel(day_name)
            day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            day_label.setFixedSize(CALENDAR_DAY_SIZE, CALENDAR_DAY_HEADER_SIZE)
            day_label.setStyleSheet(get_calendar_day_header_style())
            days_header_layout.addWidget(day_label)

        layout.addLayout(days_header_layout)

        # Calendar grid
        grid_widget = QWidget()
        self.calendar_grid = QGridLayout(grid_widget)
        self.calendar_grid.setSpacing(SPACING_XS)
        self.calendar_grid.setContentsMargins(0, 0, 0, 0)

        self._populate_calendar_grid(self.calendar_grid, self.current_month, self.current_year)
        layout.addWidget(grid_widget)

        return calendar_widget

    def _populate_calendar_grid(self, grid_layout, month, year):
        """Populate the calendar grid with day buttons"""
        while grid_layout.count():
            item = grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()

        cal = calendar.monthcalendar(year, month)

        if month == 1:
            prev_month, prev_year = 12, year - 1
            next_month, next_year = 2, year
        elif month == 12:
            prev_month, prev_year = 11, year
            next_month, next_year = 1, year + 1
        else:
            prev_month, prev_year = month - 1, year
            next_month, next_year = month + 1, year

        prev_month_days = calendar.monthrange(prev_year, prev_month)[1]
        next_month_day = 1

        row = 0
        for week in cal:
            col = 0
            for day in week:
                if day == 0:
                    if row == 0:
                        zeros_before = week[:col].count(0)
                        prev_day = prev_month_days - (week.count(0) - zeros_before - 1)
                        date = QDate(prev_year, prev_month, prev_day)
                        day_btn = self._create_day_button(str(prev_day), date, is_other_month=True)
                    else:
                        date = QDate(next_year, next_month, next_month_day)
                        day_btn = self._create_day_button(str(next_month_day), date, is_other_month=True)
                        next_month_day += 1
                else:
                    date = QDate(year, month, day)
                    day_btn = self._create_day_button(str(day), date, is_other_month=False)

                grid_layout.addWidget(day_btn, row, col)
                col += 1
            row += 1

        grid_layout.update()

    def _create_day_button(self, text: str, date: QDate, is_other_month: bool) -> QPushButton:
        """Create a day button with appropriate styling"""
        day_btn = QPushButton(text)
        day_btn.setFixedSize(CALENDAR_DAY_SIZE, CALENDAR_DAY_HEIGHT)
        day_btn.clicked.connect(lambda checked, d=date: self._select_date(d))

        if is_other_month:
            day_btn.setStyleSheet(get_calendar_day_button_style(is_other_month=True))
        else:
            style = self._get_day_style(date)
            day_btn.setStyleSheet(style)

        return day_btn

    def _get_day_style(self, date: QDate) -> str:
        """Get style for a day button based on selection state"""
        today = QDate.currentDate()
        is_today = date == today
        is_selected = False
        is_in_range = False

        if self.start_date and self.end_date:
            is_selected = date == self.start_date or date == self.end_date
            is_in_range = self.start_date < date < self.end_date
        elif self.start_date:
            is_selected = date == self.start_date

        return get_calendar_day_button_style(
            is_selected=is_selected,
            is_in_range=is_in_range,
            is_today=is_today
        )

    def _select_date(self, date: QDate):
        """Handle date selection"""
        if not self.start_date or (self.start_date and self.end_date):
            self.start_date = date
            self.end_date = None
        else:
            if date < self.start_date:
                self.end_date = self.start_date
                self.start_date = date
            else:
                self.end_date = date

        self.refresh_calendar()

    def _change_month(self, delta: int):
        """Change the displayed month"""
        if delta < 0:
            if self.current_month == 1:
                self.current_month = 12
                self.current_year -= 1
            else:
                self.current_month -= 1
        else:
            if self.current_month == 12:
                self.current_month = 1
                self.current_year += 1
            else:
                self.current_month += 1

        self.refresh_calendar()

    def refresh_calendar(self):
        """Refresh calendar display"""
        self._populate_calendar_grid(self.calendar_grid, self.current_month, self.current_year)
        self.month_label.setText(f"{calendar.month_name[self.current_month]} {self.current_year}")

    def _apply_selection(self):
        """Apply the selected date range"""
        if self.start_date and self.end_date:
            self.original_start_date = self.start_date
            self.original_end_date = self.end_date
            self.date_range_changed.emit(self.start_date, self.end_date)

    def _cancel_selection(self):
        """Cancel the selection - restore original and close"""
        self.start_date = self.original_start_date
        self.end_date = self.original_end_date
        self.refresh_calendar()

    def get_date_range(self) -> tuple:
        """Get the selected date range"""
        return (self.start_date, self.end_date)