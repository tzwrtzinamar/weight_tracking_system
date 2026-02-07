"""
Database queries for tblWeightRecords
All SQL operations for weight records centralized here
"""
import logging
from src.database import execute_query, execute_non_query

logger = logging.getLogger(__name__)


def find_pending_vehicle(vehicle_identifier):
    """
    Find pending vehicle record

    Args:
        vehicle_identifier: Vehicle identifier (FirstName)

    Returns:
        tuple: (IdWeightRecord, FirstWeight) or None
    """
    query = """
            SELECT IdWeightRecord, FirstWeight
            FROM dbo.tblWeightRecords
            WHERE VehicleIdentifier = ?
              AND VehicleType = 'v'
              AND Status = 'Pending' \
            """

    result = execute_query(query, (vehicle_identifier,))
    return result[0] if result else None


def create_pending_vehicle(vehicle_identifier, weight, event_id):
    """
    Create new pending vehicle record

    Args:
        vehicle_identifier: Vehicle identifier
        weight: First weight in kg
        event_id: Event ID

    Returns:
        tuple: (IdWeightRecord, StartDateTime) or None
    """
    query = """
            INSERT INTO dbo.tblWeightRecords (VehicleType, VehicleIdentifier, BucketIdentifier, \
                                              StartDateTime, EndDateTime, \
                                              FirstWeight, SecondWeight, NetWeight, \
                                              TareVehicle, TareBucket, \
                                              Status, CreatedDate, ModifiedDate, \
                                              FirstIdAutoEvents, SecondIdAutoEvents, ThirdIdAutoEvents)
                OUTPUT INSERTED.IdWeightRecord, INSERTED.StartDateTime
            VALUES (?, ?, ?, GETDATE(), ?, ?, ?, ?, ?, ?, ?, GETDATE(), ?, ?, ?, ?) \
            """

    result = execute_query(query, (
        'v', vehicle_identifier, None,
        None,  # EndDateTime
        weight, None, None,  # FirstWeight, SecondWeight, NetWeight
        None, None,  # TareVehicle, TareBucket
        'Pending',
        None,  # ModifiedDate
        event_id, None, None
    ))

    return result[0] if result else None


def finish_vehicle_record(record_id, second_weight, net_weight, event_id):
    """
    Update pending vehicle record to finished

    Args:
        record_id: Record ID to update
        second_weight: Second weight in kg
        net_weight: Calculated net weight in kg
        event_id: Event ID

    Returns:
        tuple: (StartDateTime, EndDateTime) or None
    """
    query = """
            UPDATE dbo.tblWeightRecords
            SET EndDateTime        = GETDATE(),
                SecondWeight       = ?,
                NetWeight          = ?,
                Status             = 'Finished',
                ModifiedDate       = GETDATE(),
                SecondIdAutoEvents = ? OUTPUT INSERTED.StartDateTime, INSERTED.EndDateTime
            WHERE IdWeightRecord = ? \
            """

    result = execute_query(query, (second_weight, net_weight, event_id, record_id))
    return result[0] if result else None


def create_vkt_record(vehicle_identifier, tare_vehicle, second_weight, net_weight, event_id):
    """
    Create finished VKT record

    Args:
        vehicle_identifier: Vehicle identifier
        tare_vehicle: Vehicle tare weight in kg
        second_weight: Measured weight in kg
        net_weight: Calculated net weight in kg
        event_id: Event ID

    Returns:
        tuple: (IdWeightRecord, StartDateTime, EndDateTime) or None
    """
    query = """
            INSERT INTO dbo.tblWeightRecords (VehicleType, VehicleIdentifier, BucketIdentifier, \
                                              StartDateTime, EndDateTime, \
                                              FirstWeight, SecondWeight, NetWeight, \
                                              TareVehicle, TareBucket, \
                                              Status, CreatedDate, ModifiedDate, \
                                              FirstIdAutoEvents, SecondIdAutoEvents, ThirdIdAutoEvents)
                OUTPUT INSERTED.IdWeightRecord, INSERTED.StartDateTime, INSERTED.EndDateTime
            VALUES (?, ?, ?, GETDATE(), GETDATE(), ?, ?, ?, ?, ?, ?, GETDATE(), ?, ?, ?, ?) \
            """

    result = execute_query(query, (
        'vkt', vehicle_identifier, None,
        None, second_weight, net_weight,  # FirstWeight=NULL, SecondWeight, NetWeight
        tare_vehicle, None,  # TareVehicle, TareBucket=NULL
        'Finished',
        None,  # ModifiedDate=NULL
        event_id, None, None
    ))

    return result[0] if result else None


