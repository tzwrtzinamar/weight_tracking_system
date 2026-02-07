"""
Queue worker - processes actions from the queue_structure
Single worker thread with exclusive access to resources
"""
import logging
import threading
import queue as queue_module
from src.queue_structure.action_queue import get_queue
from src.core import get_hardware_state

logger = logging.getLogger(__name__)


class QueueWorker:
    """
    Worker thread that processes actions from the queue_structure
    Ensures exclusive access to shared resources
    """

    def __init__(self, card_processor, print_processor, reprint_processor, manual_entry_processor, reprint_record_processor):
        """
        Initialize worker with processor functions

        Args:
            card_processor: Function to process card events - func(event_record) -> bool
            print_processor: Function to process print requests - func() -> bool
            reprint_processor: Function to process reprint requests - func() -> bool
            manual_entry_processor: Function to process manual entries - func(form_data) -> bool
            reprint_record_processor:  Function to process print row from reporting tab - func(form_data) -> bool
        """
        self._card_processor = card_processor
        self._print_processor = print_processor
        self._reprint_processor = reprint_processor
        self._manual_entry_processor = manual_entry_processor
        self._reprint_record_processor = reprint_record_processor
        self._stop_flag = False
        self._thread = None
        self._queue = get_queue()

    def start(self):
        """Start the worker thread"""
        self._stop_flag = False
        self._thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._thread.start()
        logger.info("Queue worker started")

    def stop(self, timeout=5):
        """
        Stop the worker thread

        Args:
            timeout: Seconds to wait for thread to finish
        """
        logger.info("Queue worker stopping...")
        self._stop_flag = True

        if self._thread:
            self._thread.join(timeout=timeout)

        logger.info("Queue worker stopped")

    def _worker_loop(self):
        """Main worker loop - processes actions from queue_structure"""
        hardware_state = get_hardware_state()

        while not self._stop_flag:
            try:
                # Wait for action
                try:
                    action = self._queue.get(timeout=1.0)
                except queue_module.Empty:
                    continue

                # Process action
                action_type = action['type']

                # Gate card events - wait for vehicle change
                if action_type == 'card_event' and 'c, ' not in action['card_type'] and not hardware_state.vehicle_changed:
                    logger.warning("Card event dropped - vehicle has not changed yet")
                    self._queue.mark_completed(action_type, success=False)
                    self._queue.task_done()
                    continue

                self._queue.mark_started(action_type)

                success = self._process_action(action)

                self._queue.mark_completed(action_type, success=success)
                self._queue.task_done()

            except Exception as e:
                logger.error(f"Queue worker error: {e}", exc_info=True)

    def _process_action(self, action):
        """
        Process a single action

        Args:
            action: Action dictionary

        Returns:
            bool: True if successful
        """
        action_type = action['type']

        try:
            if action_type == 'card_event':
                return self._card_processor(action['data'])

            elif action_type == 'print_weight':
                return self._print_processor()

            elif action_type == 'reprint_last':
                return self._reprint_processor()

            elif action_type == 'manual_entry':
                if self._manual_entry_processor:
                    return self._manual_entry_processor(action['data'])
                else:
                    logger.error("Manual entry processor not configured")
                    return False

            elif action_type == 'reprint_record':
                if self._reprint_record_processor:
                    return self._reprint_record_processor(action['data'])
                else:
                    logger.error("Reprint record processor not configured")
                    return False

            else:
                logger.error(f"Unknown action type: {action_type}")
                return False

        except Exception as e:
            logger.error(f"Error processing {action_type}: {e}", exc_info=True)
            return False


# Singleton worker instance
_worker = None


def start_worker(card_processor, print_processor, reprint_processor, manual_entry_processor, reprint_record_processor):
    """
    Start the queue_structure worker

    Args:
        card_processor: Function to process card events
        print_processor: Function to process print requests
        reprint_processor: Function to process reprint requests
        manual_entry_processor: Function to process manual entries
        reprint_record_processor: Function to process print row from reporting tab
    """
    global _worker
    _worker = QueueWorker(card_processor, print_processor, reprint_processor, manual_entry_processor, reprint_record_processor)
    _worker.start()


def stop_worker():
    """Stop the queue_structure worker"""
    global _worker
    if _worker:
        _worker.stop()
        _worker = None