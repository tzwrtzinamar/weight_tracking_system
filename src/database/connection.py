"""
Database connection configuration and management
"""
import pyodbc
import logging
from config import settings

logger = logging.getLogger(__name__)


def get_connection_string():
    """Build and return database connection string based on authentication method"""
    if settings.DB_AUTH_METHOD == 'windows':
        conn_str = (
            r'DRIVER={ODBC Driver 17 for SQL Server};'
            f'SERVER={settings.DB_SERVER};'
            f'DATABASE={settings.DB_NAME};'
            r'Trusted_Connection=yes;'
        )
    else:
        conn_str = (
            r'DRIVER={ODBC Driver 17 for SQL Server};'
            f'SERVER={settings.DB_SERVER};'
            f'DATABASE={settings.DB_NAME};'
            f'UID={settings.DB_USER};'
            f'PWD={settings.DB_PASSWORD};'
        )
    return conn_str


def get_connection():
    """
    Create and return a database connection

    Returns:
        pyodbc.Connection: Database connection

    Raises:
        ConnectionError: If connection fails
    """
    try:
        conn_str = get_connection_string()
        conn = pyodbc.connect(conn_str)
        return conn
    except pyodbc.Error as e:
        logger.error(f"Database connection failed: {e}")
        raise ConnectionError(f"Failed to connect to database: {e}")


def test_connection():
    """
    Test database connection

    Returns:
        bool: True if connection successful
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        logger.info("Database connection test successful")
        return result[0] == 1
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return False