def find_pending_cv(vehicle_identifier):
    """
    Find pending CV record

    Args:
        vehicle_identifier: Vehicle identifier

    Returns:
        tuple: (IdWeightRecord, FirstWeight, CreatedDate) or None
    """
    query = """
            SELECT IdWeightRecord, FirstWeight, CreatedDate
            FROM dbo.tblWeightRecords
            WHERE VehicleIdentifier = ?
              AND VehicleType = 'cv'
              AND Status = 'Pending' \
            """

    result = execute_query(query, (vehicle_identifier,))
    return result[0] if result else None


def create_pending_cv(vehicle_identifier, weight, event_id):
    """
    Create new pending CV record

    Args:
        vehicle_identifier: Vehicle identifier
        weight: First weight in kg
        event_id: Event ID

    Returns:
        tuple: (IdWeightRecord, StartDateTime) or None
    """
    query = """
            INSERT INTO dbo.tblWeightRecords (VehicleType, VehicleIdentifier, BucketIdentifier, \
                                              StartDateTime, EndDateTime, \
                                              FirstWeight, SecondWeight, NetWeight, \
                                              TareVehicle, TareBucket, \
                                              Status, CreatedDate, ModifiedDate, \
                                              FirstIdAutoEvents, SecondIdAutoEvents, ThirdIdAutoEvents)
                OUTPUT INSERTED.IdWeightRecord, INSERTED.StartDateTime
            VALUES (?, ?, ?, GETDATE(), ?, ?, ?, ?, ?, ?, ?, GETDATE(), ?, ?, ?, ?) \
            """

    result = execute_query(query, (
        'cv', vehicle_identifier, None,
        None,  # EndDateTime
        weight, None, None,  # FirstWeight, SecondWeight, NetWeight
        None, None,  # TareVehicle, TareBucket
        'Pending',
        None,  # ModifiedDate
        event_id, None, None
    ))

    return result[0] if result else None


def update_cv_waiting_for_bucket(record_id, second_weight, event_id):
    """
    Update CV to WaitingForBucket status

    Args:
        record_id: Record ID to update
        second_weight: Second weight in kg
        event_id: Event ID

    Returns:
        int: Number of rows affected
    """
    query = """
            UPDATE dbo.tblWeightRecords
            SET SecondWeight       = ?,
                Status             = 'WaitingForBucket',
                ModifiedDate       = GETDATE(),
                SecondIdAutoEvents = ?
            WHERE IdWeightRecord = ? \
            """

    return execute_non_query(query, (second_weight, event_id, record_id))


def finish_cv_with_bucket(record_id, second_weight, net_weight, bucket_identifier,
                          tare_bucket, second_event_id, third_event_id):
    """
    Update CV record to finished with bucket attached

    Args:
        record_id: Record ID to update
        second_weight: Second weight in kg
        net_weight: Calculated net weight in kg
        bucket_identifier: Bucket identifier
        tare_bucket: Bucket tare weight in kg
        second_event_id: Second weighing event ID
        third_event_id: Bucket event ID

    Returns:
        tuple: (StartDateTime, EndDateTime) or None
    """
    query = """
            UPDATE dbo.tblWeightRecords
            SET SecondWeight       = ?,
                NetWeight          = ?,
                BucketIdentifier   = ?,
                TareBucket         = ?,
                EndDateTime        = GETDATE(),
                Status             = 'Finished',
                ModifiedDate       = GETDATE(),
                SecondIdAutoEvents = ?,
                ThirdIdAutoEvents  = ? OUTPUT INSERTED.StartDateTime, INSERTED.EndDateTime
            WHERE IdWeightRecord = ? \
            """

    result = execute_query(query, (
        second_weight, net_weight, bucket_identifier, tare_bucket,
        second_event_id, third_event_id, record_id
    ))

    return result[0] if result else None


