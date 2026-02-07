#!/usr/bin/env python3
"""
Script to send text to EPSON LX-350 printer via Windows Print Spooler
Supports Greek characters using ISO 8859-7 encoding
Uses win32print (works when Windows printer driver is installed)
"""

import sys
import argparse
import os

try:
    import win32print
    import win32con
except ImportError:
    print("Error: pywin32 is not installed.")
    print("Install it with: pip install pywin32")
    sys.exit(1)


class EpsonLX350Printer:
    """Class to handle printing to EPSON LX-350 via Windows Print Spooler"""

    def __init__(self, printer_name=None):
        self.printer_name = printer_name
        self.handle = None

    def find_printer(self):
        """Find the EPSON LX-350 printer in Windows"""
        printers = [p[2] for p in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)]

        if self.printer_name:
            # User specified a printer name
            if self.printer_name in printers:
                print(f"Using specified printer: {self.printer_name}")
                return
            else:
                print(f"Printer '{self.printer_name}' not found.")
                print(f"Available printers: {printers}")
                raise ValueError(f"Printer '{self.printer_name}' not found")

        # Auto-detect Epson LX-350
        epson_printers = [p for p in printers if 'lx-350' in p.lower() or 'lx350' in p.lower()]

        if epson_printers:
            self.printer_name = epson_printers[0]
            print(f"Found printer: {self.printer_name}")
            return

        # Try any Epson printer
        epson_printers = [p for p in printers if 'epson' in p.lower()]
        if epson_printers:
            self.printer_name = epson_printers[0]
            print(f"Found Epson printer: {self.printer_name}")
            return

        print("No Epson printer found.")
        print(f"Available printers: {printers}")
        raise ValueError("EPSON printer not found. Please check printer installation.")

    def _send_raw(self, data):
        """Send raw bytes to the printer using Windows RAW printing"""
        try:
            self.handle = win32print.OpenPrinter(self.printer_name)
            # Start a raw document - this sends bytes directly to the printer
            # bypassing any driver rendering, just like pyusb did
            job_id = win32print.StartDocPrinter(self.handle, 1, ("Python Print Job", None, "RAW"))
            win32print.StartPagePrinter(self.handle)
            win32print.WritePrinter(self.handle, data)
            win32print.EndPagePrinter(self.handle)
            win32print.EndDocPrinter(self.handle)
            return job_id
        except Exception as e:
            raise RuntimeError(f"Failed to send data to printer: {e}")
        finally:
            if self.handle:
                win32print.ClosePrinter(self.handle)
                self.handle = None

    def print_text(self, text, use_greek=False):
        """Send text to the printer

        Args:
            text: Text to print
            use_greek: If True, enables Greek character set (ISO 8859-7)
        """
        if self.printer_name is None:
            raise ValueError("Printer not initialized. Call find_printer() first.")

        # Build the command buffer
        buffer = bytearray()

        # Initialize printer: ESC @
        buffer.extend(b'\x1B\x40')

        if use_greek:
            # Select Greek character table (ISO 8859-7)
            # ESC t 16 - Select character table 16 (ISO 8859-7)
            buffer.extend(b'\x1B\x74\x10')
            text_bytes = text.encode('iso-8859-7', errors='replace')
        else:
            # CP437 (standard DOS) encoding
            text_bytes = text.encode('cp437', errors='replace')

        # Send text
        buffer.extend(text_bytes)

        # Add newline and form feed
        buffer.extend(b'\x0A\x0C')

        # Send everything to printer
        self._send_raw(bytes(buffer))
        print("Text sent to printer successfully!")

    def print_with_formatting(self, text, bold=False, underline=False, use_greek=False):
        """Send text with formatting options"""
        if self.printer_name is None:
            raise ValueError("Printer not initialized. Call find_printer() first.")

        # Build the command buffer
        buffer = bytearray()

        # Initialize: ESC @
        buffer.extend(b'\x1B\x40')

        if use_greek:
            # Select ISO 8859-7 character table
            buffer.extend(b'\x1B\x74\x10')
            text_bytes = text.encode('iso-8859-7', errors='replace')
        else:
            text_bytes = text.encode('cp437', errors='replace')

        # Enable bold: ESC E 1
        if bold:
            buffer.extend(b'\x1B\x45\x01')

        # Enable underline: ESC - 1
        if underline:
            buffer.extend(b'\x1B\x2D\x01')

        # Add text
        buffer.extend(text_bytes)

        # Disable formatting
        if bold:
            buffer.extend(b'\x1B\x45\x00')
        if underline:
            buffer.extend(b'\x1B\x2D\x00')

        # Newline and form feed
        buffer.extend(b'\x0A\x0C')

        # Send everything to printer
        self._send_raw(bytes(buffer))
        print("Formatted text sent to printer successfully!")

    def print_file(self, filepath, use_greek=False):
        """Print contents of a text file

        Args:
            filepath: Path to the text file
            use_greek: If True, enables Greek character set (ISO 8859-7)
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        # Try reading with utf-8 first, fall back to other encodings
        text = None
        for encoding in ['utf-8', 'iso-8859-7', 'cp1253', 'cp437', 'latin-1']:
            try:
                with open(filepath, 'r', encoding=encoding) as f:
                    text = f.read()
                print(f"File read with encoding: {encoding}")
                break
            except (UnicodeDecodeError, UnicodeError):
                continue

        if text is None:
            raise ValueError(f"Could not read file with any supported encoding: {filepath}")

        # Auto-detect Greek if not specified
        if not use_greek:
            # Check for Greek Unicode characters
            for char in text:
                if '\u0370' <= char <= '\u03FF' or '\u1F00' <= char <= '\u1FFF':
                    use_greek = True
                    print("Greek characters detected, enabling Greek mode")
                    break

        print(f"Printing file: {filepath}")
        self.print_text(text, use_greek=use_greek)

    def list_printers(self):
        """List all available Windows printers"""
        print("Available Windows printers:")
        print("-" * 40)

        printers = win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)
        default_printer = win32print.GetDefaultPrinter()

        found_epson = False
        for flags, description, name, comment in printers:
            is_default = " (DEFAULT)" if name == default_printer else ""
            is_epson = " <-- EPSON" if 'epson' in name.lower() else ""
            if 'epson' in name.lower():
                found_epson = True
            print(f"  {name}{is_default}{is_epson}")

        print("-" * 40)
        if not found_epson:
            print("No Epson printers found in Windows.")
        print(f"Default printer: {default_printer}")

        return found_epson


def main():
    parser = argparse.ArgumentParser(description='Print text to EPSON LX-350 printer (Windows driver)')
    parser.add_argument('text', nargs='?', help='Text to print (or file path with --file)')
    parser.add_argument('--file', action='store_true', help='Treat argument as a file path to print')
    parser.add_argument('--greek', action='store_true', help='Enable Greek character set (ISO 8859-7)')
    parser.add_argument('--bold', action='store_true', help='Print in bold')
    parser.add_argument('--underline', action='store_true', help='Print with underline')
    parser.add_argument('--list', action='store_true', help='List available printers')
    parser.add_argument('--printer', type=str, help='Specify printer name (default: auto-detect Epson)')

    args = parser.parse_args()

    printer = EpsonLX350Printer(printer_name=args.printer)

    try:
        if args.list:
            printer.list_printers()
            return

        if not args.text:
            print("Error: No text or file provided to print")
            parser.print_help()
            sys.exit(1)

        printer.find_printer()

        if args.file:
            # Print a file
            printer.print_file(args.text, use_greek=args.greek)
        elif args.bold or args.underline:
            # Print with formatting
            printer.print_with_formatting(
                args.text,
                bold=args.bold,
                underline=args.underline,
                use_greek=args.greek
            )
        else:
            # Print plain text
            printer.print_text(args.text, use_greek=args.greek)

    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check if printer is connected and powered on")
        print("2. Run with --list to see available printers")
        print("3. Ensure printer appears in Windows Settings > Printers & Scanners")
        print("4. Install required library: pip install pywin32")
        print("5. For Greek text, use --greek flag")
        sys.exit(1)


if __name__ == "__main__":
    main()