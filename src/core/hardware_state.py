"""
Shared hardware state - singleton accessed by both backend and UI
Thread-safe state container for real-time hardware values
"""
import threading
from dataclasses import dataclass, field
from typing import Callable, List
from config import settings


@dataclass
class HardwareState:
    """
    Thread-safe container for hardware state
    Updated by monitoring threads, read by UI
    """

    # Scale state
    weight: int = 0
    is_stable: bool = False
    scale_connected: bool = False

    # Photocell state (digital inputs)
    di0: bool = False  # Left photocell
    di1: bool = False  # Middle photocell (position)
    di2: bool = False  # Right photocell

    # Light state (digital outputs)
    green_light: bool = False
    red_light: bool = False

    # ADAM connection
    adam_connected: bool = False

    # Vehicle change detection
    vehicle_changed: bool = True  # Starts True so first card works

    lights_locked: bool = False # When True, photocell monitor skips light control

    # Thread safety
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    # Callbacks for UI updates
    _listeners: List[Callable] = field(default_factory=list, repr=False)

    def update_scale(self, weight: int, is_stable: bool, connected: bool):
        """Update scale state (called by ScaleMonitor)"""
        with self._lock:
            self.weight = weight
            self.is_stable = is_stable
            self.scale_connected = connected
        self._notify_listeners()

    def update_photocells(self, di0: bool, di1: bool, di2: bool):
        """Update photocell state (called by PhotocellMonitor)"""
        with self._lock:
            self.di0 = di0
            self.di1 = di1
            self.di2 = di2
        self._notify_listeners()

    def update_lights(self, green: bool, red: bool):
        """Update light state (called by PhotocellMonitor)"""
        with self._lock:
            self.green_light = green
            self.red_light = red
        self._notify_listeners()

    def update_adam_connection(self, connected: bool):
        """Update ADAM connection state"""
        with self._lock:
            self.adam_connected = connected
        self._notify_listeners()

    def check_vehicle_change(self, weight: int):
        """
        Check if weight dropped below threshold (called by ScaleMonitor every 200ms)
        If vehicle_changed is already True, do nothing
        If weight drops below threshold, flip to True and unlock lights
        """
        with self._lock:
            if not self.vehicle_changed and weight < settings.VEHICLE_CHANGE_WEIGHT_THRESHOLD:
                self.vehicle_changed = True
                self.lights_locked = False

    def reset_vehicle_changed(self):
        """
        Mark vehicle_changed as False (called after successful card processing)
        Locks out next card event and locks lights until vehicle leaves
        """
        with self._lock:
            self.vehicle_changed = False

    def get_state(self) -> dict:
        """Get current state as dictionary (thread-safe)"""
        with self._lock:
            return {
                'weight': self.weight,
                'is_stable': self.is_stable,
                'scale_connected': self.scale_connected,
                'di0': self.di0,
                'di1': self.di1,
                'di2': self.di2,
                'green_light': self.green_light,
                'red_light': self.red_light,
                'adam_connected': self.adam_connected,
                'vehicle_changed': self.vehicle_changed,
                'lights_locked': self.lights_locked
            }

    def add_listener(self, callback: Callable):
        """Add a listener to be notified on state changes"""
        self._listeners.append(callback)

    def remove_listener(self, callback: Callable):
        """Remove a listener"""
        if callback in self._listeners:
            self._listeners.remove(callback)

    def _notify_listeners(self):
        """Notify all listeners of state change"""
        for listener in self._listeners:
            try:
                listener()
            except Exception:
                pass


# Singleton instance
_hardware_state: HardwareState = None


def get_hardware_state() -> HardwareState:
    """Get hardware state singleton"""
    global _hardware_state
    if _hardware_state is None:
        _hardware_state = HardwareState()
    return _hardware_state