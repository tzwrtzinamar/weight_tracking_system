"""
Data repository for reporting tab - queries tblWeightRecords
"""
import logging
from datetime import date
from typing import Optional

from src.database.connection import get_connection
from src.ui.reporting.weight_record import WeightRecord
from config import settings

logger = logging.getLogger(__name__)


class DataRepository:
    """Handles data access for weight records reporting"""

    SELECT_COLUMNS = """
        IdWeightRecord,
        VehicleIdentifier,
        BucketIdentifier,
        StartDateTime,
        EndDateTime,
        FirstWeight,
        SecondWeight,
        NetWeight,
        TareBucket,
        Status
    """

    def _fetch_all(self, query: str, params: tuple = ()) -> list[dict]:
        """Execute query and return all results as list of dicts"""
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            cursor.close()
            return [dict(zip(columns, row)) for row in rows]
        finally:
            conn.close()

    def _fetch_one(self, query: str, params: tuple = ()) -> Optional[dict]:
        """Execute query and return single result as dict"""
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            columns = [column[0] for column in cursor.description]
            row = cursor.fetchone()
            cursor.close()
            return dict(zip(columns, row)) if row else None
        finally:
            conn.close()

    def get_filtered_records(
        self,
        date_start: Optional[date] = None,
        date_end: Optional[date] = None,
        vehicle_type: Optional[str] = None,
        status: Optional[str] = None,
        vehicle_identifier: Optional[str] = None,
        record_id: Optional[int] = None
    ) -> list[WeightRecord]:
        """Get weight records matching filters"""
        table = settings.TABLE_WEIGHT_RECORDS
        query = f"""
            SELECT {self.SELECT_COLUMNS}
            FROM {table}
            WHERE 1=1
        """
        params = []

        if date_start:
            query += " AND CAST(StartDateTime AS DATE) >= ?"
            params.append(date_start)

        if date_end:
            query += " AND CAST(StartDateTime AS DATE) <= ?"
            params.append(date_end)

        if vehicle_type and vehicle_type != "All":
            query += " AND VehicleType = ?"
            params.append(vehicle_type)

        if status and status != "All":
            query += " AND Status = ?"
            params.append(status)

        if vehicle_identifier:
            query += " AND VehicleIdentifier LIKE ?"
            params.append(f"%{vehicle_identifier}%")

        if record_id:
            query += " AND IdWeightRecord = ?"
            params.append(record_id)

        query += " ORDER BY IdWeightRecord"

        rows = self._fetch_all(query, tuple(params))
        return [WeightRecord.from_db_row(row) for row in rows]

    def get_record_by_id(self, record_id: int) -> Optional[WeightRecord]:
        """Get single record by ID"""
        table = settings.TABLE_WEIGHT_RECORDS
        query = f"""
            SELECT {self.SELECT_COLUMNS}
            FROM {table}
            WHERE IdWeightRecord = ?
        """
        row = self._fetch_one(query, (record_id,))
        return WeightRecord.from_db_row(row) if row else None