"""
Database query helper functions
Provides execute_query and execute_non_query utilities
"""
import logging
from contextlib import contextmanager
from src.database.connection import get_connection

logger = logging.getLogger(__name__)


@contextmanager
def get_db_connection():
    """
    Context manager for database connections
    Handles commit/rollback automatically
    """
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database transaction error: {e}")
        raise
    finally:
        conn.close()


def execute_query(query, params=None):
    """
    Execute a SELECT query and return results

    Args:
        query: SQL query string
        params: Query parameters tuple

    Returns:
        list: Query results (list of tuples)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor.fetchall()


def execute_non_query(query, params=None):
    """
    Execute an INSERT/UPDATE/DELETE query

    Args:
        query: SQL query string
        params: Query parameters tuple

    Returns:
        int: Number of rows affected
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        conn.commit()
        return cursor.rowcount