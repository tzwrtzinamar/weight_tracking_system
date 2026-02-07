"""
CV (Vehicle with Bucket) handler
Handles three-step process with bucket matching logic
"""
import logging
from src.database.weight_records import (
    find_pending_cv,
    create_pending_cv,
    update_cv_waiting_for_bucket,
    finish_cv_with_bucket
)
from src.database.orphan_buckets import find_recent_orphan_bucket, mark_orphan_bucket_used
from src.services.printer_service import print_first_weighing, print_cv

logger = logging.getLogger(__name__)


def handle_cv(employee, weight, event_id):
    """
    Handle CV (Vehicle with Bucket) case
    Three possible flows:
    1. First weighing → Create pending
    2. Second weighing + orphan bucket found → Finish immediately
    3. Second weighing + no bucket → Wait for bucket

    Args:
        employee: Employee dict with tFirstName (vehicle ID)
        weight: Measured weight in kg
        event_id: Event ID

    Returns:
        bool: True if successful, False otherwise
    """
    vehicle_identifier = employee.get('tFirstName', '').strip()

    try:
        # Check for existing pending CV record
        existing = find_pending_cv(vehicle_identifier)

        if not existing:
            # FIRST WEIGHING - Create new pending record
            result = create_pending_cv(vehicle_identifier, weight, event_id)

            if not result:
                logger.error(f"CV first weighing insert failed: Vehicle={vehicle_identifier}")
                return False

            record_id = result[0]
            start_datetime = result[1]

            # Print first weighing receipt (same as V)
            print_first_weighing(vehicle_identifier, weight, start_datetime)

            logger.info(
                f"CV first weighing: Vehicle={vehicle_identifier}, Weight={weight}kg, ID={record_id}, Status=Pending")

            return True

        else:
            # SECOND WEIGHING - Check for orphan bucket or wait
            record_id = existing[0]
            first_weight = float(existing[1])

            # Look for orphan bucket (within last 30 seconds)
            orphan_bucket = find_recent_orphan_bucket()

            if orphan_bucket:
                # CASE A: Found orphan bucket - attach and finish immediately
                bucket_id = orphan_bucket[0]
                bucket_identifier = orphan_bucket[1]
                tare_bucket = float(orphan_bucket[2]) if orphan_bucket[2] else 0.0
                third_event_id = orphan_bucket[3]

                # Calculate net weight
                net_weight = (abs(weight - first_weight)) - tare_bucket
                logger.info(f"HEREEEEEEEEEEEEE net weight={net_weight}")

                result = finish_cv_with_bucket(
                    record_id, weight, net_weight, bucket_identifier,
                    tare_bucket, event_id, third_event_id
                )

                if not result:
                    logger.error(
                        f"CV finish with orphan failed: Vehicle={vehicle_identifier}, Bucket={bucket_identifier}, CV_ID={record_id}")
                    return False

                start_datetime = result[0]
                end_datetime = result[1]

                # Mark orphan bucket as used
                mark_orphan_bucket_used(bucket_id, record_id)

                # Print CV receipt
                print_cv(
                    record_id, vehicle_identifier, bucket_identifier,
                    first_weight, weight, tare_bucket, net_weight,
                    start_datetime, end_datetime
                )

                logger.info(
                    f"CV completed with orphan: Vehicle={vehicle_identifier}, Bucket={bucket_identifier}, First={first_weight}kg, Second={weight}kg, Tare={tare_bucket}kg, Net={net_weight}kg, CV_ID={record_id}, Status=Finished")

                return True

            else:
                # CASE B: No orphan bucket - update to WaitingForBucket
                update_cv_waiting_for_bucket(record_id, weight, event_id)

                logger.info(
                    f"CV waiting for bucket: Vehicle={vehicle_identifier}, First={first_weight}kg, Second={weight}kg, CV_ID={record_id}, Status=WaitingForBucket")

                return True

    except Exception as e:
        logger.error(f"CV processing failed: Vehicle={vehicle_identifier}, Error={e}", exc_info=True)
        return False