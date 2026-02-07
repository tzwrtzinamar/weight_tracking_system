"""
Action queue_structure for serializing all weighing operations
Thread-safe queue_structure with monitoring capabilities
"""
import queue
import threading
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ActionQueue:
    """
    Thread-safe action queue_structure with statistics tracking
    Singleton pattern - use get_queue() to access
    """

    def __init__(self):
        self._queue = queue.Queue()
        self._stats = {
            'total_processed': 0,
            'total_errors': 0,
            'in_progress': None,
            'current_action_start_time': None
        }
        self._stats_lock = threading.Lock()

    def add_card_event(self, event_record):
        """
        Add card event to processing queue_structure

        Args:
            event_record: Dictionary containing event data from tblEvents
        """
        action = {
            'type': 'card_event',
            'data': event_record,
            'card_type': event_record.get('tFullName', 'unknown'),
            'timestamp': datetime.now()
        }
        self._queue.put(action)

        event_id = event_record.get('IdAutoEvents', 'unknown')
        logger.info(f"Queue: Card event added, EventID={event_id}, Size={self.size}")

    def add_print_weight(self):
        """Add print weight button action to queue_structure"""
        action = {
            'type': 'print_weight',
            'timestamp': datetime.now()
        }
        self._queue.put(action)
        logger.info(f"Queue: Print weight added, Size={self.size}")

    def add_reprint_last(self):
        """Add reprint last receipt action to queue_structure"""
        action = {
            'type': 'reprint_last',
            'timestamp': datetime.now()
        }
        self._queue.put(action)
        logger.info(f"Queue: Reprint added, Size={self.size}")

    def add_manual_entry(self, form_data: dict):
        """
        Add manual entry action to queue

        Args:
            form_data: Dictionary containing manual entry form data
        """
        action = {
            'type': 'manual_entry',
            'data': form_data,
            'timestamp': datetime.now()
        }
        self._queue.put(action)
        logger.info(f"Queue: Manual entry added, Size={self.size}")

    def add_reprint_record(self, record_data: dict):
        """
        Add reprint record action to queue (from reporting tab)

        Args:
            record_data: Dictionary containing record data from table row
        """
        action = {
            'type': 'reprint_record',
            'data': record_data,
            'timestamp': datetime.now()
        }
        self._queue.put(action)
        record_id = record_data.get('Record ID', 'unknown')
        logger.info(f"Queue: Reprint record added, RecordID={record_id}, Size={self.size}")

    def get(self, timeout=1.0):
        """
        Get next action from queue_structure

        Args:
            timeout: Seconds to wait for action

        Returns:
            dict: Action data or raises queue_structure.Empty
        """
        return self._queue.get(timeout=timeout)

    def task_done(self):
        """Mark current task as complete"""
        self._queue.task_done()

    def join(self):
        """Wait for all tasks to complete"""
        self._queue.join()

    @property
    def size(self):
        """Current queue_structure size"""
        return self._queue.qsize()

    @property
    def is_empty(self):
        """Check if queue_structure is empty"""
        return self._queue.empty()

    def get_status(self):
        """
        Get current queue_structure status for monitoring

        Returns:
            dict: Queue statistics
        """
        with self._stats_lock:
            processing_time = 0
            if self._stats['current_action_start_time']:
                processing_time = (datetime.now() - self._stats['current_action_start_time']).total_seconds()

            return {
                'size': self.size,
                'total_processed': self._stats['total_processed'],
                'total_errors': self._stats['total_errors'],
                'in_progress': self._stats['in_progress'],
                'processing_time': processing_time
            }

    def mark_started(self, action_type):
        """Mark action as started (for stats tracking)"""
        with self._stats_lock:
            self._stats['in_progress'] = action_type
            self._stats['current_action_start_time'] = datetime.now()

    def mark_completed(self, action_type, success=True):
        """
        Mark action as completed (for stats tracking)

        Args:
            action_type: Type of action completed
            success: Whether action succeeded
        """
        with self._stats_lock:
            duration = 0
            if self._stats['current_action_start_time']:
                duration = (datetime.now() - self._stats['current_action_start_time']).total_seconds()

            self._stats['in_progress'] = None
            self._stats['current_action_start_time'] = None

            if success:
                self._stats['total_processed'] += 1
            else:
                self._stats['total_errors'] += 1

            status = "OK" if success else "FAILED"
            logger.info(f"Queue: Action {action_type} {status}, Duration={duration:.2f}s")


# Singleton instance
_action_queue = None


def get_queue():
    """
    Get the action queue_structure singleton

    Returns:
        ActionQueue: The singleton queue_structure instance
    """
    global _action_queue
    if _action_queue is None:
        _action_queue = ActionQueue()
    return _action_queue