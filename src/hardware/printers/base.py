"""
Abstract base class for printer hardware
"""
from abc import ABC, abstractmethod


class BasePrinter(ABC):
    """Base interface for all printer drivers"""

    @abstractmethod
    def connect(self) -> bool:
        """Connect to printer hardware"""
        pass

    @abstractmethod
    def disconnect(self):
        """Disconnect from printer hardware"""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connected"""
        pass

    @abstractmethod
    def print_raw(self, data: bytes) -> bool:
        """Send raw bytes to printer"""
        pass

    @abstractmethod
    def test_connection(self) -> bool:
        """Test if printer is reachable"""
        pass