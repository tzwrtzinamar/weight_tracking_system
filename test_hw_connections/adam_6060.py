"""
ADAM-6060 Simplified Script
Two separate programs: one reads inputs continuously, one controls outputs
"""

from pymodbus.client import ModbusTcpClient
import time
import sys

# ==================== CONFIGURATION ====================
ADAM_IP = "192.168.1.97"
ADAM_PORT = 502
UNIT_ID = 1

DI_ADDRESS = 0  # Digital Inputs start at address 0
DO_ADDRESS = 16  # Relay Outputs start at address 16


# ==================== HELPER FUNCTIONS ====================

def connect_adam():
    """Connect to ADAM-6060"""
    client = ModbusTcpClient(host=ADAM_IP, port=ADAM_PORT, timeout=3)
    if client.connect():
        print(f"✓ Connected to ADAM-6060 at {ADAM_IP}")
        return client
    else:
        print(f"✗ Failed to connect to {ADAM_IP}")
        return None


def read_inputs(client):
    """Read all 6 digital inputs"""
    try:
        result = client.read_discrete_inputs(address=DI_ADDRESS, count=6, device_id=UNIT_ID)
        if not result.isError():
            return result.bits[:6]
        else:
            print(f"Error reading inputs: {result}")
            return None
    except Exception as e:
        print(f"Exception: {e}")
        return None


def write_output(client, channel, state):
    """Write to single relay output (0-5)"""
    try:
        address = DO_ADDRESS + channel
        result = client.write_coil(address=address, value=state, device_id=UNIT_ID)
        if not result.isError():
            return True
        else:
            print(f"Error writing DO{channel}: {result}")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False


def write_all_outputs(client, states):
    """Write to all 6 relay outputs"""
    try:
        result = client.write_coils(address=DO_ADDRESS, values=states, device_id=UNIT_ID)
        if not result.isError():
            return True
        else:
            print(f"Error writing outputs: {result}")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False


# ==================== PROGRAM 1: READ INPUTS ====================

def read_inputs_continuously():
    """
    Program 1: Continuously read digital inputs from ADAM-6060
    Press Ctrl+C to stop
    """
    print("\n" + "=" * 70)
    print("PROGRAM 1: Reading Digital Inputs from ADAM-6060")
    print("=" * 70)
    print("Press Ctrl+C to stop\n")

    client = connect_adam()
    if not client:
        return

    try:
        print("Reading inputs...")
        print("-" * 70)

        while True:
            # Read all 6 inputs
            inputs = read_inputs(client)

            if inputs:
                # Format and display
                timestamp = time.strftime("%H:%M:%S")
                status = " | ".join([
                    f"DI{i}:{'HIGH' if state else 'LOW '}"
                    for i, state in enumerate(inputs)
                ])

                # Print on same line (overwrite previous)
                print(f"[{timestamp}] {status}", end='\r')
            else:
                print("Connection lost! Reconnecting...")
                client.close()
                time.sleep(2)
                client = connect_adam()
                if not client:
                    print("Failed to reconnect. Exiting...")
                    break

            time.sleep(0.1)  # Read every 100ms

    except KeyboardInterrupt:
        print("\n\n✓ Stopped by user")

    finally:
        client.close()
        print("Disconnected")


# ==================== PROGRAM 2: SEND OUTPUTS ====================

def send_outputs_interactively():
    """
    Program 2: Send commands to control ADAM-6060 relay outputs
    Interactive menu to control relays
    """
    print("\n" + "=" * 70)
    print("PROGRAM 2: Send Commands to ADAM-6060 Relay Outputs")
    print("=" * 70)

    client = connect_adam()
    if not client:
        return

    try:
        while True:
            print("\n" + "-" * 70)
            print("Commands:")
            print("  1-6: Toggle relay DO0-DO5")
            print("  on <channel>: Turn ON relay (e.g., 'on 0')")
            print("  off <channel>: Turn OFF relay (e.g., 'off 0')")
            print("  all on: Turn ON all relays")
            print("  all off: Turn OFF all relays")
            print("  pattern: Set custom pattern")
            print("  exit: Quit")
            print("-" * 70)

            cmd = input("\nEnter command: ").strip().lower()

            if cmd == "exit":
                break

            elif cmd in ["1", "2", "3", "4", "5", "6"]:
                channel = int(cmd) - 1
                print(f"Toggling DO{channel}...")
                write_output(client, channel, True)
                time.sleep(0.5)
                write_output(client, channel, False)
                print(f"✓ DO{channel} toggled (ON → OFF)")

            elif cmd.startswith("on "):
                try:
                    channel = int(cmd.split()[1])
                    if 0 <= channel <= 5:
                        write_output(client, channel, True)
                        print(f"✓ DO{channel} turned ON")
                    else:
                        print("Channel must be 0-5")
                except (IndexError, ValueError):
                    print("Usage: on <channel>  (e.g., on 0)")

            elif cmd.startswith("off "):
                try:
                    channel = int(cmd.split()[1])
                    if 0 <= channel <= 5:
                        write_output(client, channel, False)
                        print(f"✓ DO{channel} turned OFF")
                    else:
                        print("Channel must be 0-5")
                except (IndexError, ValueError):
                    print("Usage: off <channel>  (e.g., off 0)")

            elif cmd == "all on":
                write_all_outputs(client, [True] * 6)
                print("✓ All relays turned ON")

            elif cmd == "all off":
                write_all_outputs(client, [False] * 6)
                print("✓ All relays turned OFF")

            elif cmd == "pattern":
                print("\nEnter pattern (6 values: 1=ON, 0=OFF)")
                print("Example: 101010 means ON,OFF,ON,OFF,ON,OFF")
                pattern_str = input("Pattern: ").strip()

                if len(pattern_str) == 6 and all(c in '01' for c in pattern_str):
                    pattern = [c == '1' for c in pattern_str]
                    write_all_outputs(client, pattern)
                    print(f"✓ Pattern set: {['ON' if s else 'OFF' for s in pattern]}")
                else:
                    print("Invalid pattern. Must be 6 digits of 0 or 1")

            else:
                print("Unknown command")

    except KeyboardInterrupt:
        print("\n\n✓ Stopped by user")

    finally:
        # Turn off all relays before exit
        print("\nTurning off all relays...")
        write_all_outputs(client, [False] * 6)
        client.close()
        print("Disconnected")


