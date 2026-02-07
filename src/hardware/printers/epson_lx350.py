"""
Epson LX-350 dot-matrix printer driver - USB communication
Supports Greek characters using ISO 8859-7 encoding

Supports two backends:
  - win32print: Works when the Windows printer driver is installed (recommended)
  - pyusb: Works with direct USB access via libusb/WinUSB (legacy)

The backend is auto-detected based on available libraries and OS.
"""
import logging
import platform
from typing import List, Optional

from config import settings

# Try importing win32print (preferred on Windows with printer driver installed)
try:
    import win32print

    WIN32PRINT_AVAILABLE = True
except ImportError:
    WIN32PRINT_AVAILABLE = False

# Try importing pyusb (fallback for direct USB access)
try:
    import usb.core
    import usb.util

    USB_AVAILABLE = True
except ImportError:
    USB_AVAILABLE = False

from src.hardware.printers.base import BasePrinter

logger = logging.getLogger(__name__)

# ESC/P Commands
CMD_INITIALIZE = b'\x1B\x40'  # ESC @ - Initialize printer
CMD_GREEK_CHARSET = b'\x1B\x74\x10'  # ESC t 16 - Select ISO 8859-7 (Greek)
CMD_BOLD_ON = b'\x1B\x45\x01'  # ESC E 1 - Bold on
CMD_BOLD_OFF = b'\x1B\x45\x00'  # ESC E 0 - Bold off
CMD_UNDERLINE_ON = b'\x1B\x2D\x01'  # ESC - 1 - Underline on
CMD_UNDERLINE_OFF = b'\x1B\x2D\x00'  # ESC - 0 - Underline off
CMD_NEWLINE = b'\x0A'  # Line feed
CMD_FORM_FEED = b'\x0C'  # Form feed (advance paper)


def _parse_hex(value: str, default: int) -> int:
    """Parse hex string like '0x04b8' to int"""
    try:
        if isinstance(value, int):
            return value
        return int(value, 16)
    except (ValueError, TypeError):
        return default


# Epson USB IDs (from settings)
VENDOR_ID = _parse_hex(settings.EPSON_VENDOR_ID, 0x04b8)
PRODUCT_ID = _parse_hex(settings.EPSON_PRODUCT_ID, 0x0046)


