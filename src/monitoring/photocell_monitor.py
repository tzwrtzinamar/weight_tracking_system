"""
Photocell monitoring - controls lights based on vehicle position
Runs as background thread
"""
import logging
import threading
import time
from typing import Optional
from config import settings
from src.hardware.io_modules import Adam6060
from src.core import get_hardware_state

logger = logging.getLogger(__name__)

# Output channel mapping
LIGHT_GREEN = 0  # DO0
LIGHT_RED = 1  # DO1

# Input channel mapping
DI_LEFT = 0  # DI0 - Left photocell
DI_MIDDLE = 1  # DI1 - Middle photocell (position sensor)
DI_RIGHT = 2  # DI2 - Right photocell
DI_PRINT = 3  # DI3 - Print button
DI_REPRINT = 4  # DI4 - Reprint button


class PhotocellMonitor:
    """
    Monitors photocells and controls lights accordingly
    Also detects button presses and forwards to queue_structure
    """

    def __init__(self):
        self._adam: Optional[Adam6060] = None
        self._thread: Optional[threading.Thread] = None
        self._stop_flag = False
        self._lock = threading.Lock()

        # Button debounce tracking
        self._last_button_press = {
            'print': 0,
            'reprint': 0
        }
        self._debounce_seconds = settings.BUTTON_DEBOUNCE_SECONDS

        # Connection monitoring
        self._consecutive_failures = 0
        self._max_failures = 10  # 5 seconds at 0.5s interval

        # Poll interval
        self._poll_interval = settings.PHOTOCELL_POLL_INTERVAL

    def start(self):
        """Start the monitoring thread"""
        self._stop_flag = False
        self._adam = Adam6060()

        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
        logger.info("Photocell monitor started")

    def stop(self, timeout: int = 3):
        """
        Stop the monitoring thread

        Args:
            timeout: Seconds to wait for thread to finish
        """
        logger.info("Photocell monitor stopping...")
        self._stop_flag = True

        if self._thread:
            self._thread.join(timeout=timeout)

        # Turn off lights and disconnect
        if self._adam:
            with self._lock:
                try:
                    self._set_lights(green=False, red=False)
                    self._adam.disconnect()
                except Exception as e:
                    logger.error(f"Photocell monitor shutdown error: {e}")

        logger.info("Photocell monitor stopped")

    def set_lights(self, green: bool, red: bool) -> bool:
        """
        Thread-safe light control (public API)

        Args:
            green: Green light state
            red: Red light state

        Returns:
            bool: True if successful
        """
        with self._lock:
            return self._set_lights(green, red)

    def _set_lights(self, green: bool, red: bool) -> bool:
        """
        Set lights (internal, not thread-safe)

        Args:
            green: Green light state
            red: Red light state

        Returns:
            bool: True if successful
        """
        if not self._adam:
            return False

        success = self._adam.write_multiple_outputs({
            LIGHT_GREEN: green,
            LIGHT_RED: red
        })

        if success:
            logger.info(f"Lights: Green={green}, Red={red}")
            # Update hardware state for UI
            get_hardware_state().update_lights(green, red)

        return success

    def check_position(self) -> bool:
        """
        Check if vehicle is correctly positioned
        Required: DI0=False, DI1=True, DI2=False

        Returns:
            bool: True if correctly positioned
        """
        with self._lock:
            if not self._adam:
                return False

            inputs = self._adam.read_digital_inputs(3)

            if inputs is None:
                logger.error("Cannot read inputs for position check")
                return False

            di0, di1, di2 = inputs[0], inputs[1], inputs[2]

            if di0 == False and di1 == True and di2 == False:
                logger.info(f"Position OK: DI0={di0}, DI1={di1}, DI2={di2}")
                return True
            else:
                logger.warning(f"Position WRONG: DI0={di0}, DI1={di1}, DI2={di2}")
                return False

    def _handle_print_button(self):
        """Handle print button press - add to queue_structure"""
        current_time = time.time()

        if current_time - self._last_button_press['print'] < self._debounce_seconds:
            return

        self._last_button_press['print'] = current_time

        logger.info("Print button pressed")

        from src.queue_structure import get_queue
        get_queue().add_print_weight()

    def _handle_reprint_button(self):
        """Handle reprint button press - add to queue_structure"""
        current_time = time.time()

        if current_time - self._last_button_press['reprint'] < self._debounce_seconds:
            return

        self._last_button_press['reprint'] = current_time

        logger.info("Reprint button pressed")

        from src.queue_structure import get_queue
        get_queue().add_reprint_last()

    def _update_lights_from_photocells(self, di0: bool, di1: bool, di2: bool):
        """
        Update lights based on photocell states

        Args:
            di0: Left photocell
            di1: Middle photocell (position)
            di2: Right photocell
        """
        if di0 == False and di1 == False and di2 == False:
            # No vehicle → Green ON
            self._set_lights(green=True, red=False)

        elif di0 == False and di1 == True and di2 == False:
            # Positioned correctly → Red ON
            self._set_lights(green=False, red=True)

        else:
            # Moving or other state → Lights OFF
            self._set_lights(green=True, red=False)

    def _reconnect(self):
        """Attempt to reconnect to ADAM-6060"""
        try:
            self._adam.disconnect()
            time.sleep(1)
            if self._adam.connect():
                logger.info("ADAM-6060 reconnected")
                self._consecutive_failures = 0
            else:
                logger.error("ADAM-6060 reconnection failed")
        except Exception as e:
            logger.error(f"ADAM-6060 reconnection error: {e}")

    def _monitor_loop(self):
        """Main monitoring loop"""
        hardware_state = get_hardware_state()

        # Connect to ADAM
        with self._lock:
            if not self._adam.connect():
                logger.error("Photocell monitor: ADAM connection failed")
                hardware_state.update_adam_connection(False)
                return

        hardware_state.update_adam_connection(True)
        logger.info("Photocell monitor loop started")

        while not self._stop_flag:
            try:
                with self._lock:
                    inputs = self._adam.read_digital_inputs(6)

                if inputs is not None:
                    self._consecutive_failures = 0

                    # Photocells
                    di0, di1, di2 = inputs[0], inputs[1], inputs[2]

                    # Update hardware state for UI
                    hardware_state.update_photocells(di0, di1, di2)

                    # Buttons
                    button_print = inputs[3]
                    button_reprint = inputs[4]

                    # Handle buttons
                    if button_print:
                        self._handle_print_button()

                    if button_reprint:
                        self._handle_reprint_button()

                    # Update lights (skip if locked during card processing)
                    if not hardware_state.lights_locked:
                        with self._lock:
                            self._update_lights_from_photocells(di0, di1, di2)

                else:
                    self._consecutive_failures += 1
                    logger.warning(f"ADAM read failed ({self._consecutive_failures}/{self._max_failures})")

                    # If socket is dead, reconnect immediately
                    if not self._adam.is_connected():
                        logger.warning("ADAM socket lost - reconnecting immediately")
                        self._reconnect()
                        if self._adam.is_connected():
                            hardware_state.update_adam_connection(True)

                    if self._consecutive_failures >= self._max_failures:
                        logger.error("ADAM connection lost - safety lights OFF")
                        hardware_state.update_adam_connection(False)
                        with self._lock:
                            self._set_lights(green=False, red=False)
                        self._reconnect()

            except Exception as e:
                logger.error(f"Photocell monitor error: {e}", exc_info=True)

            time.sleep(self._poll_interval)

        hardware_state.update_adam_connection(False)
        logger.info("Photocell monitor loop stopped")


# Singleton instance
_monitor: Optional[PhotocellMonitor] = None


def get_monitor() -> PhotocellMonitor:
    """Get photocell monitor singleton"""
    global _monitor
    if _monitor is None:
        _monitor = PhotocellMonitor()
    return _monitor


def start_monitoring():
    """Start photocell monitoring"""
    get_monitor().start()


def stop_monitoring():
    """Stop photocell monitoring"""
    monitor = get_monitor()
    if monitor:
        monitor.stop()


def set_lights_safe(green: bool, red: bool) -> bool:
    """Thread-safe light control"""
    return get_monitor().set_lights(green, red)


def check_position() -> bool:
    """Check if vehicle is correctly positioned"""
    return get_monitor().check_position()