"""
Data table component displaying weight records
"""
from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QBrush, QColor

from src.ui.reporting.weight_record import WeightRecord


class DataTable(QTableWidget):
    """Table widget for displaying weight records"""

    # Column headers
    HEADERS = [
        "Record ID",
        "Vehicle ID",
        "Bucket ID",
        "Start Date",
        "End Date",
        "1st Weight (kg)",
        "2nd Weight (kg)",
        "Net Weight (kg)",
        "Tare Bucket (kg)",
        "Status"
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        """Initialize the table structure and styling"""
        self.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-top: none;
                border-bottom-left-radius: 12px;
                border-bottom-right-radius: 12px;
                gridline-color: #f3f4f6;
            }
            QHeaderView::section {
                background-color: #f9fafb;
                color: #6b7280;
                font-weight: 600;
                font-size: 12px;
                letter-spacing: 0.5px;
                padding: 12px 16px;
                border: none;
                border-bottom: 1px solid #e5e7eb;
            }
            QTableWidget::item {
                padding: 12px 16px;
                border-bottom: 1px solid #f3f4f6;
            }
            QTableWidget::item:selected {
                background-color: #93c5fd;
                color: #1a1a1a;
            }
            QTableWidget::item:hover {
                background-color: #f9fafb;
            }
            QTableWidget::item:focus {
                outline: none;
                border: none;
                background-color: #dbeafe;
                color: #1a1a1a;
            }
            QTableWidget:focus {
                outline: none;
                border: 1px solid #e5e7eb;
            }
        """)

        self.setColumnCount(len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)

        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)
        self.setMinimumHeight(600)

        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Configure column widths
        header = self.horizontalHeader()
        for i in range(len(self.HEADERS)):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)

        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

    def populate_data(self, records: list[WeightRecord]):
        """
        Populate the table with weight records

        Args:
            records: List of WeightRecord objects
        """
        self.setRowCount(len(records))

        for row, record in enumerate(records):
            row_data = record.to_table_row()

            # ID - Bold, monospace
            self._add_cell(row, 0, str(row_data[0]), bold=True, monospace=True)

            # Vehicle
            self._add_cell(row, 1, str(row_data[1]))

            # Bucket
            self._add_cell(row, 2, str(row_data[2]))

            # Start datetime
            self._add_cell(row, 3, str(row_data[3]))

            # End datetime
            self._add_cell(row, 4, str(row_data[4]))

            # 1st Weight - monospace
            self._add_cell(row, 5, str(row_data[5]), monospace=True)

            # 2nd Weight - monospace
            self._add_cell(row, 6, str(row_data[6]), monospace=True)

            # Net - monospace, bold
            self._add_cell(row, 7, str(row_data[7]), bold=True, monospace=True)

            # Tare Bucket - monospace
            self._add_cell(row, 8, str(row_data[8]), monospace=True)

            # Status - status column styling
            self._add_cell(row, 9, str(row_data[9]), status_column=True)

    def _add_cell(
        self,
        row: int,
        col: int,
        text: str,
        alignment=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        bold: bool = False,
        monospace: bool = False,
        status_column: bool = False
    ):
        """
        Add a cell to the table with optional styling

        Args:
            row: Row index
            col: Column index
            text: Text to display
            alignment: Text alignment
            bold: Whether to make text bold
            monospace: Whether to use monospace font
            status_column: Whether this is a status column
        """
        item = QTableWidgetItem(text)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        item.setTextAlignment(alignment)

        # Apply font styling
        if bold or monospace:
            font = QFont()
            if bold:
                font.setWeight(QFont.Weight.Medium)
            if monospace:
                font.setFamily("Courier New, Consolas, Monaco, monospace")
            item.setFont(font)

        # Apply background for status columns
        if status_column:
            item.setBackground(QBrush(QColor("#F0F0F5")))

        self.setItem(row, col, item)

    def get_selected_row_data(self) -> dict | None:
        """Get data from the currently selected row as a dictionary"""
        selected_rows = self.selectionModel().selectedRows()
        if not selected_rows:
            return None

        row = selected_rows[0].row()
        data = {}
        for col in range(self.columnCount()):
            header = self.HEADERS[col]
            item = self.item(row, col)
            data[header] = item.text() if item else ""

        return data