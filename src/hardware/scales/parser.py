"""
Scale data parser - transforms raw scale data to structured format
"""
import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class ScaleReading:
    """Structured scale reading"""
    weight: float
    unit: str
    is_stable: bool
    raw_data: str


def parse_scale_response(raw_data: str) -> Optional[ScaleReading]:
    """
    Parse raw scale response into structured data
    Expected format: "1,ST,         10,           0,         0,kg"
    'ST,GS,       0,kg'
    Args:
        raw_data: Raw string from scale

    Returns:
        ScaleReading or None if parse failed
    """
    if not raw_data:
        return None

    try:
        parts = [p.strip() for p in raw_data.split(',')]

        if len(parts) < 4:
            logger.warning(f"Scale parse: expected 4 parts, got {len(parts)}")
            return None

        # Extract values
        status = parts[0]
        weight_str = parts[2].replace(' ', '')
        unit = parts[3]

        # Parse weight
        try:
            weight = float(weight_str)
        except ValueError:
            logger.warning(f"Scale parse: invalid weight value '{weight_str}'")
            return None

        return ScaleReading(
            weight=weight,
            unit=unit,
            is_stable=(status == 'ST'),
            raw_data=raw_data
        )

    except Exception as e:
        logger.error(f"Scale parse error: {e}")
        return None


def validate_reading(reading: ScaleReading) -> bool:
    """
    Validate scale reading meets requirements

    Args:
        reading: Parsed scale reading

    Returns:
        bool: True if valid for use
    """
    if reading is None:
        return False

    # Must be stable
    if not reading.is_stable:
        logger.warning("Scale reading not stable")
        return False

    # Must be kg
    if reading.unit != 'kg':
        logger.warning(f"Scale invalid unit: {reading.unit}")
        return False

    # Weight must be non-negative
    if reading.weight < 0:
        logger.warning(f"Scale negative weight: {reading.weight}")
        return False

    return True