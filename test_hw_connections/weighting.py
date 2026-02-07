import serial
import time


class WeighingMachine:
    def __init__(self, port='COM3'):
        self.port = port
        self.baudrate = 9600
        self.bytesize = serial.EIGHTBITS
        self.parity = serial.PARITY_NONE
        self.stopbits = serial.STOPBITS_ONE
        self.timeout = 1.5
        self.serial_connection = None

    def connect(self):
        """Establish connection to the weighing machine"""
        try:
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=self.bytesize,
                parity=self.parity,
                stopbits=self.stopbits,
                timeout=self.timeout
            )
            print(f"✓ Connected to weighing machine at {self.port}")
            print(f"  Settings: {self.baudrate}bps, 8-N-1\n")
            time.sleep(1)
            self.serial_connection.reset_input_buffer()
            return True
        except serial.SerialException as e:
            print(f"✗ Connection error: {e}")
            return False

    def parse_weight_data(self, raw_data):
        """
        Parse the weight data from the machine
        Expected format: "1,ST,         0,           0,         0,kg"
        """
        try:
            # Clean up the data
            data = raw_data.strip()

            # Split by comma
            parts = [p.strip() for p in data.split(',')]

            if len(parts) >= 2:
                # Extract relevant information
                result = {}

                # First field might be a sequence number
                result['sequence'] = parts[0] if parts[0].isdigit() else None

                # Second field is often the status (ST = Stable, US = Unstable)
                if len(parts) > 1:
                    result['status'] = parts[1]

                # Look for the weight value (usually a number with spaces)
                for i, part in enumerate(parts):
                    # Try to find numeric values
                    cleaned = part.replace(' ', '')
                    if cleaned and (cleaned.replace('.', '').replace('-', '').isdigit() or
                                    cleaned.replace(',', '').replace('.', '').replace('-', '').isdigit()):
                        result['weight'] = cleaned
                        # Next part might be the unit
                        if i + 1 < len(parts):
                            result['unit'] = parts[i + 1]
                        break

                return result

            return None

        except Exception as e:
            print(f"Parse error: {e}")
            return None

    def read_weight(self):
        """Read and parse weight from the machine"""
        if not self.serial_connection or not self.serial_connection.is_open:
            print("✗ Not connected")
            return None

        try:
            if self.serial_connection.in_waiting > 0:
                data = self.serial_connection.readline()
                decoded = data.decode('utf-8', errors='ignore').strip()

                if decoded:
                    return decoded
            return None

        except Exception as e:
            print(f"Read error: {e}")
            return None

    def disconnect(self):
        """Close the serial connection"""
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            print("\n✓ Connection closed")


# Example 1: Simple continuous reading
def simple_read():
    scale = WeighingMachine()

    if not scale.connect():
        return

    print("Reading weight data (Press Ctrl+C to stop)...\n")
    print("-" * 60)

    try:
        while True:
            raw_data = scale.read_weight()

            if raw_data:
                print(f"Raw: {raw_data}")

                # Parse the data
                parsed = scale.parse_weight_data(raw_data)
                if parsed:
                    weight = parsed.get('weight', 'N/A')
                    unit = parsed.get('unit', '')
                    status = parsed.get('status', '')
                    print(f"  → Weight: {weight} {unit} | Status: {status}")
                    print("-" * 60)

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        scale.disconnect()


# Example 2: Read only stable weights
def read_stable_weights():
    scale = WeighingMachine()

    if not scale.connect():
        return

    print("Reading STABLE weights only (Press Ctrl+C to stop)...\n")
    print("-" * 60)

    try:
        while True:
            raw_data = scale.read_weight()

            if raw_data:
                parsed = scale.parse_weight_data(raw_data)

                if parsed and parsed.get('status') == 'ST':  # ST = Stable
                    weight = parsed.get('weight', 'N/A')
                    unit = parsed.get('unit', '')
                    print(f"Stable Weight: {weight} {unit}")
                    print("-" * 60)

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        scale.disconnect()


# Example 3: Get single weight reading
def get_single_weight():
    scale = WeighingMachine()

    if not scale.connect():
        return None

    print("Waiting for stable weight reading...\n")

    try:
        timeout = time.time() + 10  # 10 second timeout

        while time.time() < timeout:
            raw_data = scale.read_weight()

            if raw_data:
                parsed = scale.parse_weight_data(raw_data)

                if parsed and parsed.get('status') == 'ST':
                    weight = parsed.get('weight', 'N/A')
                    unit = parsed.get('unit', '')
                    print(f"✓ Got stable weight: {weight} {unit}")
                    scale.disconnect()
                    return {'weight': weight, 'unit': unit}

            time.sleep(0.1)

        print("✗ Timeout: No stable weight received")

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        scale.disconnect()

    return None


# Main execution
if __name__ == "__main__":
    print("=" * 60)
    print("WEIGHING MACHINE - SERIAL READER")
    print("=" * 60)
    print("\nChoose an option:")
    print("1. Continuous reading (shows all data)")
    print("2. Stable weights only")
    print("3. Get single weight reading")

    choice = input("\nEnter choice (1/2/3): ").strip()

    print()

    if choice == '1':
        simple_read()
    elif choice == '2':
        read_stable_weights()
    elif choice == '3':
        result = get_single_weight()
        if result:
            print(f"\nFinal result: {result}")
    else:
        print("Invalid choice")