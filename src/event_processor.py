"""
Event processors - business logic for queue worker
These functions are called by the queue worker
"""
import logging

from src.printing.templates import build_first_weighing, build_second_weighing
from src.database.employees import get_employee_by_id
from src.data_processor import process_weighing
from src.monitoring import set_lights_safe, check_position
from src.services.scale_service import read_weight
from src.services.printer_service import print_ad_hoc_weight, reprint_last
from src.core import get_hardware_state
from config import settings

logger = logging.getLogger(__name__)


def process_card_event(event_record):
    """
    Process card event from queue
    Has exclusive access to all resources

    Args:
        event_record: Dictionary containing event data from tblEvents

    Returns:
        bool: True if successful, False otherwise
    """
    event_id = event_record.get(settings.PRIMARY_KEY_EVENTS)
    emp_id = event_record.get(settings.EMPLOYEE_ID_IN_EVENTS)

    try:
        # Check vehicle position
        if not check_position():
            logger.warning(f"Position check failed: EventID={event_id}, EmployeeID={emp_id}")
            return False

        # Validate event data
        if not emp_id or not event_id:
            logger.error(f"Missing employee or event ID: EventID={event_id}, EmployeeID={emp_id}")
            return False

        # Get employee information
        employee = get_employee_by_id(emp_id)
        if not employee:
            logger.error(f"Employee not found: EmployeeID={emp_id}, EventID={event_id}")
            return False

        # Read weight
        weight = read_weight()
        if weight is None:
            logger.error(f"Weight read failed: EmployeeID={emp_id}, EventID={event_id}")
            return False

        # Lock lights and turn ON both
        get_hardware_state().lights_locked = True
        set_lights_safe(green=True, red=True)

        # Process based on business logic
        success , type_weight = process_weighing(employee, weight, event_id)

        if success and type_weight != 'c':
            # Lock out next card event until vehicle changes
            get_hardware_state().reset_vehicle_changed()
        elif success and type_weight == 'c':
            # we should not lock if a bucket is passed
            pass
        else:
            logger.error(f"Weighing processing failed: EmployeeID={emp_id}, EventID={event_id}")

        return success

    except Exception as e:
        logger.error(f"Card event processing failed: EventID={event_id}, EmployeeID={emp_id}, Error={e}", exc_info=True)
        return False

    """
    finally:
        # Keep lights ON for 3 seconds
        try:
            time.sleep(settings.LIGHTS_ON_DURATION)
            set_lights_safe(green=True, red=True)
        except Exception as e:
            logger.error(f"Error controlling lights: {e}")
    """

def process_print_weight():
    """
    Process print weight button from queue
    Has exclusive access to printer and weight server

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Read current weight
        weight = read_weight()

        if weight is None:
            logger.warning("Print weight failed: Could not read weight")
            return False

        # Print ad-hoc weight receipt
        success = print_ad_hoc_weight(weight)

        if not success:
            logger.warning("Print weight failed: Printer error")

        return success

    except Exception as e:
        logger.error(f"Print weight processing failed: Error={e}", exc_info=True)
        return False


def process_reprint_last():
    """
    Process reprint last button from queue
    Reprints the last cached receipt

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        success = reprint_last()

        if not success:
            logger.warning("Reprint failed - no cached receipt")

        return success

    except Exception as e:
        logger.error(f"Reprint processing failed: Error={e}", exc_info=True)
        return False

