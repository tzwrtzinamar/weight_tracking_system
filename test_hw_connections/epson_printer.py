#!/usr/bin/env python3
"""
Script to send text to EPSON LX-350 printer via USB
Supports Greek characters using ISO 8859-7 encoding
"""

import usb.core
import usb.util
import sys
import argparse
import platform


class EpsonLX350Printer:
    """Class to handle printing to EPSON LX-350 via USB"""

    # EPSON USB Vendor and Product IDs
    VENDOR_ID = 0x04b8  # Epson
    PRODUCT_ID = 0x0046  # LX-350

    def __init__(self):
        self.device = None
        self.endpoint = None

    def find_printer(self):
        """Find the EPSON LX-350 printer on USB"""
        # Find the printer device
        self.device = usb.core.find(idVendor=self.VENDOR_ID, idProduct=self.PRODUCT_ID)

        if self.device is None:
            print(f"Printer not found with Product ID {hex(self.PRODUCT_ID)}")
            print("Searching for any Epson printer...")
            self.device = usb.core.find(idVendor=self.VENDOR_ID)

            if self.device is None:
                raise ValueError("EPSON printer not found. Please check USB connection.")

        print(f"Found printer: Vendor ID: {hex(self.device.idVendor)}, Product ID: {hex(self.device.idProduct)}")

        # Skip kernel driver operations on Windows
        if platform.system() != 'Windows':
            if self.device.is_kernel_driver_active(0):
                try:
                    self.device.detach_kernel_driver(0)
                    print("Kernel driver detached")
                except usb.core.USBError as e:
                    print(f"Could not detach kernel driver: {e}")

        # Set configuration
        try:
            self.device.set_configuration()
            print("Configuration set")
        except usb.core.USBError as e:
            print(f"Warning: Could not set configuration: {e}")

        # Get the endpoint
        cfg = self.device.get_active_configuration()
        intf = cfg[(0, 0)]

        # Find the OUT endpoint
        self.endpoint = usb.util.find_descriptor(
            intf,
            custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_OUT
        )

        if self.endpoint is None:
            raise ValueError("Could not find OUT endpoint")

        print(f"Using endpoint: {hex(self.endpoint.bEndpointAddress)}")

    def print_text(self, text, use_greek=False):
        """Send text to the printer

        Args:
            text: Text to print
            use_greek: If True, enables Greek character set (ISO 8859-7)
        """
        if self.device is None or self.endpoint is None:
            raise ValueError("Printer not initialized. Call find_printer() first.")

        try:
            # Initialize printer
            init_cmd = b'\x1B\x40'  # ESC @
            self.device.write(self.endpoint.bEndpointAddress, init_cmd)

            if use_greek:
                # Select Greek character table (ISO 8859-7)
                # ESC t n - Select character table
                # n=16 for ISO 8859-7 (Latin/Greek)
                greek_charset = b'\x1B\x74\x10'  # ESC t 16
                self.device.write(self.endpoint.bEndpointAddress, greek_charset)

                # Convert text using ISO 8859-7 encoding
                text_bytes = text.encode('iso-8859-7', errors='replace')
            else:
                # Convert text using CP437 (standard DOS) encoding
                text_bytes = text.encode('cp437', errors='replace')

            # Send text
            self.device.write(self.endpoint.bEndpointAddress, text_bytes)

            # Add newline and form feed (advance paper)
            self.device.write(self.endpoint.bEndpointAddress, b'\x0A\x0C')

            print("Text sent to printer successfully!")

        except usb.core.USBError as e:
            print(f"USB Error: {e}")
            raise
        except UnicodeEncodeError as e:
            print(f"Encoding Error: {e}")
            print("Some characters cannot be encoded. Try using --greek for Greek text.")
            raise

    def print_with_formatting(self, text, bold=False, underline=False, use_greek=False):
        """Send text with formatting options"""
        if self.device is None or self.endpoint is None:
            raise ValueError("Printer not initialized. Call find_printer() first.")

        try:
            # Initialize
            init_cmd = b'\x1B\x40'
            self.device.write(self.endpoint.bEndpointAddress, init_cmd)

            if use_greek:
                # Select ISO 8859-7 character table
                greek_charset = b'\x1B\x74\x10'  # ESC t 16
                self.device.write(self.endpoint.bEndpointAddress, greek_charset)
                text_bytes = text.encode('iso-8859-7', errors='replace')
            else:
                text_bytes = text.encode('cp437', errors='replace')

            # Enable bold
            if bold:
                bold_on = b'\x1B\x45\x01'  # ESC E 1
                self.device.write(self.endpoint.bEndpointAddress, bold_on)

            # Enable underline
            if underline:
                underline_on = b'\x1B\x2D\x01'  # ESC - 1
                self.device.write(self.endpoint.bEndpointAddress, underline_on)

            # Send text
            self.device.write(self.endpoint.bEndpointAddress, text_bytes)

            # Disable formatting
            if bold:
                bold_off = b'\x1B\x45\x00'
                self.device.write(self.endpoint.bEndpointAddress, bold_off)

            if underline:
                underline_off = b'\x1B\x2D\x00'
                self.device.write(self.endpoint.bEndpointAddress, underline_off)

            # Newline and form feed
            self.device.write(self.endpoint.bEndpointAddress, b'\x0A\x0C')

            print("Formatted text sent to printer successfully!")

        except Exception as e:
            print(f"Error: {e}")
            raise

    def list_printers(self):
        """List all available USB printers"""
        print("Searching for USB printers...")
        devices = usb.core.find(find_all=True, idVendor=self.VENDOR_ID)

        found = False
        for device in devices:
            found = True
            print(f"\nFound Epson Device:")
            print(f"  Vendor ID: {hex(device.idVendor)}")
            print(f"  Product ID: {hex(device.idProduct)}")
            try:
                print(f"  Manufacturer: {usb.util.get_string(device, device.iManufacturer)}")
                print(f"  Product: {usb.util.get_string(device, device.iProduct)}")
            except:
                print("  (Unable to read device details)")

        if not found:
            print("No Epson printers found.")

        return found


def main():
    parser = argparse.ArgumentParser(description='Print text to EPSON LX-350 printer')
    parser.add_argument('text', nargs='?', help='Text to print')
    parser.add_argument('--greek', action='store_true', help='Enable Greek character set (ISO 8859-7)')
    parser.add_argument('--bold', action='store_true', help='Print in bold')
    parser.add_argument('--underline', action='store_true', help='Print with underline')
    parser.add_argument('--list', action='store_true', help='List available printers')

    args = parser.parse_args()

    printer = EpsonLX350Printer()

    try:
        if args.list:
            printer.list_printers()
            return

        if not args.text:
            print("Error: No text provided to print")
            parser.print_help()
            sys.exit(1)

        printer.find_printer()

        if args.bold or args.underline:
            printer.print_with_formatting(
                args.text,
                bold=args.bold,
                underline=args.underline,
                use_greek=args.greek
            )
        else:
            printer.print_text(args.text, use_greek=args.greek)

    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check if printer is connected and powered on")
        print("2. Run with --list to see available printers")
        print("3. On Windows, ensure WinUSB driver is installed via Zadig")
        print("4. Install required library: pip install pyusb")
        print("5. For Greek text, use --greek flag")
        sys.exit(1)


if __name__ == "__main__":
    main()