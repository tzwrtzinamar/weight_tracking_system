import socket

ADAM_IP = "192.168.1.43"
ADAM_PORT = 5300

def print_greek_lines(lines):
    """
    Print multiple lines of Greek text

    Args:
        lines: List of Greek text strings
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((ADAM_IP, ADAM_PORT))

        # Initialize printer
        message = b"\x1B\x40"

        # Add each line
        for line in lines:
            message += line.encode('iso-8859-7') + b"\n"

        # Add extra line feeds at end
        message += b"\n\n"

        # Send and close
        sock.send(message)
        sock.close()

        print(f"✓ Printed {len(lines)} lines")
        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        return False


# Example usage
if __name__ == "__main__":
    my_lines = [
        "Απόδειξη Πώλησης",
        "=" * 30,
        "Προϊόν: Καφές",
        "Τιμή: 2.50€",
        "=" * 30,
        "Ευχαριστούμε!"
    ]

    print_greek_lines(my_lines)