"""
Logging configuration with daily rotation and retention
"""
import sys
import logging
from pathlib import Path
from logging.handlers import TimedRotatingFileHandler

from config import settings


def setup_logging() -> Path:
    """
    Setup logging with daily rotation and retention policy

    Returns:
        Path: The log file path
    """
    # Determine log directory based on environment
    if getattr(sys, 'frozen', False):
        # Running as .exe - logs next to executable
        log_dir = Path(sys.executable).parent / 'logs'
    else:
        # Running as script - use settings
        log_dir = settings.LOGS_DIR

    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / 'weight_tracking.log'

    # Daily rotation, keep LOG_RETENTION_DAYS days
    file_handler = TimedRotatingFileHandler(
        log_file,
        when='midnight',
        interval=1,
        backupCount=settings.LOG_RETENTION_DAYS,
        encoding='utf-8'
    )
    file_handler.suffix = "%Y%m%d"

    console_handler = logging.StreamHandler(sys.stdout)

    # Different levels for file vs console
    if settings.DEVELOPMENT:
        file_handler.setLevel(logging.DEBUG)
        console_handler.setLevel(logging.DEBUG)
    else:
        file_handler.setLevel(logging.INFO)
        console_handler.setLevel(logging.INFO)

    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    # Reduce noisy libraries
    logging.getLogger('pymodbus').setLevel(logging.WARNING)

    return log_file