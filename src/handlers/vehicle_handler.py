"""
Vehicle handler
Handles two-step weighing process (first weighing → second weighing)
"""
import logging
from src.database.weight_records import (
    find_pending_vehicle,
    create_pending_vehicle,
    finish_vehicle_record
)
from src.services.printer_service import print_first_weighing, print_second_weighing

logger = logging.getLogger(__name__)


def handle_vehicle(employee, weight, event_id):
    """
    Handle Vehicle (v) case
    Two-step process: Create pending record on first weighing, finish on second

    Args:
        employee: Employee dict with tFirstName (vehicle ID)
        weight: Measured weight in kg
        event_id: Event ID

    Returns:
        bool: True if successful, False otherwise
    """
    vehicle_identifier = employee.get('tFirstName', '').strip()

    try:
        # Check for existing pending record
        existing = find_pending_vehicle(vehicle_identifier)

        if not existing:
            # FIRST WEIGHING - Create new pending record
            result = create_pending_vehicle(vehicle_identifier, weight, event_id)

            if not result:
                logger.error(f"Vehicle first weighing insert failed: Vehicle={vehicle_identifier}")
                return False

            record_id = result[0]
            start_datetime = result[1]

            # Print first weighing receipt
            print_first_weighing(vehicle_identifier, weight, start_datetime)

            logger.info(
                f"Vehicle first weighing: Vehicle={vehicle_identifier}, Weight={weight}kg, ID={record_id}, Status=Pending")

            return True

        else:
            # SECOND WEIGHING - Update existing record to finished
            record_id = existing[0]
            first_weight = float(existing[1])

            # Calculate net weight
            net_weight = abs(weight - first_weight)

            result = finish_vehicle_record(record_id, weight, net_weight, event_id)

            if not result:
                logger.error(f"Vehicle second weighing update failed: Vehicle={vehicle_identifier}, ID={record_id}")
                return False

            start_datetime = result[0]
            end_datetime = result[1]

            # Print second weighing receipt
            print_second_weighing(
                record_id, vehicle_identifier,
                first_weight, weight, net_weight,
                start_datetime, end_datetime
            )

            logger.info(
                f"Vehicle completed: Vehicle={vehicle_identifier}, First={first_weight}kg, Second={weight}kg, Net={net_weight}kg, ID={record_id}, Status=Finished")

            return True

    except Exception as e:
        logger.error(f"Vehicle processing failed: Vehicle={vehicle_identifier}, Error={e}", exc_info=True)
        return False