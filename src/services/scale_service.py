"""
Scale service - high-level weight reading with business logic
Handles retries, validation
Uses shared serial connection from ScaleMonitor
"""
import time
import logging
from typing import Optional
from config import settings
from src.hardware.scales import parse_scale_response, validate_reading
from src.hardware.scales.serial_scale import get_serial_scale

logger = logging.getLogger(__name__)


def read_weight() -> Optional[float]:
    """
    Read validated weight from scale with retries
    Uses shared serial connection

    Returns:
        float: Weight in kg or None if failed
    """
    scale = get_serial_scale()
    max_attempts = settings.SCALE_MAX_ATTEMPTS

    # Ensure connected
    if not scale.is_connected():
        if not scale.connect():
            logger.error("Scale service: Connection failed")
            return None

    for attempt in range(max_attempts):
        try:
            # Read raw data
            raw_data = scale.read_raw()

            if not raw_data:
                time.sleep(0.1)
                continue

            # Parse response
            reading = parse_scale_response(raw_data)

            # Validate (must be stable)
            if validate_reading(reading):
                logger.info(f"Scale weight: {reading.weight}kg")
                return reading.weight

            time.sleep(0.1)

        except Exception as e:
            logger.error(f"Scale service error: {e}")
            time.sleep(0.1)

    logger.error(f"Scale read failed after {max_attempts} attempts")
    return None