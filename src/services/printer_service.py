"""
Printer service - high-level printing API for handlers
Uses templates for formatting, hardware drivers for printing, cache for reprint

Supports two printers:
- ADAM Thermal: All receipts
- Epson LX-350: Only VKT and Second Weighing (Vehicle)
"""
import logging
from config import settings
from src.hardware.printers import AdamThermalPrinter, EpsonLX350
from src.printing.templates import (
    build_first_weighing,
    build_second_weighing,
    build_vkt,
    build_cv,
    build_ad_hoc_weight
)
from src.printing.header import build_full_receipt
from src.printing.cache import get_cache

logger = logging.getLogger(__name__)


def _print_to_thermal(body_lines: list, retries: int = 3) -> bool:
    """
    Print to ADAM thermal printer with retries

    Args:
        body_lines: Receipt body lines (without header)
        retries: Number of retry attempts

    Returns:
        bool: True if successful
    """
    full_lines = build_full_receipt(body_lines)

    for attempt in range(retries):
        printer = AdamThermalPrinter(
            ip=settings.PRINTER_IP,
            port=settings.PRINTER_PORT,
            timeout=settings.PRINTER_TIMEOUT
        )

        try:
            if not printer.connect():
                logger.warning(f"Thermal printer connection failed (attempt {attempt + 1}/{retries})")
                continue

            if not printer.initialize():
                logger.warning(f"Thermal printer init failed (attempt {attempt + 1}/{retries})")
                continue

            if not printer.print_lines(full_lines):
                logger.warning(f"Thermal printer send failed (attempt {attempt + 1}/{retries})")
                continue

            printer.finish_print()

            logger.info(f"Thermal print OK")
            return True

        except Exception as e:
            logger.error(f"Thermal printer error (attempt {attempt + 1}/{retries}): {e}")
        finally:
            printer.disconnect()

    logger.error(f"Thermal print FAILED after {retries} attempts")
    return False


def _print_to_epson(body_lines: list, retries: int = 3) -> bool:
    """
    Print to Epson LX-350 dot-matrix printer with retries

    Args:
        body_lines: Receipt body lines (without header)
        retries: Number of retry attempts

    Returns:
        bool: True if successful
    """
    full_lines = build_full_receipt(body_lines)

    for attempt in range(retries):
        printer = EpsonLX350()

        try:
            if not printer.connect():
                logger.warning(f"Epson connection failed (attempt {attempt + 1}/{retries})")
                continue

            if not printer.initialize():
                logger.warning(f"Epson init failed (attempt {attempt + 1}/{retries})")
                continue

            if not printer.print_lines(full_lines, greek=True):
                logger.warning(f"Epson send failed (attempt {attempt + 1}/{retries})")
                continue

            printer.finish_print()

            logger.info(f"Epson print OK")
            return True

        except Exception as e:
            logger.error(f"Epson printer error (attempt {attempt + 1}/{retries}): {e}")
        finally:
            printer.disconnect()

    logger.error(f"Epson print FAILED after {retries} attempts")
    return False


def _print_receipt(body_lines: list, receipt_type: str,
                   thermal: bool = True, epson: bool = False,
                   cache: bool = True) -> bool:
    """
    Internal: Print receipt to specified printers

    Args:
        body_lines: Receipt body lines (without header)
        receipt_type: Type for logging/caching
        thermal: Print to ADAM thermal (default: True)
        epson: Print to Epson LX-350 (default: False)
        cache: Cache for reprint (default: True)

    Returns:
        bool: True if at least one printer succeeded
    """
    thermal_success = False
    epson_success = False

    # Print to thermal
    if thermal:
        thermal_success = _print_to_thermal(body_lines)

    # Print to Epson
    if epson:
        epson_success = _print_to_epson(body_lines)

    # Cache if thermal succeeded (primary printer)
    if thermal_success and cache:
        get_cache().cache(body_lines, receipt_type)

    # Log result
    if thermal and epson:
        logger.info(f"Print {receipt_type}: Thermal={thermal_success}, Epson={epson_success}")
    elif thermal:
        logger.info(f"Print {receipt_type}: Thermal={thermal_success}")
    elif epson:
        logger.info(f"Print {receipt_type}: Epson={epson_success}")

    # Success if primary (thermal) succeeded, or if only epson was requested
    if thermal:
        return thermal_success
    return epson_success


