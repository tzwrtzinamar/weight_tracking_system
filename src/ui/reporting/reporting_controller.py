"""
Controller for reporting tab business logic
"""
from datetime import datetime

from PyQt6.QtWidgets import QFileDialog, QMessageBox

from src.ui.reporting.data_repository import DataRepository
from src.services.export_service import ExportService


class ReportingController:
    """Handles business logic for the reporting tab"""

    # Stack indices (match ReportingTab)
    EMPTY_STATE = 0
    DATA_VIEW = 1
    NO_RESULTS = 2

    # Table headers
    TABLE_HEADERS = [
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

    def __init__(self, filter_bar, table, table_header, content_stack):
        self.filter_bar = filter_bar
        self.table = table
        self.table_header = table_header
        self.content_stack = content_stack
        self.repository = DataRepository()

    def search(self):
        """Search with current filter values"""
        filters = self._read_filter_values()

        records = self.repository.get_filtered_records(
            date_start=filters.get('date_start'),
            date_end=filters.get('date_end'),
            vehicle_type=filters.get('vehicle_type'),
            status=filters.get('status'),
            vehicle_identifier=filters.get('vehicle_identifier'),
            record_id=filters.get('record_id')
        )

        if records:
            self._populate_table(records)
            self.table_header.set_results_count(len(records))
            self.content_stack.setCurrentIndex(self.DATA_VIEW)
        else:
            self.content_stack.setCurrentIndex(self.NO_RESULTS)

    def reset_filters(self):
        """Reset all filters and show empty state"""
        if self.filter_bar.date_input:
            self.filter_bar.date_input.clear_selection()

        if self.filter_bar.vehicle_type_dropdown:
            self.filter_bar.vehicle_type_dropdown.reset()  # Reset to placeholder

        if self.filter_bar.status_dropdown:
            self.filter_bar.status_dropdown.reset()  # Reset to placeholder

        for text_field in self.filter_bar.text_fields:
            text_field.clear()

        self.table.setRowCount(0)
        self.content_stack.setCurrentIndex(self.EMPTY_STATE)

    def export_data(self):
        """Export table data to Excel"""
        if self.table.rowCount() == 0:
            QMessageBox.warning(
                self.table,
                "No Data",
                "There is no data to export."
            )
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"weight_records_{timestamp}.xlsx"

        file_path, _ = QFileDialog.getSaveFileName(
            self.table,
            "Export to Excel",
            default_filename,
            "Excel Files (*.xlsx)"
        )

        if not file_path:
            return

        if not file_path.endswith(".xlsx"):
            file_path += ".xlsx"

        headers = self.TABLE_HEADERS
        data = self._get_table_data()

        success = ExportService.export_to_excel(
            data=data,
            headers=headers,
            file_path=file_path,
            sheet_name="Weight Records"
        )

        if success:
            QMessageBox.information(
                self.table,
                "Export Successful",
                f"Data exported successfully to:\n{file_path}"
            )
        else:
            QMessageBox.critical(
                self.table,
                "Export Failed",
                "Failed to export data. Please try again."
            )

    def print_data(self):
        """Print selected record via queue"""
        selected = self.table.get_selected_row_data()

        if not selected:
            QMessageBox.warning(
                self.table,
                "No Selection",
                "Please select a record to print."
            )
            return

        if selected["Status"] == 'WaitingForBucket' :
            QMessageBox.warning(
                self.table,
                "Pending Weighting",
                "Please select a finished record to print."
            )
            return

        from src.queue_structure.action_queue import get_queue
        get_queue().add_reprint_record(selected)

        QMessageBox.information(
            self.table,
            "Print Queued",
            f"Record {selected['Record ID']} sent to printer."
        )

    def _read_filter_values(self) -> dict:
        """Read current filter values from widgets"""
        filters = {}

        # Date range - convert QDate to Python date
        if self.filter_bar.date_input:
            start, end = self.filter_bar.date_input.get_date_range()

            if start is not None:
                if hasattr(start, 'toPyDate'):
                    filters["date_start"] = start.toPyDate()
                else:
                    filters["date_start"] = start

            if end is not None:
                if hasattr(end, 'toPyDate'):
                    filters["date_end"] = end.toPyDate()
                else:
                    filters["date_end"] = end

        # Vehicle type dropdown
        if self.filter_bar.vehicle_type_dropdown:
            value = self.filter_bar.vehicle_type_dropdown.get_current_item()
            if value and value != "All":  # None means placeholder showing
                filters["vehicle_type"] = value

        # Status dropdown
        if self.filter_bar.status_dropdown:
            value = self.filter_bar.status_dropdown.get_current_item()
            if value and value != "All":  # None means placeholder showing
                filters["status"] = value

        # Text fields: [0] = Vehicle Identifier, [1] = Record ID
        if len(self.filter_bar.text_fields) >= 1:
            vehicle_id = self.filter_bar.text_fields[0].text().strip()
            if vehicle_id:
                filters["vehicle_identifier"] = vehicle_id

        if len(self.filter_bar.text_fields) >= 2:
            record_id = self.filter_bar.text_fields[1].text().strip()
            if record_id:
                try:
                    filters["record_id"] = int(record_id)
                except ValueError:
                    pass

        return filters

    def _populate_table(self, records: list):
        """Populate table with weight records"""
        self.table.setRowCount(0)
        self.table.setColumnCount(len(self.TABLE_HEADERS))
        self.table.setHorizontalHeaderLabels(self.TABLE_HEADERS)

        for record in records:
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)

            row_data = record.to_table_row()
            for col, value in enumerate(row_data):
                from PyQt6.QtWidgets import QTableWidgetItem
                item = QTableWidgetItem(str(value))
                self.table.setItem(row_position, col, item)

    def _get_table_data(self) -> list[list]:
        """Extract data from table widget for export"""
        data = []
        for row in range(self.table.rowCount()):
            row_data = []
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                row_data.append(item.text() if item else "")
            data.append(row_data)
        return data