def find_cv_waiting_for_bucket():
    """
    Find CV record waiting for bucket (within last 30 seconds)

    Returns:
        tuple: (IdWeightRecord, VehicleIdentifier, FirstWeight, SecondWeight,
                SecondIdAutoEvents, StartDateTime) or None
    """
    query = """
            SELECT TOP 1 
            IdWeightRecord, VehicleIdentifier,
                   FirstWeight, \
                   SecondWeight,
                   SecondIdAutoEvents, \
                   StartDateTime
            FROM dbo.tblWeightRecords
            WHERE VehicleType = 'cv'
              AND Status = 'WaitingForBucket'
              AND ModifiedDate >= DATEADD(SECOND, -30, GETDATE())
            ORDER BY ModifiedDate DESC \
            """

    result = execute_query(query)
    return result[0] if result else None


def attach_bucket_to_cv(record_id, bucket_identifier, tare_bucket, net_weight, event_id):
    """
    Attach bucket to CV and finish the record

    Args:
        record_id: CV record ID
        bucket_identifier: Bucket identifier
        tare_bucket: Bucket tare weight in kg
        net_weight: Calculated net weight in kg
        event_id: Bucket event ID

    Returns:
        tuple: (EndDateTime,) or None
    """
    query = """
            UPDATE dbo.tblWeightRecords
            SET BucketIdentifier  = ?,
                TareBucket        = ?,
                NetWeight         = ?,
                EndDateTime       = GETDATE(),
                Status            = 'Finished',
                ModifiedDate      = GETDATE(),
                ThirdIdAutoEvents = ? OUTPUT INSERTED.EndDateTime
            WHERE IdWeightRecord = ? \
            """

    result = execute_query(query, (
        bucket_identifier, tare_bucket, net_weight, event_id, record_id
    ))

    return result[0] if result else None

def create_manual_record(vehicle_identifier, bucket_identifier, start_datetime, end_datetime,
                         first_weight, second_weight, net_weight, tare_bucket):
    """
    Create manual weight record

    Args:
        vehicle_identifier: Vehicle identifier
        bucket_identifier: Bucket identifier (optional)
        start_datetime: Start datetime
        end_datetime: End datetime (optional)
        first_weight: First weight in kg
        second_weight: Second weight in kg (optional)
        net_weight: Calculated net weight in kg (optional)
        tare_bucket: Bucket tare weight in kg (optional)

    Returns:
        tuple: (IdWeightRecord, StartDateTime, EndDateTime) or None
    """
    query = """
        INSERT INTO dbo.tblWeightRecords (
            VehicleType, VehicleIdentifier, BucketIdentifier,
            StartDateTime, EndDateTime,
            FirstWeight, SecondWeight, NetWeight,
            TareVehicle, TareBucket,
            Status, CreatedDate, ModifiedDate,
            FirstIdAutoEvents, SecondIdAutoEvents, ThirdIdAutoEvents
        )
        OUTPUT INSERTED.IdWeightRecord, INSERTED.StartDateTime, INSERTED.EndDateTime
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, GETDATE(), ?, ?, ?, ?)
    """

    result = execute_query(query, (
        'Manual',  # VehicleType = NULL
        vehicle_identifier,
        bucket_identifier or None,
        start_datetime,
        end_datetime or None,
        first_weight,
        second_weight or None,
        net_weight or None,
        None,  # TareVehicle = NULL
        tare_bucket or None,
        'Manual',  # Status
        None,  # ModifiedDate
        None, None, None  # Event IDs = NULL
    ))

    return result[0] if result else None