"""
Data model for weight records
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class WeightRecord:
    """Represents a single weight record from tblWeightRecords"""

    id_weight_record: int
    vehicle_identifier: str
    bucket_identifier: Optional[str]
    start_datetime: datetime
    end_datetime: Optional[datetime]
    first_weight: float
    second_weight: Optional[float]
    net_weight: Optional[float]
    tare_bucket: Optional[float]
    status: str

    @staticmethod
    def from_db_row(row: dict) -> 'WeightRecord':
        """Create WeightRecord from database row dictionary"""
        return WeightRecord(
            id_weight_record=row['IdWeightRecord'],
            vehicle_identifier=row['VehicleIdentifier'] or '',
            bucket_identifier=row['BucketIdentifier'],
            start_datetime=row['StartDateTime'],
            end_datetime=row['EndDateTime'],
            first_weight=row['FirstWeight'] or 0,
            second_weight=row['SecondWeight'],
            net_weight=row['NetWeight'],
            tare_bucket=row['TareBucket'],
            status=row['Status'] or ''
        )

    def to_table_row(self) -> list:
        """Convert to list for table display"""
        return [
            self.id_weight_record,
            self.vehicle_identifier,
            self.bucket_identifier or '-',
            self._format_datetime(self.start_datetime),
            self._format_datetime(self.end_datetime),
            self._format_weight(self.first_weight),
            self._format_weight(self.second_weight),
            self._format_weight(self.net_weight),
            self._format_weight(self.tare_bucket),
            self.status
        ]

    @staticmethod
    def _format_datetime(dt: Optional[datetime]) -> str:
        """Format datetime for display"""
        if dt is None:
            return '-'
        return dt.strftime('%d/%m/%Y %H:%M')

    @staticmethod
    def _format_weight(weight: Optional[float]) -> str:
        """Format weight for display"""
        if weight is None:
            return '-'
        return f"{int(weight):,}"