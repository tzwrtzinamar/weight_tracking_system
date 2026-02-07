"""
Printer encoding utilities
Handles text encoding for different character sets (Greek, etc.)
"""
import logging

logger = logging.getLogger(__name__)

# Default encoding for Greek thermal printers
DEFAULT_ENCODING = 'iso-8859-7'


def encode_text(text: str, encoding: str = DEFAULT_ENCODING) -> bytes:
    """
    Encode text for printer

    Args:
        text: Text to encode
        encoding: Character encoding (default: iso-8859-7 for Greek)

    Returns:
        bytes: Encoded text
    """
    try:
        return text.encode(encoding)
    except UnicodeEncodeError as e:
        logger.warning(f"Encoding error for '{text}': {e}, using replacement")
        return text.encode(encoding, errors='replace')


def encode_line(line: str, encoding: str = DEFAULT_ENCODING) -> bytes:
    """
    Encode a single line with newline

    Args:
        line: Text line to encode
        encoding: Character encoding

    Returns:
        bytes: Encoded line with newline
    """
    return encode_text(line, encoding) + b"\n"


def encode_lines(lines: list, encoding: str = DEFAULT_ENCODING) -> bytes:
    """
    Encode multiple lines

    Args:
        lines: List of text lines
        encoding: Character encoding

    Returns:
        bytes: All lines encoded with newlines
    """
    result = b""
    for line in lines:
        result += encode_line(line, encoding)
    return result