"""
Abstract base class for scale hardware
"""
from abc import ABC, abstractmethod


class BaseScale(ABC):
    """Base interface for all scale drivers"""

    @abstractmethod
    def connect(self):
        """Connect to scale hardware"""
        pass

    @abstractmethod
    def disconnect(self):
        """Disconnect from scale hardware"""
        pass

    @abstractmethod
    def read_raw(self):
        """Read raw data from scale"""
        pass

    @abstractmethod
    def is_connected(self):
        """Check if connected"""
        pass