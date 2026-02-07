"""
Database queries for employee data
"""
import logging
from typing import Optional, Dict
from config import settings
from src.database.helpers import execute_query

logger = logging.getLogger(__name__)


def get_employee_by_id(emp_id: int) -> Optional[Dict]:
    """
    Get employee information by ID

    Args:
        emp_id: Employee ID (IdEmpNum from tblEvents)

    Returns:
        dict: Employee info or None if not found
            - EmployeeId: int
            - tLastName: str
            - tFirstName: str
            - tMiddleName: str
    """
    query = """
        SELECT 
            {pk},
            tLastName,
            tFirstName,
            tMiddleName
        FROM {table}
        WHERE {pk} = ?
    """.format(
        pk=settings.PRIMARY_KEY_EMPLOYEES,
        table=settings.TABLE_EMPLOYEES
    )

    try:
        results = execute_query(query, (emp_id,))

        if not results:
            logger.warning(f"Employee not found: ID={emp_id}")
            return None

        row = results[0]
        return {
            'EmployeeId': row[0],
            'tLastName': row[1] or '',
            'tFirstName': row[2] or '',
            'tMiddleName': row[3] or '',
        }

    except Exception as e:
        logger.error(f"Employee query failed: ID={emp_id}, Error={e}")
        raise