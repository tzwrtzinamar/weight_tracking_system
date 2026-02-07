"""
Bucket handler
Handles bucket cards - either attach to waiting CV or store as orphan
"""
import logging
from src.database.weight_records import find_cv_waiting_for_bucket, attach_bucket_to_cv
from src.database.orphan_buckets import create_orphan_bucket
from src.services.printer_service import print_cv

logger = logging.getLogger(__name__)


def handle_bucket(employee, weight, event_id):
    """
    Handle Bucket (c) case
    Try to attach to CV waiting for bucket, otherwise store as orphan

    Args:
        employee: Employee dict with tFirstName (bucket ID) and tMiddleName (tare weight)
        weight: Measured weight (not used for buckets)
        event_id: Event ID

    Returns:
        bool: True if successful, False otherwise
    """
    bucket_identifier = employee.get('tFirstName', '').strip()
    tare_bucket_str = employee.get('tMiddleName', '').strip()

    # Convert tare bucket to float
    try:
        tare_bucket = float(tare_bucket_str) if tare_bucket_str else 0.0
    except ValueError:
        logger.error(f"Bucket invalid tare: Bucket={bucket_identifier}, Tare={tare_bucket_str}")
        return False

    try:
        # Look for CV waiting for bucket (within 30 seconds)
        cv_record = find_cv_waiting_for_bucket()

        if cv_record:
            # Found CV waiting - attach bucket and finish
            record_id = cv_record[0]
            vehicle_identifier = cv_record[1]
            first_weight = float(cv_record[2])
            second_weight = float(cv_record[3])
            start_datetime = cv_record[5]

            # Calculate net weight
            net_weight = (abs(second_weight - first_weight)) - tare_bucket
            logger.info(f"HEREEEEEEEEEEEEE2 net weight={net_weight}")
            result = attach_bucket_to_cv(record_id, bucket_identifier, tare_bucket, net_weight, event_id)

            if not result:
                logger.error(f"Bucket attach to CV failed: Bucket={bucket_identifier}, CV_ID={record_id}")
                return False

            end_datetime = result[0]

            # Print CV receipt (only when finished)
            print_cv(
                record_id, vehicle_identifier, bucket_identifier,
                first_weight, second_weight, tare_bucket, net_weight,
                start_datetime, end_datetime
            )

            logger.info(
                f"Bucket attached to CV: Bucket={bucket_identifier}, Tare={tare_bucket}kg, Vehicle={vehicle_identifier}, Net={net_weight}kg, CV_ID={record_id}, Status=Finished")

            return True

        else:
            # No CV waiting - store as orphan
            create_orphan_bucket(bucket_identifier, tare_bucket, event_id)

            logger.info(f"Bucket stored as orphan: Bucket={bucket_identifier}, Tare={tare_bucket}kg, Status=Pending")

            return True

    except Exception as e:
        logger.error(f"Bucket processing failed: Bucket={bucket_identifier}, Error={e}", exc_info=True)
        return False