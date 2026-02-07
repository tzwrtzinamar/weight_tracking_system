"""
ADAM thermal printer driver - low-level socket communication ONLY
"""
import socket
import time
import logging
from typing import List, Optional
from config import settings
from src.hardware.printers.base import BasePrinter
from src.hardware.printers.encoding import encode_line

logger = logging.getLogger(__name__)

# Printer commands
CMD_INITIALIZE = b"\x1B\x40"  # ESC @ - Initialize printer


class AdamThermalPrinter(BasePrinter):
    """
    Low-level driver for ADAM thermal printer
    ONLY handles socket connection and raw data transfer
    """

    def __init__(self, ip: str = None, port: int = None, timeout: int = None):
        """
        Initialize printer connection parameters

        Args:
            ip: Printer IP address (default from settings)
            port: Printer port (default from settings)
            timeout: Socket timeout in seconds (default from settings)
        """
        self.ip = ip or settings.PRINTER_IP
        self.port = port or settings.PRINTER_PORT
        self.timeout = timeout or settings.PRINTER_TIMEOUT
        self._socket: Optional[socket.socket] = None

    def connect(self) -> bool:
        """
        Establish connection to printer

        Returns:
            bool: True if connected
        """
        try:
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._socket.settimeout(self.timeout)
            self._socket.connect((self.ip, self.port))

            # Small delay after connection
            time.sleep(0.1)

            logger.info(f"Printer connected: {self.ip}:{self.port}")
            return True

        except Exception as e:
            logger.error(f"Printer connection failed: {self.ip}:{self.port}, Error={e}")
            self._socket = None
            return False

    def disconnect(self):
        """Close printer connection"""
        if self._socket:
            try:
                self._socket.close()
            except Exception as e:
                logger.error(f"Printer disconnect error: {e}")
            finally:
                self._socket = None

    def is_connected(self) -> bool:
        """Check if connected to printer"""
        return self._socket is not None

    def test_connection(self) -> bool:
        """
        Test if printer is reachable

        Returns:
            bool: True if printer responds
        """
        try:
            test_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            test_socket.settimeout(2)
            test_socket.connect((self.ip, self.port))
            test_socket.close()
            return True
        except Exception as e:
            logger.error(f"Printer not reachable: {self.ip}:{self.port}, Error={e}")
            return False

    def print_raw(self, data: bytes) -> bool:
        """
        Send raw bytes to printer

        Args:
            data: Raw bytes to send

        Returns:
            bool: True if sent successfully
        """
        if not self._socket:
            logger.error("Printer not connected")
            return False

        try:
            self._socket.send(data)
            return True
        except Exception as e:
            logger.error(f"Printer send error: {e}")
            return False

    def initialize(self) -> bool:
        """
        Send initialization command to printer

        Returns:
            bool: True if successful
        """
        success = self.print_raw(CMD_INITIALIZE)
        if success:
            time.sleep(0.1)  # Wait for printer to initialize
        return success

    def print_line(self, line: str) -> bool:
        """
        Print a single text line

        Args:
            line: Text to print

        Returns:
            bool: True if successful
        """
        encoded = encode_line(line)
        success = self.print_raw(encoded)
        if success:
            time.sleep(0.05)  # Small delay between lines
        return success

    def print_lines(self, lines: List[str]) -> bool:
        """
        Print multiple text lines

        Args:
            lines: List of text lines

        Returns:
            bool: True if all lines sent successfully
        """
        for line in lines:
            if not self.print_line(line):
                return False
        return True

    def feed(self, lines: int = 2) -> bool:
        """
        Feed paper (add blank lines)

        Args:
            lines: Number of blank lines

        Returns:
            bool: True if successful
        """
        return self.print_raw(b"\n" * lines)

    def finish_print(self) -> bool:
        """
        Finish printing - feed paper and wait

        Returns:
            bool: True if successful
        """
        success = self.feed(2)
        if success:
            time.sleep(0.5)  # Wait for printer to finish
        return success