def print_first_weighing(vehicle_id: str, weight: float, start_datetime) -> bool:
    """
    Print first weighing receipt
    Only to ADAM thermal (not to Epson)

    Args:
        vehicle_id: Vehicle identifier
        weight: Weight in kg
        start_datetime: Start datetime

    Returns:
        bool: True if successful
    """
    body_lines = build_first_weighing(vehicle_id, weight, start_datetime)
    return _print_receipt(body_lines, receipt_type='first_weighing', thermal=True, epson=False)


def print_second_weighing(record_id: int, vehicle_id: str, first_weight: float,
                          second_weight: float, net_weight: float,
                          start_datetime, end_datetime) -> bool:
    """
    Print second weighing receipt (Vehicle)
    To BOTH ADAM thermal AND Epson

    Args:
        record_id: Record ID
        vehicle_id: Vehicle identifier
        first_weight: First weight in kg
        second_weight: Second weight in kg
        net_weight: Net weight in kg
        start_datetime: Start datetime
        end_datetime: End datetime

    Returns:
        bool: True if successful
    """
    body_lines = build_second_weighing(
        record_id, vehicle_id,
        first_weight, second_weight, net_weight,
        start_datetime, end_datetime
    )
    return _print_receipt(body_lines, receipt_type='second_weighing', thermal=True, epson=True)


def print_vkt(record_id: int, vehicle_id: str, tare_vehicle: float,
              second_weight: float, net_weight: float,
              start_datetime, end_datetime) -> bool:
    """
    Print VKT receipt (Vehicle Known Tare)
    To BOTH ADAM thermal AND Epson

    Args:
        record_id: Record ID
        vehicle_id: Vehicle identifier
        tare_vehicle: Tare weight in kg
        second_weight: Second weight in kg
        net_weight: Net weight in kg
        start_datetime: Start datetime
        end_datetime: End datetime

    Returns:
        bool: True if successful
    """
    body_lines = build_vkt(
        record_id, vehicle_id,
        tare_vehicle, second_weight, net_weight,
        start_datetime, end_datetime
    )
    return _print_receipt(body_lines, receipt_type='vkt', thermal=True, epson=True)


def print_cv(record_id: int, vehicle_id: str, bucket_id: str,
             first_weight: float, second_weight: float,
             tare_bucket: float, net_weight: float,
             start_datetime, end_datetime) -> bool:
    """
    Print CV receipt (Vehicle with Bucket)
    Only to ADAM thermal (not to Epson)

    Args:
        record_id: Record ID
        vehicle_id: Vehicle identifier
        bucket_id: Bucket identifier
        first_weight: First weight in kg
        second_weight: Second weight in kg
        tare_bucket: Bucket tare weight in kg
        net_weight: Net weight in kg
        start_datetime: Start datetime
        end_datetime: End datetime

    Returns:
        bool: True if successful
    """
    body_lines = build_cv(
        record_id, vehicle_id, bucket_id,
        first_weight, second_weight, tare_bucket, net_weight,
        start_datetime, end_datetime
    )
    return _print_receipt(body_lines, receipt_type='cv', thermal=True, epson=True)


def print_ad_hoc_weight(weight: float) -> bool:
    """
    Print ad-hoc weight (button press)
    Both to ADAM thermal and to Epson

    Args:
        weight: Current weight in kg

    Returns:
        bool: True if successful
    """
    body_lines = build_ad_hoc_weight(weight)
    return _print_receipt(body_lines, receipt_type='ad_hoc', thermal=True, epson=True, cache = False)


def reprint_last() -> bool:
    """
    Reprint the last cached receipt
    Both to ADAM thermal and to Epson

    Returns:
        bool: True if successful, False if nothing cached or print failed
    """
    cache = get_cache()
    cached = cache.get_cached()

    if cached is None:
        logger.warning("Reprint failed: No cached receipt")
        return False

    logger.info(f"Reprinting: Type={cached.receipt_type}")

    return _print_receipt(cached.body_lines, receipt_type='reprint', thermal=True, epson=True, cache=False)


def test_thermal_printer() -> bool:
    """
    Test ADAM thermal printer connection

    Returns:
        bool: True if printer is reachable
    """
    printer = AdamThermalPrinter(
        ip=settings.PRINTER_IP,
        port=settings.PRINTER_PORT,
        timeout=settings.PRINTER_TIMEOUT
    )
    return printer.test_connection()


def test_epson_printer() -> bool:
    """
    Test Epson LX-350 printer connection

    Returns:
        bool: True if printer is found on USB
    """
    printer = EpsonLX350()
    return printer.test_connection()


def test_all_printers() -> dict:
    """
    Test all printer connections

    Returns:
        dict: {'thermal': bool, 'epson': bool}
    """
    return {
        'thermal': test_thermal_printer(),
        'epson': test_epson_printer()
    }