class EpsonLX350(BasePrinter):
    """
    USB driver for Epson LX-350 dot-matrix printer
    ONLY handles USB communication

    Supports two backends:
      - 'win32print': Uses Windows print spooler with RAW mode (recommended)
      - 'usb': Uses pyusb for direct USB access (legacy/fallback)
      - None: Auto-detect best available backend
    """

    def __init__(self, vendor_id: int = None, product_id: int = None,
                 backend: Optional[str] = None, printer_name: Optional[str] = None):
        """
        Initialize Epson LX-350 connection parameters

        Args:
            vendor_id: USB Vendor ID (default from settings)
            product_id: USB Product ID (default from settings)
            backend: 'win32print', 'usb', or None for auto-detect
            printer_name: Windows printer name (only used with win32print backend).
                          If None, uses settings or auto-detects.
        """
        self.vendor_id = vendor_id or VENDOR_ID
        self.product_id = product_id or PRODUCT_ID
        self._printer_name = printer_name or settings.EPSON_PRINTER_NAME or None

        # Auto-detect backend
        if backend is None:
            self._backend = self._detect_backend()
        elif backend == 'win32print':
            if not WIN32PRINT_AVAILABLE:
                raise ImportError("pywin32 library not installed. Run: pip install pywin32")
            self._backend = 'win32print'
        elif backend == 'usb':
            if not USB_AVAILABLE:
                raise ImportError("pyusb library not installed. Run: pip install pyusb")
            self._backend = 'usb'
        else:
            raise ValueError(f"Unknown backend: {backend}. Use 'win32print', 'usb', or None.")

        logger.info(f"EpsonLX350 using backend: {self._backend}")

        # USB backend state
        self._device = None
        self._endpoint = None

        # win32print backend state
        self._win32_handle = None
        self._win32_connected = False

    @staticmethod
    def _detect_backend() -> str:
        """
        Auto-detect the best available backend

        Returns:
            str: 'win32print' or 'usb'
        """
        if platform.system() == 'Windows' and WIN32PRINT_AVAILABLE:
            # Check if an Epson printer is available in Windows
            try:
                printers = [p[2] for p in win32print.EnumPrinters(
                    win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
                )]
                epson_printers = [p for p in printers if 'epson' in p.lower()]
                if epson_printers:
                    logger.info(f"Auto-detected win32print backend (found: {epson_printers[0]})")
                    return 'win32print'
            except Exception as e:
                logger.debug(f"win32print enumeration failed: {e}")

        if USB_AVAILABLE:
            logger.info("Auto-detected usb backend")
            return 'usb'

        if WIN32PRINT_AVAILABLE:
            logger.info("Falling back to win32print backend")
            return 'win32print'

        raise ImportError(
            "No printing backend available. Install pywin32 (pip install pywin32) "
            "or pyusb (pip install pyusb)"
        )

    def _find_printer_name(self) -> str:
        """
        Find the Epson printer name in Windows

        Returns:
            str: Printer name

        Raises:
            ValueError: If no Epson printer found
        """
        if self._printer_name:
            return self._printer_name

        printers = [p[2] for p in win32print.EnumPrinters(
            win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
        )]

        # Try exact match first
        for name in printers:
            if 'lx-350' in name.lower() or 'lx350' in name.lower():
                self._printer_name = name
                return name

        # Try any Epson printer
        for name in printers:
            if 'epson' in name.lower():
                self._printer_name = name
                return name

        raise ValueError(
            f"No Epson printer found in Windows. Available printers: {printers}"
        )

    # -------------------------------------------------------------------------
    # Connection management
    # -------------------------------------------------------------------------

    def connect(self) -> bool:
        """
        Find and connect to the Epson LX-350 printer

        Returns:
            bool: True if connected
        """
        if self._backend == 'win32print':
            return self._connect_win32()
        else:
            return self._connect_usb()

    def _connect_win32(self) -> bool:
        """Connect using win32print backend"""
        try:
            printer_name = self._find_printer_name()

            # Test that we can open the printer
            handle = win32print.OpenPrinter(printer_name)
            win32print.ClosePrinter(handle)

            self._win32_connected = True
            logger.info(f"Epson LX-350 connected via win32print: {printer_name}")
            return True

        except Exception as e:
            logger.error(f"win32print connection error: {e}")
            self._win32_connected = False
            return False

    def _connect_usb(self) -> bool:
        """Connect using pyusb backend (original implementation)"""
        try:
            # Find the printer device
            self._device = usb.core.find(
                idVendor=self.vendor_id,
                idProduct=self.product_id
            )

            if self._device is None:
                # Try finding any Epson printer
                logger.warning(f"LX-350 not found (Product ID {hex(self.product_id)}), searching for any Epson...")
                self._device = usb.core.find(idVendor=self.vendor_id)

                if self._device is None:
                    logger.error("Epson printer not found on USB")
                    return False

            logger.info(
                f"Found Epson printer: Vendor={hex(self._device.idVendor)}, Product={hex(self._device.idProduct)}")

            # Handle kernel driver (Linux only)
            if platform.system() != 'Windows':
                if self._device.is_kernel_driver_active(0):
                    try:
                        self._device.detach_kernel_driver(0)
                        logger.debug("Kernel driver detached")
                    except usb.core.USBError as e:
                        logger.warning(f"Could not detach kernel driver: {e}")

            # Set configuration
            try:
                self._device.set_configuration()
            except usb.core.USBError as e:
                logger.warning(f"Could not set configuration: {e}")

            # Get the OUT endpoint
            cfg = self._device.get_active_configuration()
            intf = cfg[(0, 0)]

            self._endpoint = usb.util.find_descriptor(
                intf,
                custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_OUT
            )

            if self._endpoint is None:
                logger.error("Could not find OUT endpoint")
                self._device = None
                return False

            logger.info(f"Epson LX-350 connected: Endpoint={hex(self._endpoint.bEndpointAddress)}")
            return True

        except Exception as e:
            logger.error(f"Epson connection error: {e}")
            self._device = None
            self._endpoint = None
            return False

    def disconnect(self):
        """Release the printer"""
        if self._backend == 'win32print':
            self._win32_connected = False
            self._printer_name = None
            logger.info("win32print disconnected")
        else:
            if self._device:
                try:
                    usb.util.dispose_resources(self._device)
                except Exception as e:
                    logger.error(f"Epson disconnect error: {e}")
                finally:
                    self._device = None
                    self._endpoint = None

    def is_connected(self) -> bool:
        """Check if connected to printer"""
        if self._backend == 'win32print':
            return self._win32_connected and self._printer_name is not None
        else:
            return self._device is not None and self._endpoint is not None

    def test_connection(self) -> bool:
        """
        Test if printer is reachable

        Returns:
            bool: True if printer found
        """
        if self._backend == 'win32print':
            try:
                printer_name = self._find_printer_name()
                handle = win32print.OpenPrinter(printer_name)
                win32print.ClosePrinter(handle)
                return True
            except Exception as e:
                logger.error(f"win32print test connection error: {e}")
                return False
        else:
            try:
                device = usb.core.find(
                    idVendor=self.vendor_id,
                    idProduct=self.product_id
                )
                return device is not None
            except Exception as e:
                logger.error(f"Epson test connection error: {e}")
                return False

    # -------------------------------------------------------------------------
    # Raw printing
    # -------------------------------------------------------------------------

    def print_raw(self, data: bytes) -> bool:
        """
        Send raw bytes to printer

        Args:
            data: Raw bytes to send

        Returns:
            bool: True if sent successfully
        """
        if not self.is_connected():
            logger.error("Epson not connected")
            return False

        if self._backend == 'win32print':
            return self._print_raw_win32(data)
        else:
            return self._print_raw_usb(data)

    def _print_raw_win32(self, data: bytes) -> bool:
        """Send raw bytes via win32print"""
        handle = None
        try:
            handle = win32print.OpenPrinter(self._printer_name)
            job_id = win32print.StartDocPrinter(handle, 1, ("ESC/P Raw Print", None, "RAW"))
            win32print.StartPagePrinter(handle)
            win32print.WritePrinter(handle, data)
            win32print.EndPagePrinter(handle)
            win32print.EndDocPrinter(handle)
            return True
        except Exception as e:
            logger.error(f"win32print write error: {e}")
            return False
        finally:
            if handle:
                try:
                    win32print.ClosePrinter(handle)
                except Exception:
                    pass

    def _print_raw_usb(self, data: bytes) -> bool:
        """Send raw bytes via pyusb (original implementation)"""
        try:
            self._device.write(self._endpoint.bEndpointAddress, data)
            return True
        except usb.core.USBError as e:
            logger.error(f"Epson USB write error: {e}")
            return False

    # -------------------------------------------------------------------------
    # Printing commands (unchanged interface)
    # -------------------------------------------------------------------------

    def initialize(self) -> bool:
        """
        Send initialization command to printer

        Returns:
            bool: True if successful
        """
        return self.print_raw(CMD_INITIALIZE)

    def set_greek_charset(self) -> bool:
        """
        Enable Greek character set (ISO 8859-7)

        Returns:
            bool: True if successful
        """
        return self.print_raw(CMD_GREEK_CHARSET)

    def print_line(self, line: str, greek: bool = True) -> bool:
        """
        Print a single text line

        Args:
            line: Text to print
            greek: Use Greek encoding (default: True)

        Returns:
            bool: True if successful
        """
        try:
            if greek:
                text_bytes = line.encode('iso-8859-7', errors='replace')
            else:
                text_bytes = line.encode('cp437', errors='replace')

            return self.print_raw(text_bytes + CMD_NEWLINE)

        except Exception as e:
            logger.error(f"Epson print line error: {e}")
            return False

    def print_lines(self, lines: List[str], greek: bool = True) -> bool:
        """
        Print multiple text lines

        Args:
            lines: List of text lines
            greek: Use Greek encoding (default: True)

        Returns:
            bool: True if all lines sent successfully
        """
        # Enable Greek charset if needed
        if greek:
            if not self.set_greek_charset():
                return False

        for line in lines:
            if not self.print_line(line, greek=greek):
                return False

        return True

    def form_feed(self) -> bool:
        """
        Advance paper (form feed)

        Returns:
            bool: True if successful
        """
        return self.print_raw(CMD_FORM_FEED)

    def finish_print(self) -> bool:
        """
        Finish printing - add newline and form feed

        Returns:
            bool: True if successful
        """
        return self.print_raw(CMD_NEWLINE + CMD_FORM_FEED)

    def print_bold(self, text: str, greek: bool = True) -> bool:
        """
        Print text in bold

        Args:
            text: Text to print
            greek: Use Greek encoding

        Returns:
            bool: True if successful
        """
        if not self.print_raw(CMD_BOLD_ON):
            return False

        if not self.print_line(text, greek=greek):
            return False

        return self.print_raw(CMD_BOLD_OFF)

    def print_underline(self, text: str, greek: bool = True) -> bool:
        """
        Print text with underline

        Args:
            text: Text to print
            greek: Use Greek encoding

        Returns:
            bool: True if successful
        """
        if not self.print_raw(CMD_UNDERLINE_ON):
            return False

        if not self.print_line(text, greek=greek):
            return False

        return self.print_raw(CMD_UNDERLINE_OFF)

    @staticmethod
    def list_printers() -> List[dict]:
        """
        List all available Epson printers (both Windows and USB)

        Returns:
            List[dict]: Found printers with vendor_id, product_id, etc.
        """
        printers = []

        # List Windows printers if available
        if WIN32PRINT_AVAILABLE:
            try:
                win_printers = win32print.EnumPrinters(
                    win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
                )
                for flags, description, name, comment in win_printers:
                    if 'epson' in name.lower():
                        printer_info = {
                            'vendor_id': None,
                            'product_id': None,
                            'manufacturer': 'Epson',
                            'product': name,
                            'backend': 'win32print'
                        }
                        printers.append(printer_info)
                        logger.info(f"Found Epson (win32print): {name}")
            except Exception as e:
                logger.error(f"Error listing win32print printers: {e}")

        # List USB printers if available
        if USB_AVAILABLE:
            try:
                devices = usb.core.find(find_all=True, idVendor=VENDOR_ID)

                for device in devices:
                    printer_info = {
                        'vendor_id': hex(device.idVendor),
                        'product_id': hex(device.idProduct),
                        'manufacturer': None,
                        'product': None,
                        'backend': 'usb'
                    }

                    try:
                        printer_info['manufacturer'] = usb.util.get_string(device, device.iManufacturer)
                        printer_info['product'] = usb.util.get_string(device, device.iProduct)
                    except:
                        pass

                    printers.append(printer_info)
                    logger.info(f"Found Epson (usb): {printer_info}")

            except Exception as e:
                logger.error(f"Error listing USB printers: {e}")

        return printers