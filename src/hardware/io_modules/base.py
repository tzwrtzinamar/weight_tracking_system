"""
Abstract base class for I/O module hardware
"""
from abc import ABC, abstractmethod
from typing import Optional, Tuple, List


class BaseIOModule(ABC):
    """Base interface for all I/O module drivers"""

    @abstractmethod
    def connect(self) -> bool:
        """Connect to I/O module"""
        pass

    @abstractmethod
    def disconnect(self):
        """Disconnect from I/O module"""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connected"""
        pass

    @abstractmethod
    def read_digital_inputs(self, count: int) -> Optional[List[bool]]:
        """Read digital inputs"""
        pass

    @abstractmethod
    def write_digital_output(self, channel: int, state: bool) -> bool:
        """Write single digital output"""
        pass