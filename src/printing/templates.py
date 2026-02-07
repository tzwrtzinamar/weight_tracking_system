"""
Receipt templates - formats body text for different weighing types
Centralized formatting to eliminate duplication
"""
from datetime import datetime
from typing import List


def format_datetime(dt) -> str:
    """
    Format datetime consistently across all receipts

    Args:
        dt: datetime object or string

    Returns:
        str: Formatted date string "DD/MM/YYYY - HH:MM:SS"
    """
    if isinstance(dt, datetime):
        return dt.strftime("%d/%m/%Y - %H:%M:%S")
    return str(dt)


def format_weight(weight: float) -> str:
    """
    Format weight consistently across all receipts

    Args:
        weight: Weight in kg

    Returns:
        str: Formatted weight "1,234 kg"
    """
    return f"{int(weight):,} kg"


def build_first_weighing(vehicle_id: str, weight: float, start_datetime) -> List[str]:
    """
    Build body lines for first weighing receipt

    Args:
        vehicle_id: Vehicle identifier
        weight: First weight in kg
        start_datetime: Start datetime

    Returns:
        List[str]: Receipt body lines
    """
    return [
        f"ΗΜ/ΝΙΑ - ΩΡΑ :",
        f"{format_datetime(start_datetime)}",
        f"1η ΖΥΓΙΣΗ: {format_weight(weight)}",
        "=" * 24,
        f"ΦΟΡΤΗΓΟ: {vehicle_id}",
        "",
        "",
        ""
    ]


def build_second_weighing(record_id: int, vehicle_id: str, first_weight: float,
                          second_weight: float, net_weight: float,
                          start_datetime, end_datetime) -> List[str]:
    """
    Build body lines for second weighing receipt (Vehicle)

    Args:
        record_id: Database record ID
        vehicle_id: Vehicle identifier
        first_weight: First weight in kg
        second_weight: Second weight in kg
        net_weight: Net weight in kg
        start_datetime: Start datetime
        end_datetime: End datetime

    Returns:
        List[str]: Receipt body lines
    """
    return [
        f"ΗΜ/ΝΙΑ - ΩΡΑ :",
        f"{format_datetime(start_datetime)}",
        f"1η ΖΥΓΙΣΗ: {format_weight(first_weight)}",
        "",
        f"ΗΜ/ΝΙΑ - ΩΡΑ :",
        f"{format_datetime(end_datetime)}",
        "",
        f"Α / Α: {record_id}",
        f"2η ΖΥΓΙΣΗ: {format_weight(second_weight)}",
        "=" * 24,
        f"ΚΑΘΑΡΟ: {format_weight(net_weight)}",
        "",
        f"ΦΟΡΤΗΓΟ: {vehicle_id}",
        "",
        "",
        ""
    ]


def build_vkt(record_id: int, vehicle_id: str, tare_vehicle: float,
              second_weight: float, net_weight: float,
              start_datetime, end_datetime) -> List[str]:
    """
    Build body lines for VKT receipt (Vehicle Known Tare)

    Args:
        record_id: Database record ID
        vehicle_id: Vehicle identifier
        tare_vehicle: Vehicle tare weight in kg
        second_weight: Second weight in kg
        net_weight: Net weight in kg
        start_datetime: Start datetime
        end_datetime: End datetime

    Returns:
        List[str]: Receipt body lines
    """
    return [
        f"ΗΜ/ΝΙΑ - ΩΡΑ :",
        f"{format_datetime(start_datetime)}",
        f"ΑΠΟΒΑΡΟ: {format_weight(tare_vehicle)}",
        "",
        f"ΗΜ/ΝΙΑ - ΩΡΑ :",
        f"{format_datetime(end_datetime)}",
        "",
        f"Α/Α: {record_id}",
        f"2η ΖΥΓΙΣΗ: {format_weight(second_weight)}",
        "=" * 24,
        f"ΚΑΘΑΡΟ: {format_weight(net_weight)}",
        "",
        f"ΦΟΡΤΗΓΟ: {vehicle_id}",
        "",
        "",
        ""
    ]


def build_cv(record_id: int, vehicle_id: str, bucket_id: str,
             first_weight: float, second_weight: float,
             tare_bucket: float, net_weight: float,
             start_datetime, end_datetime) -> List[str]:
    """
    Build body lines for CV receipt (Vehicle with Bucket)

    Args:
        record_id: Database record ID
        vehicle_id: Vehicle identifier
        bucket_id: Bucket identifier
        first_weight: First weight in kg
        second_weight: Second weight in kg
        tare_bucket: Bucket tare weight in kg
        net_weight: Net weight in kg
        start_datetime: Start datetime
        end_datetime: End datetime

    Returns:
        List[str]: Receipt body lines
    """
    return [
        f"ΗΜ/ΝΙΑ - ΩΡΑ :",
        f"{format_datetime(start_datetime)}",
        f"1η ΖΥΓΙΣΗ: {format_weight(first_weight)}",
        "",
        f"ΗΜ/ΝΙΑ - ΩΡΑ :",
        f"{format_datetime(end_datetime)}",
        "",
        f"Α/Α: {record_id}",
        f"2η ΖΥΓΙΣΗ: {format_weight(second_weight)}",
        f"ΒΑΡΟΣ ΚΑΔΟΥ: {format_weight(tare_bucket)}",
        "=" * 24,
        f"ΚΑΘΑΡΟ: {format_weight(net_weight)}",
        "",
        f"ΦΟΡΤΗΓΟ: {vehicle_id}",
        f"ΚΑΔΟΣ: {bucket_id}",
        "",
        "",
        ""
    ]


def build_ad_hoc_weight(weight: float, timestamp=None) -> List[str]:
    """
    Build body lines for ad-hoc weight print (button press)

    Args:
        weight: Current weight in kg
        timestamp: Optional timestamp (default: now)

    Returns:
        List[str]: Receipt body lines
    """
    if timestamp is None:
        timestamp = datetime.now()

    return [
        f"ΗΜ/ΝΙΑ - ΩΡΑ:",
        f"{format_datetime(timestamp)}",
        f"ΖΥΓΙΣΗ: {format_weight(weight)}",
        "",
        "",
        ""
    ]