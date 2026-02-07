"""
Main application window
"""
from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QStackedWidget

from src.ui.header import HeaderWidget
from src.ui.reporting import ReportingTab
from src.ui.monitoring import MonitoringTab
from src.ui.manual_entry import ManualEntryTab
from src.ui.styles import BACKGROUND_COLOR


class MainWindow(QMainWindow):
    """Main application window"""

    # Tab indices
    TAB_MONITORING = 0
    TAB_MANUAL_ENTRY = 1
    TAB_REPORTING = 2

    def __init__(self):
        super().__init__()

        self._header: HeaderWidget | None = None
        self._content_stack: QStackedWidget | None = None
        self._reporting_tab: ReportingTab | None = None
        self._monitoring_tab: MonitoringTab | None = None
        self._manual_entry_tab: ManualEntryTab | None = None

        self._init_window()
        self._init_ui()
        self._connect_signals()

    def _init_window(self):
        """Initialize window properties"""
        self.setWindowTitle("Weight Tracking System")
        self.setMinimumSize(1000, 750)
        self.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")

    def _init_ui(self):
        """Initialize the main UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        self._header = HeaderWidget()
        layout.addWidget(self._header)

        # Content stack for tabs
        self._content_stack = QStackedWidget()

        # Tab 0: Monitoring
        self._monitoring_tab = MonitoringTab()
        self._content_stack.addWidget(self._monitoring_tab)

        # Tab 1: Manual Entry
        self._manual_entry_tab = ManualEntryTab()
        self._content_stack.addWidget(self._manual_entry_tab)

        # Tab 2: Reporting
        self._reporting_tab = ReportingTab()
        self._content_stack.addWidget(self._reporting_tab)

        layout.addWidget(self._content_stack)

    def _connect_signals(self):
        """Connect signals"""
        self._header.tab_changed.connect(self._on_tab_changed)

    def _on_tab_changed(self, index: int):
        """Handle tab change"""
        self._content_stack.setCurrentIndex(index)

    def closeEvent(self, event):
        """Handle window close"""
        if self._monitoring_tab:
            self._monitoring_tab.stop_updates()

        event.accept()