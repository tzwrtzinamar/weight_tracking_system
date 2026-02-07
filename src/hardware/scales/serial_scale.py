"""
Serial scale driver - direct serial port communication
Continuously reads and caches latest value for instant access
"""
import serial
import logging
import threading
import time
from typing import Optional
from config import settings
from src.hardware.scales.base import BaseScale

logger = logging.getLogger(__name__)


class SerialScale(BaseScale):
    """
    Low-level scale driver for direct serial port communication
    Runs background thread to continuously read and cache latest value
    """

    # Parity mapping
    PARITY_MAP = {
        'N': serial.PARITY_NONE,
        'E': serial.PARITY_EVEN,
        'O': serial.PARITY_ODD
    }

    def __init__(self, port=None, baudrate=None, timeout=None):
        """
        Initialize scale connection parameters

        Args:
            port: Serial port (default from settings)
            baudrate: Baud rate (default from settings)
            timeout: Read timeout in seconds (default from settings)
        """
        self.port = port or settings.SERIAL_PORT
        self.baudrate = baudrate or settings.SERIAL_BAUDRATE
        self.bytesize = settings.SERIAL_BYTESIZE
        self.parity = settings.SERIAL_PARITY
        self.stopbits = settings.SERIAL_STOPBITS
        self.timeout = timeout or settings.SERIAL_TIMEOUT

        self._serial: Optional[serial.Serial] = None
        self._lock = threading.Lock()

        # Background reader thread
        self._reader_thread: Optional[threading.Thread] = None
        self._stop_flag = False

        # Cached latest reading
        self._latest_data: Optional[str] = None
        self._data_lock = threading.Lock()

    def connect(self) -> bool:
        """
        Establish connection to serial port and start reader thread

        Returns:
            bool: True if connected
        """
        with self._lock:
            if self._serial and self._serial.is_open:
                return True

            try:
                # Map parity string to pyserial constant
                parity = self.PARITY_MAP.get(self.parity, serial.PARITY_NONE)

                self._serial = serial.Serial(
                    port=self.port,
                    baudrate=self.baudrate,
                    bytesize=self.bytesize,
                    parity=parity,
                    stopbits=self.stopbits,
                    timeout=self.timeout
                )
                self._serial.reset_input_buffer()
                logger.info(f"Scale connected: {self.port} @ {self.baudrate}bps")

                # Start background reader thread
                self._stop_flag = False
                self._reader_thread = threading.Thread(target=self._reader_loop, daemon=True)
                self._reader_thread.start()

                return True

            except serial.SerialException as e:
                logger.error(f"Scale connection failed: {self.port}, Error={e}")
                self._serial = None
                return False

            except Exception as e:
                logger.error(f"Scale connection error: {e}")
                self._serial = None
                return False

    def disconnect(self):
        """Close serial connection and stop reader thread"""
        self._stop_flag = True

        if self._reader_thread:
            self._reader_thread.join(timeout=2)
            self._reader_thread = None

        with self._lock:
            if self._serial:
                try:
                    self._serial.close()
                    logger.info("Scale disconnected")
                except Exception as e:
                    logger.error(f"Scale disconnect error: {e}")
                finally:
                    self._serial = None

        with self._data_lock:
            self._latest_data = None

    def is_connected(self) -> bool:
        """Check if connected to scale"""
        with self._lock:
            return self._serial is not None and self._serial.is_open

    def read_raw(self) -> Optional[str]:
        """
        Get latest cached data from scale (instant, non-blocking)

        Returns:
            str: Raw data string or None if no data
        """
        with self._data_lock:
            data = self._latest_data
            return data

    def _reader_loop(self):
        """Background thread that continuously reads serial data"""
        logger.info("Scale reader thread started")

        consecutive_errors = 0
        max_errors = settings.ADAM_MAX_FAILURES  # Reuse this setting

        while not self._stop_flag:
            try:
                # Check if still connected
                with self._lock:
                    if not self._serial or not self._serial.is_open:
                        break
                    ser = self._serial

                # Read outside the lock
                try:
                    if ser.in_waiting > 0:
                        line = ser.readline().decode('utf-8', errors='ignore').strip()
                        if line:
                            with self._data_lock:
                                self._latest_data = line
                            consecutive_errors = 0

                except serial.SerialException as e:
                    consecutive_errors += 1
                    logger.error(f"Scale read error ({consecutive_errors}/{max_errors}): {e}")

                    if consecutive_errors >= max_errors:
                        logger.error("Too many serial errors, stopping reader")
                        with self._lock:
                            self._close_unsafe()
                        break

                time.sleep(0.01)  # 10ms like original server

            except Exception as e:
                logger.error(f"Scale reader error: {e}")
                time.sleep(0.1)

        logger.info("Scale reader thread stopped")

    def _close_unsafe(self):
        """Close serial without lock (internal use only)"""
        if self._serial:
            try:
                self._serial.close()
            except:
                pass
            self._serial = None


# Singleton instance for shared access
_serial_scale: Optional[SerialScale] = None
_serial_scale_lock = threading.Lock()


def get_serial_scale() -> SerialScale:
    """Get shared serial scale singleton"""
    global _serial_scale
    with _serial_scale_lock:
        if _serial_scale is None:
            _serial_scale = SerialScale()
        return _serial_scale