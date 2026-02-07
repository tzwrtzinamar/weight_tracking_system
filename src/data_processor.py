"""
Data processor - coordinates business logic based on employee type
Routes to specialized handlers based on vehicle type
"""
import logging
from src.handlers.vehicle_handler import handle_vehicle
from src.handlers.vkt_handler import handle_vkt
from src.handlers.cv_handler import handle_cv
from src.handlers.bucket_handler import handle_bucket

logger = logging.getLogger(__name__)


def process_weighing(employee, weight, event_id):
    """
    Process employee and weight data based on vehicle type

    Args:
        employee: dict with employee info (tLastName, tFirstName, tMiddleName)
        weight: float weight value in kg
        event_id: int, the IdAutoEvents from tblEvents

    Returns:
        bool: True if processed successfully
    """
    last_name = employee.get('tLastName', '').strip().lower()
    first_name = employee.get('tFirstName', '').strip()

    # Route to appropriate handler
    if last_name == 'v':
        return handle_vehicle(employee, weight, event_id) , last_name

    elif last_name == 'vkt':
        return handle_vkt(employee, weight, event_id) , last_name

    elif last_name == 'cv':
        return handle_cv(employee, weight, event_id), last_name

    elif last_name == 'c':
        return handle_bucket(employee, weight, event_id) , last_name

    else:
        logger.warning(f"Unknown vehicle type: Type={last_name}, Name={first_name}, EventID={event_id}")
        return False, last_name