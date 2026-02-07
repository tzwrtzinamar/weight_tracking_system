"""
Database queries for tblOrphanBuckets
All SQL operations for orphan buckets centralized here
"""
import logging
from src.database import execute_query, execute_non_query

logger = logging.getLogger(__name__)


def find_recent_orphan_bucket():
    """
    Find orphan bucket created in last 30 seconds

    Returns:
        tuple: (IdOrphanBucket, BucketIdentifier, TareBucket, IdAutoEvents) or None
    """
    query = """
            SELECT TOP 1 
            IdOrphanBucket, BucketIdentifier,
                   TareBucket, \
                   IdAutoEvents
            FROM dbo.tblOrphanBuckets
            WHERE Status = 'Pending'
              AND CreatedDate >= DATEADD(SECOND, -30, GETDATE())
            ORDER BY CreatedDate DESC \
            """

    result = execute_query(query)
    return result[0] if result else None


def create_orphan_bucket(bucket_identifier, tare_bucket, event_id):
    """
    Create new orphan bucket record

    Args:
        bucket_identifier: Bucket identifier
        tare_bucket: Bucket tare weight in kg
        event_id: Event ID

    Returns:
        int: Number of rows inserted
    """
    query = """
            INSERT INTO dbo.tblOrphanBuckets (BucketIdentifier, TareBucket, IdAutoEvents, \
                                              Status, CreatedDate)
            VALUES (?, ?, ?, 'Pending', GETDATE()) \
            """

    return execute_non_query(query, (bucket_identifier, tare_bucket, event_id))


def mark_orphan_bucket_used(orphan_bucket_id, weight_record_id):
    """
    Mark orphan bucket as used (matched with CV)

    Args:
        orphan_bucket_id: Orphan bucket ID
        weight_record_id: Weight record ID it was matched to

    Returns:
        int: Number of rows updated
    """
    query = """
            UPDATE dbo.tblOrphanBuckets
            SET Status         = 'Used',
                IdWeightRecord = ?,
                MatchedDate    = GETDATE()
            WHERE IdOrphanBucket = ? \
            """

    return execute_non_query(query, (weight_record_id, orphan_bucket_id))