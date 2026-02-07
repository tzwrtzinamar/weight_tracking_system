"""
Change detector - monitors tblEvents for new records using SQL Server Change Tracking
"""
import logging
import threading
import time
from typing import Callable, List, Dict, Optional
from config import settings
from src.database import get_connection

logger = logging.getLogger(__name__)


class ChangeDetector:
    """Detects new records in tblEvents using Change Tracking"""

    def __init__(self):
        self._last_version: Optional[int] = None
        self._stop_flag = False
        self._thread: Optional[threading.Thread] = None

        # Table configuration
        self._table_name = settings.TABLE_EVENTS
        self._primary_key = settings.PRIMARY_KEY_EVENTS

    def initialize(self):
        """Initialize change tracking version"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT CHANGE_TRACKING_CURRENT_VERSION()")
            self._last_version = cursor.fetchone()[0]
            cursor.close()
            conn.close()

            logger.info(f"Change detector initialized: Version={self._last_version}")

        except Exception as e:
            logger.error(f"Change detector init failed: {e}")
            raise

    def get_new_records(self) -> List[Dict]:
        """
        Check for new records since last check

        Returns:
            List[Dict]: New records with their data
        """
        if self._last_version is None:
            self.initialize()

        query = """
            SELECT 
                t.*,
                ct.SYS_CHANGE_VERSION
            FROM {table} t
            RIGHT OUTER JOIN CHANGETABLE(CHANGES {table}, ?) AS ct
                ON t.{pk} = ct.{pk}
            WHERE ct.SYS_CHANGE_OPERATION = 'I'
            ORDER BY ct.SYS_CHANGE_VERSION
        """.format(
            table=self._table_name,
            pk=self._primary_key
        )

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(query, self._last_version)

            # Get column names
            columns = [column[0] for column in cursor.description]

            # Fetch all new records
            rows = cursor.fetchall()
            cursor.close()
            conn.close()

            # Convert to list of dictionaries
            new_records = []
            for row in rows:
                record = dict(zip(columns, row))
                new_records.append(record)
                # Update last version
                self._last_version = record['SYS_CHANGE_VERSION']

            if new_records:
                logger.info(f"Change detector: Found {len(new_records)} new record(s)")

            return new_records

        except Exception as e:
            logger.error(f"Change detector query failed: {e}")
            raise

    def start_monitoring(self, callback: Callable[[Dict], None], poll_interval: int = None):
        """
        Start monitoring for changes (blocking)

        Args:
            callback: Function to call for each new record
            poll_interval: Seconds between polls (default from settings)
        """
        if poll_interval is None:
            poll_interval = settings.POLL_INTERVAL

        self._stop_flag = False
        self.initialize()

        logger.info(f"Change monitoring started: Table={self._table_name}, Interval={poll_interval}s")

        try:
            while not self._stop_flag:
                try:
                    new_records = self.get_new_records()

                    for record in new_records:
                        try:
                            callback(record)
                        except Exception as e:
                            event_id = record.get(self._primary_key, 'unknown')
                            logger.error(f"Callback error: EventID={event_id}, Error={e}")

                    time.sleep(poll_interval)

                except KeyboardInterrupt:
                    raise
                except Exception as e:
                    logger.error(f"Change monitoring error: {e}")
                    time.sleep(poll_interval)

        except KeyboardInterrupt:
            logger.info("Change monitoring stopped by user")

        logger.info("Change monitoring loop ended")

    def start_monitoring_async(self, callback: Callable[[Dict], None], poll_interval: int = None):
        """
        Start monitoring for changes in a background thread (non-blocking)

        Args:
            callback: Function to call for each new record
            poll_interval: Seconds between polls (default from settings)
        """
        self._stop_flag = False
        self._thread = threading.Thread(
            target=self.start_monitoring,
            args=(callback, poll_interval),
            daemon=True
        )
        self._thread.start()
        logger.info("Change detector started (async)")

    def stop_monitoring(self, timeout: int = 5):
        """Stop the monitoring loop"""
        logger.info("Change monitoring stopping...")
        self._stop_flag = True

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=timeout)
            if self._thread.is_alive():
                logger.warning("Change detector thread did not stop in time")
            else:
                logger.info("Change detector thread stopped")

        self._thread = None