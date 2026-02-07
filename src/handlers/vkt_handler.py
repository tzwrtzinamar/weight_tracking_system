"""
VKT (Vehicle Known Tare) handler
Handles single weighing with known tare weight
"""
import logging
from src.database.weight_records import create_vkt_record
from src.services.printer_service import print_vkt

logger = logging.getLogger(__name__)


def handle_vkt(employee, weight, event_id):
    """
    Handle Vehicle Known Tare (vkt) case
    Single weighing with known tare weight

    Args:
        employee: Employee dict with tFirstName (vehicle ID) and tMiddleName (tare weight)
        weight: Measured weight in kg
        event_id: Event ID

    Returns:
        bool: True if successful, False otherwise
    """
    vehicle_identifier = employee.get('tFirstName', '').strip()
    tare_vehicle_str = employee.get('tMiddleName', '').strip()

    # Convert tare vehicle to float
    try:
        tare_vehicle = float(tare_vehicle_str) if tare_vehicle_str else 0.0
    except ValueError:
        logger.error(f"VKT invalid tare: Vehicle={vehicle_identifier}, Tare={tare_vehicle_str}")
        return False

    # Validate: weight must be GREATER THAN tare vehicle
    if weight <= tare_vehicle:
        logger.warning(f"VKT rejected: Vehicle={vehicle_identifier}, Weight={weight}kg <= Tare={tare_vehicle}kg")
        return False

    # Calculate net weight
    net_weight = abs(weight - tare_vehicle)

    # Create VKT record
    try:
        result = create_vkt_record(vehicle_identifier, tare_vehicle, weight, net_weight, event_id)

        if not result:
            logger.error(f"VKT database insert failed: Vehicle={vehicle_identifier}")
            return False

        record_id = result[0]
        start_datetime = result[1]
        end_datetime = result[2]

        # Print receipt
        print_vkt(record_id, vehicle_identifier, tare_vehicle, weight, net_weight, start_datetime, end_datetime)

        # Single summary log for successful processing
        logger.info(f"VKT processed: Vehicle={vehicle_identifier}, Weight={weight}kg, Tare={tare_vehicle}kg, Net={net_weight}kg, ID={record_id}")

        return True

    except Exception as e:
        logger.error(f"VKT processing failed: Vehicle={vehicle_identifier}, Error={e}", exc_info=True)
        return False