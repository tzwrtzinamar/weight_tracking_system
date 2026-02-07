"""
Database module
Provides connection management and query helpers
"""
from src.database.helpers import execute_query, execute_non_query
from src.database.connection import get_connection, test_connection
from src.database.employees import get_employee_by_id

__all__ = [
    'execute_query',
    'execute_non_query',
    'get_connection',
    'test_connection',
    'get_employee_by_id'
]