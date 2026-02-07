"""
Export service for data export functionality
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter


class ExportService:
    """Handles data export to various formats"""

    # Excel styling constants
    HEADER_COLOR = "007FB6"
    BORDER_COLOR = "E8EAED"
    MAX_COLUMN_WIDTH = 50

    @staticmethod
    def export_to_excel(
        data: list[list],
        headers: list[str],
        file_path: str | Path,
        sheet_name: str = "Data"
    ) -> bool:
        """
        Export data to Excel file

        Args:
            data: List of rows, each row is a list of cell values
            headers: List of column headers
            file_path: Path to save the Excel file
            sheet_name: Name of the worksheet

        Returns:
            True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = sheet_name

            # Define styles
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(
                start_color=ExportService.HEADER_COLOR,
                end_color=ExportService.HEADER_COLOR,
                fill_type="solid"
            )
            header_alignment = Alignment(horizontal="center", vertical="center")

            thin_border = Border(
                left=Side(style="thin", color=ExportService.BORDER_COLOR),
                right=Side(style="thin", color=ExportService.BORDER_COLOR),
                top=Side(style="thin", color=ExportService.BORDER_COLOR),
                bottom=Side(style="thin", color=ExportService.BORDER_COLOR)
            )

            # Write headers
            for col_idx, header in enumerate(headers, start=1):
                cell = ws.cell(row=1, column=col_idx, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border

            # Write data
            for row_idx, row_data in enumerate(data, start=2):
                for col_idx, value in enumerate(row_data, start=1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    cell.border = thin_border
                    cell.alignment = Alignment(vertical="center")

            # Auto-adjust column widths
            ExportService._auto_adjust_columns(ws, headers)

            # Freeze header row
            ws.freeze_panes = "A2"

            wb.save(file_path)
            return True

        except Exception as e:
            print(f"Export error: {e}")
            return False

    @staticmethod
    def _auto_adjust_columns(ws, headers: list[str]):
        """Auto-adjust column widths based on content"""
        for col_idx, header in enumerate(headers, start=1):
            column_letter = get_column_letter(col_idx)
            max_length = len(str(header))

            for row in ws.iter_rows(min_row=2, min_col=col_idx, max_col=col_idx):
                for cell in row:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))

            ws.column_dimensions[column_letter].width = min(
                max_length + 2,
                ExportService.MAX_COLUMN_WIDTH
            )