"""
Main entry point for the weight tracking system
Queue-based architecture with PyQt6 UI
"""
import sys
import logging

from PyQt6.QtWidgets import QApplication

from config import settings
from src.utils.logger import setup_logging
from src.queue_structure import get_queue, start_worker, stop_worker
from src.event_processor import process_card_event, process_print_weight, process_reprint_last, process_manual_entry, process_reprint_record
from src.change_detector import ChangeDetector
from src.hardware.io_modules import Adam6060
from src.monitoring import start_monitoring, stop_monitoring, start_scale_monitoring, stop_scale_monitoring
from src.ui import MainWindow

# Global detector reference for cleanup
detector: ChangeDetector = None


def process_new_event(event_record):
    """
    Card event detected - add to queue for processing

    Args:
        event_record: Dictionary containing the event data
    """
    logger = logging.getLogger(__name__)
    event_id = event_record.get(settings.PRIMARY_KEY_EVENTS)
    emp_id = event_record.get(settings.EMPLOYEE_ID_IN_EVENTS)

    logger.info(f"Card event detected: EventID={event_id}, EmployeeID={emp_id}")
    get_queue().add_card_event(event_record)


def main():
    """Main function - starts backend services and UI"""
    global detector

    # Setup logging first
    log_file = setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("Weight Tracking System v2.0 (Queue Architecture + UI)")
    logger.info(f"Environment: {'DEVELOPMENT' if settings.DEVELOPMENT else 'PRODUCTION'}")
    logger.info(f"Log: {log_file}")
    logger.info("=" * 60)

    # Initialize Qt application
    app = QApplication(sys.argv)
    exit_code = 1

    try:
        # Validate settings
        settings.validate_settings()

        # Test ADAM connection
        adam = Adam6060()
        if not adam.connect():
            logger.warning("ADAM-6060 connection failed - continuing anyway")
        else:
            logger.info("ADAM-6060 connected")
            adam.disconnect()

        # Start queue worker
        logger.info("Starting queue worker...")
        start_worker(
            card_processor=process_card_event,
            print_processor=process_print_weight,
            reprint_processor=process_reprint_last,
            manual_entry_processor=process_manual_entry,
            reprint_record_processor=process_reprint_record
        )

        # Start photocell monitoring
        logger.info("Starting photocell monitoring...")
        start_monitoring()

        # Start scale monitoring (for UI)
        logger.info("Starting scale monitoring...")
        start_scale_monitoring()

        # Start card event monitoring (async - in background thread)
        logger.info("Starting card event monitoring...")
        detector = ChangeDetector()
        detector.start_monitoring_async(
            callback=process_new_event,
            poll_interval=settings.POLL_INTERVAL
        )

        # Start UI (this blocks until window is closed)
        logger.info("Starting UI...")
        window = MainWindow()
        window.show()

        exit_code = app.exec()

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        exit_code = 1

    finally:
        # Clean shutdown
        logger.info("\n" + "=" * 60)
        logger.info("Shutting down...")
        logger.info("=" * 60)

        try:
            if detector:
                detector.stop_monitoring()
        except Exception as e:
            logger.error(f"Error stopping change detector: {e}")

        try:
            stop_scale_monitoring()
        except Exception as e:
            logger.error(f"Error stopping scale monitoring: {e}")

        try:
            stop_worker()
        except Exception as e:
            logger.error(f"Error stopping queue worker: {e}")

        try:
            stop_monitoring()
        except Exception as e:
            logger.error(f"Error stopping photocell monitoring: {e}")

        logger.info("System stopped")

    sys.exit(exit_code)


if __name__ == '__main__':
    main()