def process_manual_entry(form_data: dict):
    """
    Process manual entry from queue
    Inserts record to DB and prints based on selections

    Args:
        form_data: Dictionary containing form data

    Returns:
        bool: True if successful, False otherwise
    """
    from datetime import datetime
    from src.database.weight_records import create_manual_record
    from src.printing.templates import build_first_weighing, build_cv
    from src.services.printer_service import _print_to_thermal, _print_to_epson

    try:
        # Parse form data
        first_weight = int(form_data.get('first_weight') or 0)
        second_weight = int(form_data.get('second_weight') or 0) if form_data.get('second_weight') else None
        tare_bucket = int(form_data.get('tare_bucket') or 0) if form_data.get('tare_bucket') else None
        vehicle_id = form_data.get('vehicle_id', '')
        bucket_id = form_data.get('bucket_id', '') or None
        printer_selection = form_data.get('printer')
        printing_type = form_data.get('printing_type')

        # Parse dates
        date_format = "%d/%m/%Y %H:%M"
        start_datetime = datetime.strptime(form_data.get('start_date'), date_format)
        end_datetime = None
        if form_data.get('end_date'):
            end_datetime = datetime.strptime(form_data.get('end_date'), date_format)

        # Calculate net weight
        net_weight = None
        if second_weight is not None:
            tare = tare_bucket or 0
            net_weight = (abs(second_weight - first_weight)) - tare

        # Insert to database
        result = create_manual_record(
            vehicle_identifier=vehicle_id,
            bucket_identifier=bucket_id,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            first_weight=first_weight,
            second_weight=second_weight,
            net_weight=net_weight,
            tare_bucket=tare_bucket
        )

        if not result:
            logger.error("Manual entry: Failed to insert record to database")
            return False

        record_id, db_start_datetime, db_end_datetime = result
        logger.info(f"Manual entry: Record created, ID={record_id}")

        # Build print content based on printing type
        if printing_type == "1st Weight Printing":
            body_lines = build_first_weighing(
                vehicle_id=vehicle_id,
                weight=first_weight,
                start_datetime=start_datetime
            )
        elif printing_type == "2nd Weight Printing" and (bucket_id is None or tare_bucket is None):
            body_lines = build_second_weighing(
                record_id=record_id,
                vehicle_id=vehicle_id,
                first_weight=first_weight,
                second_weight=second_weight or 0,
                net_weight=net_weight or 0,
                start_datetime=start_datetime,
                end_datetime=end_datetime or start_datetime
            )
        else:  # 2nd Weight Printing
            body_lines = build_cv(
                record_id=record_id,
                vehicle_id=vehicle_id,
                bucket_id=bucket_id or "",
                first_weight=first_weight,
                second_weight=second_weight or 0,
                tare_bucket=tare_bucket or 0,
                net_weight=net_weight or 0,
                start_datetime=start_datetime,
                end_datetime=end_datetime or start_datetime
            )

        # Print based on printer selection
        thermal_success = False
        epson_success = False

        if printer_selection == "All Printers":
            # Print to both printers
            thermal_success = _print_to_thermal(body_lines)
            epson_success = _print_to_epson(body_lines)
            success = thermal_success or epson_success
        elif printer_selection == "Custom Printer":
            # Print to ADAM thermal only
            thermal_success = _print_to_thermal(body_lines)
            success = thermal_success
        elif printer_selection == "Epson Printer":
            # Print to Epson only
            epson_success = _print_to_epson(body_lines)
            success = epson_success
        else:
            logger.error(f"Manual entry: Unknown printer selection: {printer_selection}")
            success = False

        if success:
            logger.info(f"Manual entry: Print successful, RecordID={record_id}, Printer={printer_selection}, Thermal={thermal_success}, Epson={epson_success}")
        else:
            logger.warning(f"Manual entry: Print failed, RecordID={record_id}, Printer={printer_selection}")

        return success

    except Exception as e:
        logger.error(f"Manual entry processing failed: {e}", exc_info=True)
        return False

def process_reprint_record(record_data: dict):
    """
    Process reprint record from reporting tab
    Picks template based on bucket fields, prints to Epson only

    Args:
        record_data: Dictionary containing table row data

    Returns:
        bool: True if successful, False otherwise
    """
    from datetime import datetime
    from src.printing.templates import build_second_weighing, build_cv
    from src.services.printer_service import _print_to_epson

    try:
        record_id = int(record_data.get('Record ID', 0))
        vehicle_id = record_data.get('Vehicle ID', '')
        first_weight = int(record_data.get('1st Weight (kg)', '0').replace(',', '').replace('-', '0'))
        second_weight = int(record_data.get('2nd Weight (kg)', '0').replace(',', '').replace('-', '0'))
        net_weight = int(record_data.get('Net Weight (kg)', '0').replace(',', '').replace('-', '0'))
        tare_bucket = int(record_data.get('Tare Bucket (kg)', '0').replace(',', '').replace('-', '0'))
        bucket_id = record_data.get('Bucket ID', '')
        if bucket_id == '-':
            bucket_id = ''

        # Parse dates
        date_format = "%d/%m/%Y %H:%M"
        start_datetime = datetime.strptime(record_data.get('Start Date', ''), date_format)

        end_date_str = record_data.get('End Date', '')
        end_datetime = datetime.strptime(end_date_str,
                                         date_format) if end_date_str and end_date_str != '-' else start_datetime

        # Pick template based on bucket fields
        has_bucket = bucket_id and bucket_id != '-' and tare_bucket > 0

        if has_bucket:
            body_lines = build_cv(
                record_id=record_id,
                vehicle_id=vehicle_id,
                bucket_id=bucket_id,
                first_weight=first_weight,
                second_weight=second_weight,
                tare_bucket=tare_bucket,
                net_weight=net_weight,
                start_datetime=start_datetime,
                end_datetime=end_datetime
            )
        elif second_weight == 0:
            body_lines = build_first_weighing(
                vehicle_id=vehicle_id,
                weight=first_weight,
                start_datetime=start_datetime
            )
        else:
            body_lines = build_second_weighing(
                record_id=record_id,
                vehicle_id=vehicle_id,
                first_weight=first_weight,
                second_weight=second_weight,
                net_weight=net_weight,
                start_datetime=start_datetime,
                end_datetime=end_datetime
            )

        success = _print_to_epson(body_lines)

        if success:
            logger.info(f"Reprint record OK: RecordID={record_id}")
        else:
            logger.warning(f"Reprint record FAILED: RecordID={record_id}")

        return success

    except Exception as e:
        logger.error(f"Reprint record failed: {e}", exc_info=True)
        return False