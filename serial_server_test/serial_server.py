"""
Serial Port Server - Production Version
Owns the serial port and serves weight data to multiple clients via TCP
Features: Logging, Auto-reconnect, Error Recovery, Configuration File, Health Checks
"""

import serial
import socket
import threading
import time
import json
import logging
import configparser
from datetime import datetime
from pathlib import Path

# Configuration file path
CONFIG_FILE = Path(__file__).parent / 'server_config.ini'
LOG_FILE = Path(__file__).parent / 'server.log'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Config:
    """Configuration manager"""

    def __init__(self):
        self.config = configparser.ConfigParser()
        self.load_config()

    def load_config(self):
        """Load configuration from file or create default"""
        if CONFIG_FILE.exists():
            try:
                self.config.read(CONFIG_FILE)
                logger.info(f"Configuration loaded from {CONFIG_FILE}")
            except Exception as e:
                logger.error(f"Error loading config: {e}")
                self.create_default_config()
        else:
            logger.info("No configuration file found, creating default")
            self.create_default_config()

    def create_default_config(self):
        """Create default configuration file"""
        self.config['SERIAL'] = {
            'port': 'COM3',
            'baudrate': '9600',
            'bytesize': '8',
            'parity': 'N',
            'stopbits': '1',
            'timeout': '1.5'
        }

        self.config['TCP'] = {
            'host': 'localhost',
            'port': '5000'
        }

        self.config['RECONNECT'] = {
            'enabled': 'true',
            'retry_interval': '5',
            'max_retries': '0'  # 0 = infinite
        }

        self.config['LOGGING'] = {
            'level': 'INFO',
            'max_file_size': '10485760',  # 10MB
        }

        try:
            with open(CONFIG_FILE, 'w') as f:
                self.config.write(f)
            logger.info(f"Default configuration created at {CONFIG_FILE}")
        except Exception as e:
            logger.error(f"Error creating config file: {e}")

    def get(self, section, key, fallback=None):
        """Get configuration value"""
        try:
            return self.config.get(section, key)
        except:
            return fallback

    def getint(self, section, key, fallback=0):
        """Get integer configuration value"""
        try:
            return self.config.getint(section, key)
        except:
            return fallback

    def getfloat(self, section, key, fallback=0.0):
        """Get float configuration value"""
        try:
            return self.config.getfloat(section, key)
        except:
            return fallback

    def getboolean(self, section, key, fallback=False):
        """Get boolean configuration value"""
        try:
            return self.config.getboolean(section, key)
        except:
            return fallback


