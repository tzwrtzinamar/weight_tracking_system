"""
Scale monitoring - continuous weight reading for UI display
Runs as background thread, updates hardware_state
"""
import logging
import threading
import time
from typing import Optional

from config import settings
from src.core import get_hardware_state
from src.hardware.scales import parse_scale_response
from src.hardware.scales.serial_scale import get_serial_scale

logger = logging.getLogger(__name__)


class ScaleMonitor:
    """
    Monitors scale weight continuously via direct serial connection
    Shows ALL weights (stable and unstable) for UI display
    """

    def __init__(self):
        self._thread: Optional[threading.Thread] = None
        self._stop_flag = False

        # Poll interval (200ms)
        self._poll_interval = settings.SCALE_POLL_INTERVAL

        # Connection tracking
        self._consecutive_failures = 0
        self._max_failures = 10

    def start(self):
        """Start the monitoring thread"""
        self._stop_flag = False
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
        logger.info("Scale monitor started")

    def stop(self, timeout: int = 3):
        """Stop the monitoring thread"""
        logger.info("Scale monitor stopping...")
        self._stop_flag = True

        if self._thread:
            self._thread.join(timeout=timeout)

        logger.info("Scale monitor stopped")

    def _monitor_loop(self):
        """Main monitoring loop - direct serial reading"""
        hardware_state = get_hardware_state()
        scale = get_serial_scale()

        logger.info("Scale monitor loop started")

        # Initial connection
        if not scale.connect():
            logger.error("Scale monitor: Initial connection failed")
            hardware_state.update_scale(weight=0, is_stable=False, connected=False)

        while not self._stop_flag:
            try:
                # Ensure connected
                if not scale.is_connected():
                    if scale.connect():
                        logger.info("Scale reconnected")
                        self._consecutive_failures = 0
                    else:
                        self._consecutive_failures += 1
                        if self._consecutive_failures >= self._max_failures:
                            hardware_state.update_scale(weight=0, is_stable=False, connected=False)
                        time.sleep(self._poll_interval)
                        continue

                # Read raw data
                raw_data = scale.read_raw()

                if raw_data:
                    reading = parse_scale_response(raw_data)

                    if reading:
                        # ALWAYS update weight for UI (stable or not)
                        hardware_state.update_scale(
                            weight=int(reading.weight),
                            is_stable=reading.is_stable,
                            connected=True
                        )
                        hardware_state.check_vehicle_change(int(reading.weight))
                        self._consecutive_failures = 0

                # No data is normal - scale sends data periodically
                # Don't treat as failure

            except Exception as e:
                logger.error(f"Scale monitor error: {e}")
                self._consecutive_failures += 1

                if self._consecutive_failures >= self._max_failures:
                    hardware_state.update_scale(weight=0, is_stable=False, connected=False)

            time.sleep(self._poll_interval)

        # Cleanup on stop
        hardware_state.update_scale(weight=0, is_stable=False, connected=False)
        logger.info("Scale monitor loop stopped")


# Singleton instance
_monitor: Optional[ScaleMonitor] = None


def get_scale_monitor() -> ScaleMonitor:
    """Get scale monitor singleton"""
    global _monitor
    if _monitor is None:
        _monitor = ScaleMonitor()
    return _monitor


def start_scale_monitoring():
    """Start scale monitoring"""
    get_scale_monitor().start()


def stop_scale_monitoring():
    """Stop scale monitoring"""
    monitor = get_scale_monitor()
    if monitor:
        monitor.stop()