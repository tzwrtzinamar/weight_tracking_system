"""
Table header with results count and data actions
"""
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel
from PyQt6.QtCore import pyqtSignal

from src.ui.shared.widgets.action_button import SecondaryButton
from src.ui.styles import (
    TABLE_HEADER_HEIGHT,
    SPACING_MD,
    SPACING_XL,
    get_table_header_style,
    get_table_header_label_style
)


class TableHeader(QFrame):
    """Header for data table with results count and actions"""

    # Signals
    save_clicked = pyqtSignal()
    print_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.results_label: QLabel | None = None

        self._init_ui()

    def _init_ui(self):
        """Initialize the table header UI"""
        self.setStyleSheet(get_table_header_style())
        self.setFixedHeight(TABLE_HEADER_HEIGHT)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(SPACING_XL, 0, SPACING_XL, 0)
        layout.setSpacing(SPACING_MD)

        self._add_results_section(layout)
        layout.addStretch()
        self._add_actions_section(layout)

    def _add_results_section(self, layout: QHBoxLayout):
        """Add results count section"""
        self.results_label = QLabel("Results: 0 items")
        self.results_label.setStyleSheet(get_table_header_label_style())
        layout.addWidget(self.results_label)

    def _add_actions_section(self, layout: QHBoxLayout):
        """Add action buttons section"""
        save_btn = SecondaryButton("💾 Export")
        save_btn.clicked.connect(self.save_clicked.emit)
        layout.addWidget(save_btn)

        print_btn = SecondaryButton("🖨️ Print")
        print_btn.clicked.connect(self.print_clicked.emit)
        layout.addWidget(print_btn)

    def set_results_count(self, count: int):
        """Update the results count"""
        if count == 1:
            self.results_label.setText("Results: 1 item")
        else:
            self.results_label.setText(f"Results: {count} items")