class SerialPortServer:
    """Main server class"""

    def __init__(self, config):
        self.config = config

        # Serial port settings
        self.serial_port = config.get('SERIAL', 'port', 'COM3')
        self.serial_baudrate = config.getint('SERIAL', 'baudrate', 9600)
        self.serial_bytesize = config.getint('SERIAL', 'bytesize', 8)

        parity_map = {'N': serial.PARITY_NONE, 'E': serial.PARITY_EVEN, 'O': serial.PARITY_ODD}
        self.serial_parity = parity_map.get(config.get('SERIAL', 'parity', 'N'), serial.PARITY_NONE)

        self.serial_stopbits = config.getfloat('SERIAL', 'stopbits', 1)
        self.serial_timeout = config.getfloat('SERIAL', 'timeout', 1.5)

        # TCP settings
        self.tcp_host = config.get('TCP', 'host', 'localhost')
        self.tcp_port = config.getint('TCP', 'port', 5000)

        # Reconnect settings
        self.reconnect_enabled = config.getboolean('RECONNECT', 'enabled', True)
        self.retry_interval = config.getint('RECONNECT', 'retry_interval', 5)
        self.max_retries = config.getint('RECONNECT', 'max_retries', 0)

        # State
        self.latest_weight_data = ""
        self.weight_lock = threading.Lock()
        self.clients = []
        self.clients_lock = threading.Lock()
        self.running = False
        self.serial_connection = None
        self.serial_connected = False
        self.last_data_time = None

        # Threads
        self.serial_thread = None
        self.tcp_thread = None
        self.broadcast_thread = None
        self.health_thread = None

    def start(self):
        """Start the server"""
        logger.info("=" * 60)
        logger.info("Starting Serial Port Server")
        logger.info("=" * 60)
        logger.info(f"Serial: {self.serial_port} @ {self.serial_baudrate}bps")
        logger.info(f"TCP: {self.tcp_host}:{self.tcp_port}")
        logger.info(f"Reconnect: {'Enabled' if self.reconnect_enabled else 'Disabled'}")
        logger.info(f"Log file: {LOG_FILE}")
        logger.info("=" * 60)

        self.running = True

        # Start threads
        self.serial_thread = threading.Thread(target=self._serial_thread_wrapper, daemon=True)
        self.serial_thread.start()

        self.tcp_thread = threading.Thread(target=self._tcp_thread_wrapper, daemon=True)
        self.tcp_thread.start()

        self.broadcast_thread = threading.Thread(target=self._broadcast_thread_wrapper, daemon=True)
        self.broadcast_thread.start()

        self.health_thread = threading.Thread(target=self._health_check_thread, daemon=True)
        self.health_thread.start()

        logger.info("Server started successfully")

    def stop(self):
        """Stop the server"""
        logger.info("Stopping server...")
        self.running = False

        # Close all client connections
        with self.clients_lock:
            for client in self.clients[:]:
                try:
                    client.close()
                except:
                    pass
            self.clients.clear()

        # Close serial port
        if self.serial_connection:
            try:
                self.serial_connection.close()
            except:
                pass

        logger.info("Server stopped")

    def _serial_thread_wrapper(self):
        """Wrapper for serial thread with error recovery"""
        retry_count = 0

        while self.running:
            try:
                self._read_serial()
            except Exception as e:
                logger.error(f"Serial thread crashed: {e}", exc_info=True)
                self.serial_connected = False

                if not self.reconnect_enabled:
                    logger.error("Reconnect disabled, serial thread stopping")
                    break

                if self.max_retries > 0 and retry_count >= self.max_retries:
                    logger.error(f"Max retries ({self.max_retries}) reached, giving up")
                    break

                retry_count += 1
                logger.info(f"Attempting reconnect in {self.retry_interval} seconds... (attempt {retry_count})")
                time.sleep(self.retry_interval)

    def _read_serial(self):
        """Read from serial port continuously"""
        try:
            # Open serial port
            self.serial_connection = serial.Serial(
                port=self.serial_port,
                baudrate=self.serial_baudrate,
                bytesize=self.serial_bytesize,
                parity=self.serial_parity,
                stopbits=self.serial_stopbits,
                timeout=self.serial_timeout
            )

            logger.info(f"Serial port {self.serial_port} opened successfully")
            time.sleep(1)
            self.serial_connection.reset_input_buffer()
            self.serial_connected = True

            # Read loop
            consecutive_errors = 0
            max_consecutive_errors = 10

            while self.running:
                try:
                    if self.serial_connection.in_waiting > 0:
                        line = self.serial_connection.readline().decode('utf-8', errors='ignore').strip()
                        if line:
                            with self.weight_lock:
                                self.latest_weight_data = line
                                self.last_data_time = datetime.now()
                            consecutive_errors = 0  # Reset error counter

                    time.sleep(0.01)

                except serial.SerialException as e:
                    consecutive_errors += 1
                    logger.error(f"Serial read error ({consecutive_errors}/{max_consecutive_errors}): {e}")

                    if consecutive_errors >= max_consecutive_errors:
                        logger.error("Too many consecutive errors, reconnecting...")
                        raise

                    time.sleep(0.1)

                except Exception as e:
                    consecutive_errors += 1
                    logger.error(f"Unexpected error in serial read ({consecutive_errors}/{max_consecutive_errors}): {e}")

                    if consecutive_errors >= max_consecutive_errors:
                        raise

                    time.sleep(0.1)

        except serial.SerialException as e:
            logger.error(f"Failed to open serial port: {e}")
            self.serial_connected = False
            raise

        except Exception as e:
            logger.error(f"Serial thread error: {e}", exc_info=True)
            self.serial_connected = False
            raise

        finally:
            if self.serial_connection:
                try:
                    self.serial_connection.close()
                    logger.info("Serial port closed")
                except:
                    pass
            self.serial_connected = False

    def _tcp_thread_wrapper(self):
        """Wrapper for TCP thread with error recovery"""
        while self.running:
            try:
                self._accept_clients()
            except Exception as e:
                logger.error(f"TCP thread crashed: {e}", exc_info=True)
                if self.running:
                    logger.info(f"Restarting TCP server in {self.retry_interval} seconds...")
                    time.sleep(self.retry_interval)

    def _accept_clients(self):
        """Accept new client connections"""
        server = None
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((self.tcp_host, self.tcp_port))
            server.listen(10)
            logger.info(f"TCP server listening on {self.tcp_host}:{self.tcp_port}")

            while self.running:
                try:
                    server.settimeout(1.0)
                    client_socket, address = server.accept()
                    threading.Thread(
                        target=self._handle_client,
                        args=(client_socket, address),
                        daemon=True
                    ).start()
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        logger.error(f"Error accepting connection: {e}")

        finally:
            if server:
                try:
                    server.close()
                except:
                    pass

    def _handle_client(self, client_socket, address):
        """Handle a single client connection"""
        logger.info(f"Client connected: {address}")

        with self.clients_lock:
            self.clients.append(client_socket)

        try:
            while self.running:
                try:
                    client_socket.settimeout(1.0)
                    data = client_socket.recv(1024)

                    if not data:
                        break

                    request = data.decode('utf-8').strip()

                    # Handle different requests
                    if request == "GET_WEIGHT":
                        with self.weight_lock:
                            response = json.dumps({
                                "data": self.latest_weight_data,
                                "timestamp": datetime.now().isoformat()
                            })
                        client_socket.sendall(response.encode('utf-8'))

                    elif request == "GET_STATUS":
                        response = json.dumps({
                            "serial_connected": self.serial_connected,
                            "serial_port": self.serial_port,
                            "clients_connected": len(self.clients),
                            "last_data_time": self.last_data_time.isoformat() if self.last_data_time else None,
                            "timestamp": datetime.now().isoformat()
                        })
                        client_socket.sendall(response.encode('utf-8'))

                    elif request == "PING":
                        client_socket.sendall(b"PONG")

                except socket.timeout:
                    continue
                except Exception as e:
                    logger.debug(f"Client handler error: {e}")
                    break

        except Exception as e:
            logger.error(f"Client {address} error: {e}")

        finally:
            with self.clients_lock:
                if client_socket in self.clients:
                    self.clients.remove(client_socket)
            try:
                client_socket.close()
            except:
                pass
            logger.info(f"Client disconnected: {address}")

    def _broadcast_thread_wrapper(self):
        """Wrapper for broadcast thread with error recovery"""
        while self.running:
            try:
                self._broadcast_weights()
            except Exception as e:
                logger.error(f"Broadcast thread crashed: {e}", exc_info=True)
                if self.running:
                    time.sleep(1)

    def _broadcast_weights(self):
        """Broadcast weight changes to all clients"""
        last_data = None

        while self.running:
            try:
                with self.weight_lock:
                    current = self.latest_weight_data

                if current and current != last_data:
                    message = json.dumps({
                        "type": "weight_update",
                        "data": current,
                        "timestamp": datetime.now().isoformat()
                    }) + "\n"

                    with self.clients_lock:
                        dead_clients = []
                        for client in self.clients:
                            try:
                                client.sendall(message.encode('utf-8'))
                            except:
                                dead_clients.append(client)

                        # Remove dead clients
                        for client in dead_clients:
                            self.clients.remove(client)
                            try:
                                client.close()
                            except:
                                pass

                    last_data = current

                time.sleep(0.1)

            except Exception as e:
                logger.error(f"Broadcast error: {e}")
                time.sleep(1)

    def _health_check_thread(self):
        """Monitor server health"""
        while self.running:
            try:
                # Check if we're receiving data
                if self.last_data_time:
                    time_since_data = (datetime.now() - self.last_data_time).total_seconds()
                    if time_since_data > 60:  # No data for 60 seconds
                        logger.warning(f"No data received for {time_since_data:.0f} seconds")

                # Log status periodically
                logger.debug(f"Health: Serial={self.serial_connected}, Clients={len(self.clients)}")

                time.sleep(30)  # Check every 30 seconds

            except Exception as e:
                logger.error(f"Health check error: {e}")
                time.sleep(30)


def main():
    """Main entry point"""
    # Load configuration
    config = Config()

    # Create and start server
    server = SerialPortServer(config)
    server.start()

    logger.info("")
    logger.info("Server running. Press Ctrl+C to stop.")
    logger.info("")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("\nShutdown requested...")
    finally:
        server.stop()


if __name__ == '__main__':
    main()