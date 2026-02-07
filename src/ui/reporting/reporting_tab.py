"""
Reporting tab - filters and data table
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QStackedWidget

from src.ui.reporting.reporting_controller import ReportingController
from src.ui.reporting.filter_bar import FilterBar
from src.ui.reporting.data_table import DataTable
from src.ui.shared.widgets import EmptyState, TableHeader
from src.ui.styles import BACKGROUND_COLOR


class ReportingTab(QWidget):
    """Reporting view with filters and data table"""

    # Stack indices
    EMPTY_STATE = 0
    DATA_VIEW = 1
    NO_RESULTS = 2

    def __init__(self, parent=None):
        super().__init__(parent)

        self.filter_bar: FilterBar | None = None
        self.table: DataTable | None = None
        self.table_header: TableHeader | None = None
        self.content_stack: QStackedWidget | None = None
        self.controller: ReportingController | None = None

        self._init_ui()
        self._init_controller()
        self._connect_signals()

    def _init_ui(self):
        """Initialize the reporting tab UI"""
        self.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Title section
        self._add_title_section(layout)

        # Filter bar
        self.filter_bar = FilterBar()
        layout.addWidget(self.filter_bar)

        # Content stack for different states
        self.content_stack = QStackedWidget()

        # State 0: Empty state
        empty_state = EmptyState(
            icon="🔍",
            title="Search for data",
            subtitle="Use the filters above and click Search to load results"
        )
        self.content_stack.addWidget(empty_state)

        # State 1: Data view (header + table)
        data_view = self._create_data_view()
        self.content_stack.addWidget(data_view)

        # State 2: No results
        no_results_state = EmptyState(
            icon="📭",
            title="No results found",
            subtitle="Try adjusting your filters or search criteria"
        )
        self.content_stack.addWidget(no_results_state)

        layout.addWidget(self.content_stack)

    def _add_title_section(self, layout: QVBoxLayout):
        """Add title and subtitle"""
        title = QLabel("Reporting")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1a1a1a;")
        layout.addWidget(title)

        subtitle = QLabel("Search and export your data")
        subtitle.setStyleSheet("font-size: 14px; color: #8E8E93; margin-bottom: 10px;")
        layout.addWidget(subtitle)

    def _create_data_view(self) -> QWidget:
        """Create the data view with table header and table"""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.table_header = TableHeader()
        layout.addWidget(self.table_header)

        self.table = DataTable()
        layout.addWidget(self.table)

        return container

    def _init_controller(self):
        """Initialize the controller with UI references"""
        self.controller = ReportingController(
            filter_bar=self.filter_bar,
            table=self.table,
            table_header=self.table_header,
            content_stack=self.content_stack
        )

    def _connect_signals(self):
        """Connect UI signals to controller methods"""
        self.filter_bar.search_clicked.connect(self.controller.search)
        self.filter_bar.reset_clicked.connect(self.controller.reset_filters)
        self.table_header.save_clicked.connect(self.controller.export_data)
        self.table_header.print_clicked.connect(self.controller.print_data)