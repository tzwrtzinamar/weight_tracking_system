"""
ADAM-6060 I/O module driver - low-level Modbus communication ONLY
No business logic, no light state management
"""
import logging
from typing import Optional, List
from pymodbus.client import ModbusTcpClient
from config import settings
from src.hardware.io_modules.base import BaseIOModule

logger = logging.getLogger(__name__)

# ADAM-6060 Modbus addresses
DI_ADDRESS = 0  # Digital Inputs start address
DO_ADDRESS = 16  # Relay Outputs start address
UNIT_ID = 1


class Adam6060(BaseIOModule):
    """
    Low-level driver for ADAM-6060 I/O module
    ONLY handles Modbus communication
    """

    def __init__(self, ip: str = None, port: int = None, timeout: int = 3):
        """
        Initialize ADAM-6060 connection parameters

        Args:
            ip: Module IP address (default from settings)
            port: Modbus port (default from settings)
            timeout: Connection timeout in seconds
        """
        self.ip = ip or settings.ADAM_IP
        self.port = port or settings.ADAM_PORT
        self.timeout = timeout
        self._client: Optional[ModbusTcpClient] = None

    def connect(self) -> bool:
        """
        Connect to ADAM-6060

        Returns:
            bool: True if connected
        """
        try:
            self._client = ModbusTcpClient(
                host=self.ip,
                port=self.port,
                timeout=self.timeout
            )

            if self._client.connect():
                logger.info(f"ADAM-6060 connected: {self.ip}:{self.port}")
                return True
            else:
                logger.error(f"ADAM-6060 connection failed: {self.ip}:{self.port}")
                self._client = None
                return False

        except Exception as e:
            logger.error(f"ADAM-6060 connection error: {e}")
            self._client = None
            return False

    def disconnect(self):
        """Disconnect from ADAM-6060"""
        if self._client:
            try:
                self._client.close()
            except Exception as e:
                logger.error(f"ADAM-6060 disconnect error: {e}")
            finally:
                self._client = None

    def is_connected(self) -> bool:
        """Check if connected"""
        return self._client is not None and self._client.connected

    def read_digital_inputs(self, count: int = 6) -> Optional[List[bool]]:
        """
        Read digital inputs

        Args:
            count: Number of inputs to read (default: 6)

        Returns:
            List[bool]: Input states or None if error
        """
        if not self._client:
            logger.error("ADAM-6060 not connected")
            return None

        try:
            result = self._client.read_discrete_inputs(
                address=DI_ADDRESS,
                count=count,
                device_id=UNIT_ID
            )

            if not result.isError():
                return list(result.bits[:count])
            else:
                logger.error(f"ADAM-6060 read error: {result}")
                return None

        except Exception as e:
            logger.error(f"ADAM-6060 read exception: {e}")
            self.disconnect()
            return None

    def write_digital_output(self, channel: int, state: bool) -> bool:
        """
        Write single digital output

        Args:
            channel: Output channel (0-5)
            state: True=ON, False=OFF

        Returns:
            bool: True if successful
        """
        if not self._client:
            logger.error("ADAM-6060 not connected")
            return False

        try:
            address = DO_ADDRESS + channel
            result = self._client.write_coil(
                address=address,
                value=state,
                device_id=UNIT_ID
            )

            if not result.isError():
                logger.debug(f"ADAM-6060 DO{channel}={state}")
                return True
            else:
                logger.error(f"ADAM-6060 write error DO{channel}: {result}")
                return False

        except Exception as e:
            logger.error(f"ADAM-6060 write exception DO{channel}: {e}")
            self.disconnect()
            return False

    def write_multiple_outputs(self, states: dict) -> bool:
        """
        Write multiple digital outputs

        Args:
            states: Dict of {channel: state} e.g. {0: True, 1: False}

        Returns:
            bool: True if all successful
        """
        success = True
        for channel, state in states.items():
            if not self.write_digital_output(channel, state):
                success = False
        return success

    def test_connection(self) -> bool:
        """
        Test if module is reachable

        Returns:
            bool: True if module responds
        """
        try:
            client = ModbusTcpClient(
                host=self.ip,
                port=self.port,
                timeout=2
            )

            if client.connect():
                # Try to read one input
                result = client.read_discrete_inputs(
                    address=DI_ADDRESS,
                    count=1,
                    device_id=UNIT_ID
                )
                client.close()
                return not result.isError()
            return False

        except Exception as e:
            logger.error(f"ADAM-6060 test failed: {e}")
            return False