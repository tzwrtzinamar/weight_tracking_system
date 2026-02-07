"""
Receipt header management
Loads header text from configuration file
"""
import logging
from typing import List
from pathlib import Path
from config import settings

logger = logging.getLogger(__name__)

# Default header if file not found
DEFAULT_HEADER = ["ΖΥΓΟΛΟΓΙΟ"]

# Separator between header and body
SEPARATOR = "=" * 24


def get_header_file_path() -> Path:
    """
    Get path to header file

    Returns:
        Path: Header file path
    """
    return settings.CONFIG_DIR / 'printer_header.txt'


def load_header() -> List[str]:
    """
    Load header text from file

    Returns:
        List[str]: Header lines
    """
    header_file = get_header_file_path()

    try:
        with open(header_file, 'r', encoding='utf-8') as f:
            header_lines = [line.rstrip() for line in f.readlines()]

        if header_lines:
            return header_lines
        else:
            logger.warning(f"Header file empty: {header_file}")
            return DEFAULT_HEADER

    except FileNotFoundError:
        logger.warning(f"Header file not found: {header_file}, using default")
        return DEFAULT_HEADER
    except Exception as e:
        logger.error(f"Error loading header: {e}")
        return DEFAULT_HEADER


def build_full_receipt(body_lines: List[str]) -> List[str]:
    """
    Build complete receipt with header + separator + body

    Args:
        body_lines: Receipt body lines

    Returns:
        List[str]: Complete receipt lines
    """
    header = load_header()
    return header + [SEPARATOR] + body_lines