# ==================== PROGRAM 3: AUTO TRIGGER ====================

def auto_trigger_loop():
    """
    Program 3: Automatic trigger - sends periodic commands
    Toggle relays automatically every few seconds
    """
    print("\n" + "=" * 70)
    print("PROGRAM 3: Auto Trigger - Automatic Relay Control")
    print("=" * 70)
    print("Press Ctrl+C to stop\n")

    client = connect_adam()
    if not client:
        return

    try:
        counter = 0

        while True:
            # Example 1: Sequential pattern
            print(f"\n[Cycle {counter}]")

            # Turn on relays one by one
            for i in range(6):
                print(f"  DO{i} ON")
                write_output(client, i, True)
                time.sleep(0.5)

            time.sleep(1)

            # Turn off relays one by one
            for i in range(6):
                print(f"  DO{i} OFF")
                write_output(client, i, False)
                time.sleep(0.5)

            time.sleep(1)

            # Alternating pattern
            print("  Pattern: Alternating")
            write_all_outputs(client, [True, False, True, False, True, False])
            time.sleep(2)

            write_all_outputs(client, [False, True, False, True, False, True])
            time.sleep(2)

            # All off
            write_all_outputs(client, [False] * 6)
            time.sleep(1)

            counter += 1

    except KeyboardInterrupt:
        print("\n\n✓ Stopped by user")

    finally:
        write_all_outputs(client, [False] * 6)
        client.close()
        print("Disconnected")


# ==================== PROGRAM 4: SIMPLE TRIGGER ====================

def simple_trigger():
    """
    Program 4: Simple trigger - pulse a relay every few seconds
    """
    print("\n" + "=" * 70)
    print("PROGRAM 4: Simple Trigger - Pulse DO0 every 3 seconds")
    print("=" * 70)
    print("Press Ctrl+C to stop\n")

    client = connect_adam()
    if not client:
        return

    try:
        pulse_count = 0

        while True:
            # Send trigger pulse on DO0
            timestamp = time.strftime("%H:%M:%S")
            print(f"[{timestamp}] Trigger #{pulse_count}: DO0 ON")

            write_output(client, 0, True)  # Turn ON
            time.sleep(0.5)  # Wait 500ms
            write_output(client, 0, False)  # Turn OFF

            print(f"[{timestamp}] Trigger #{pulse_count}: DO0 OFF")

            pulse_count += 1

            # Wait 3 seconds before next trigger
            time.sleep(3)

    except KeyboardInterrupt:
        print("\n\n✓ Stopped by user")

    finally:
        write_all_outputs(client, [False] * 6)
        client.close()
        print("Disconnected")


# ==================== MAIN MENU ====================

def main():
    """Main menu to choose program"""

    print("\n" + "=" * 70)
    print("ADAM-6060 Simplified Control")
    print("=" * 70)
    print(f"Device: {ADAM_IP}:{ADAM_PORT}")
    print()
    print("Choose program:")
    print()
    print("1. Read Inputs Continuously")
    print("   → Continuously read and display all digital inputs")
    print()
    print("2. Send Outputs Interactively")
    print("   → Control relays with commands (on/off/toggle)")
    print()
    print("3. Auto Trigger Loop")
    print("   → Automatic sequential relay control pattern")
    print()
    print("4. Simple Trigger")
    print("   → Pulse DO0 every 3 seconds (like a heartbeat)")
    print()
    print("0. Exit")
    print("=" * 70)

    choice = input("\nChoice (0-4): ").strip()

    if choice == "1":
        read_inputs_continuously()
    elif choice == "2":
        send_outputs_interactively()
    elif choice == "3":
        auto_trigger_loop()
    elif choice == "4":
        simple_trigger()
    elif choice == "0":
        print("Exiting...")
    else:
        print("Invalid choice")


if __name__ == "__main__":
    # Check dependencies
    try:
        import pymodbus
    except ImportError:
        print("✗ Please install: pip install pymodbus==3.5.4")
        sys.exit(1)

    main()