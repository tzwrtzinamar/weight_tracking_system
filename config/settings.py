"""
Application settings and configuration
Loads from config.json (for PyInstaller .exe) → then .env → then defaults
"""
import os
import sys
import json
import logging
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load .env file (for development)
load_dotenv()


# =============================================================================
# BASE PATHS
# =============================================================================

def get_base_dir() -> Path:
    """
    Get base directory - works for both development and PyInstaller .exe
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled .exe
        return Path(sys.executable).parent
    else:
        # Running as script
        return Path(__file__).resolve().parent.parent


def load_config_json() -> dict:
    """
    Load configuration from config.json (for production/PyInstaller)

    Returns:
        dict: Configuration values or empty dict if not found
    """
    config_file = get_base_dir() / 'config.json'

    if config_file.exists():
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                logger.info(f"Loaded config from {config_file}")
                return config
        except Exception as e:
            logger.warning(f"Error loading config.json: {e}")
            return {}
    return {}


def get_setting(key: str, default=None, cast_type=str):
    """
    Get setting value with priority:
    1. config.json
    2. Environment variable
    3. Default value

    Args:
        key: Setting name
        default: Default value if not found
        cast_type: Type to cast the value to (str, int, float, bool)

    Returns:
        Setting value cast to specified type
    """
    # Try config.json first
    value = _config_json.get(key)

    # Then try environment variable
    if value is None:
        value = os.environ.get(key)

    # Use default if still not found
    if value is None:
        return default

    # Cast to appropriate type
    try:
        if cast_type == bool:
            if isinstance(value, bool):
                return value
            return str(value).lower() in ('true', '1', 'yes')
        return cast_type(value)
    except (ValueError, TypeError):
        return default


# Load config.json on module import
_config_json = load_config_json()

# Base directory
BASE_DIR = get_base_dir()

# =============================================================================
# DIRECTORIES
# =============================================================================
LOGS_DIR = BASE_DIR / 'logs'
CONFIG_DIR = BASE_DIR / 'config'

# Ensure directories exist
LOGS_DIR.mkdir(exist_ok=True)
CONFIG_DIR.mkdir(exist_ok=True)

# =============================================================================
# ENVIRONMENT
# =============================================================================
DEVELOPMENT = get_setting('DEVELOPMENT', default=False, cast_type=bool)
LOG_LEVEL = get_setting('LOG_LEVEL', default='DEBUG' if DEVELOPMENT else 'INFO')
LOG_RETENTION_DAYS = get_setting('LOG_RETENTION_DAYS', default=30, cast_type=int)

# =============================================================================
# DATABASE CONNECTION
# =============================================================================
DB_SERVER = get_setting('DB_SERVER', default='localhost')
DB_NAME = get_setting('DB_NAME', default='WeightDB')
DB_AUTH_METHOD = get_setting('DB_AUTH_METHOD', default='windows').lower()  # 'windows' or 'sql'
DB_USER = get_setting('DB_USER', default='')
DB_PASSWORD = get_setting('DB_PASSWORD', default='')

# =============================================================================
# DATABASE TABLES
# =============================================================================
TABLE_EVENTS = get_setting('TABLE_EVENTS', default='dbo.tblEvents')
TABLE_EMPLOYEES = get_setting('TABLE_EMPLOYEES', default='dbo.tblEmployees')
TABLE_WEIGHT_RECORDS = get_setting('TABLE_WEIGHT_RECORDS', default='dbo.tblWeightRecords')
TABLE_ORPHAN_BUCKETS = get_setting('TABLE_ORPHAN_BUCKETS', default='dbo.tblOrphanBuckets')

# =============================================================================
# DATABASE COLUMNS - Events
# =============================================================================
PRIMARY_KEY_EVENTS = get_setting('PRIMARY_KEY_EVENTS', default='IdAutoEvents')
EMPLOYEE_ID_IN_EVENTS = get_setting('EMPLOYEE_ID_IN_EVENTS', default='IdEmpNum')

# =============================================================================
# DATABASE COLUMNS - Employees
# =============================================================================
PRIMARY_KEY_EMPLOYEES = get_setting('PRIMARY_KEY_EMPLOYEES', default='iEmployeeNum')

# =============================================================================
# CHANGE DETECTOR
# =============================================================================
POLL_INTERVAL = get_setting('POLL_INTERVAL', default=2, cast_type=int)

# =============================================================================
# SCALE / WEIGHING MACHINE (Serial Connection)
# =============================================================================
SERIAL_PORT = get_setting('SERIAL_PORT', default='COM4')
SERIAL_BAUDRATE = get_setting('SERIAL_BAUDRATE', default=9600, cast_type=int)
SERIAL_BYTESIZE = get_setting('SERIAL_BYTESIZE', default=8, cast_type=int)
SERIAL_PARITY = get_setting('SERIAL_PARITY', default='N')
SERIAL_STOPBITS = get_setting('SERIAL_STOPBITS', default=1, cast_type=float)
SERIAL_TIMEOUT = get_setting('SERIAL_TIMEOUT', default=1.5, cast_type=float)

# Reconnection settings
SERIAL_RECONNECT_ENABLED = get_setting('SERIAL_RECONNECT_ENABLED', default=True, cast_type=bool)
SERIAL_RETRY_INTERVAL = get_setting('SERIAL_RETRY_INTERVAL', default=5, cast_type=int)
SERIAL_MAX_RETRIES = get_setting('SERIAL_MAX_RETRIES', default=0, cast_type=int)  # 0 = infinite

# Scale reading
SCALE_MAX_ATTEMPTS = get_setting('SCALE_MAX_ATTEMPTS', default=50, cast_type=int)
SCALE_POLL_INTERVAL = get_setting('SCALE_POLL_INTERVAL', default=0.2, cast_type=float)

# =============================================================================
# THERMAL PRINTER (Primary)
# =============================================================================
PRINTER_IP = get_setting('PRINTER_IP', default='192.168.1.43')
PRINTER_PORT = get_setting('PRINTER_PORT', default=5300, cast_type=int)
PRINTER_TIMEOUT = get_setting('PRINTER_TIMEOUT', default=5, cast_type=int)

# Print strategy: 'failover' (try primary, then secondary) or 'all' (print to both)
PRINT_STRATEGY = get_setting('PRINT_STRATEGY', default='failover')

# =============================================================================
# EPSON PRINTER (Dot-matrix)
# =============================================================================
EPSON_VENDOR_ID = get_setting('EPSON_VENDOR_ID', default='0x04b8')  # Epson
EPSON_PRODUCT_ID = get_setting('EPSON_PRODUCT_ID', default='0x0046')  # LX-350
EPSON_PRINTER_NAME = get_setting('EPSON_PRINTER_NAME', default='')  # Empty = auto-detect

# =============================================================================
# ADAM-6060 (I/O Module)
# =============================================================================
ADAM_IP = get_setting('ADAM_IP', default='192.168.1.97')
ADAM_PORT = get_setting('ADAM_PORT', default=502, cast_type=int)

# =============================================================================
# PHOTOCELL / MONITORING
# =============================================================================
PHOTOCELL_POLL_INTERVAL = get_setting('PHOTOCELL_POLL_INTERVAL', default=0.2, cast_type=float)
ADAM_MAX_FAILURES = get_setting('ADAM_MAX_FAILURES', default=10, cast_type=int)
VEHICLE_CHANGE_WEIGHT_THRESHOLD = get_setting('VEHICLE_CHANGE_WEIGHT_THRESHOLD', default=500, cast_type=int)

# =============================================================================
# BUTTON CONFIGURATION
# =============================================================================
BUTTON_DEBOUNCE_SECONDS = get_setting('BUTTON_DEBOUNCE_SECONDS', default=3, cast_type=int)

# =============================================================================
# LIGHTS
# =============================================================================
LIGHTS_ON_DURATION = get_setting('LIGHTS_ON_DURATION', default=1, cast_type=int)

# =============================================================================
# VALIDATION
# =============================================================================

def validate_settings():
    """Validate that all required settings are present"""
    errors = []

    # Database validation
    if not DB_SERVER:
        errors.append("DB_SERVER is required")

    if not DB_NAME:
        errors.append("DB_NAME is required")

    if DB_AUTH_METHOD not in ['windows', 'sql']:
        errors.append(f"DB_AUTH_METHOD must be 'windows' or 'sql', got: {DB_AUTH_METHOD}")

    if DB_AUTH_METHOD == 'sql':
        if not DB_USER:
            errors.append("DB_USER is required for SQL authentication")
        if not DB_PASSWORD:
            errors.append("DB_PASSWORD is required for SQL authentication")

    # Hardware validation
    if not PRINTER_IP:
        errors.append("PRINTER_IP is required")

    if not ADAM_IP:
        errors.append("ADAM_IP is required")

    if not SERIAL_PORT:
        errors.append("SERIAL_PORT is required")

    # Report errors
    if errors:
        for error in errors:
            logger.error(f"Config error: {error}")
        raise ValueError(f"Configuration errors: {', '.join(errors)}")

    logger.info("Settings validated successfully")


# =============================================================================
# DEBUG: Print current settings
# =============================================================================

def print_settings():
    """Print all current settings (for debugging)"""
    print("=" * 60)
    print("Current Settings")
    print("=" * 60)

    print("\n[Paths]")
    print(f"  BASE_DIR: {BASE_DIR}")
    print(f"  LOGS_DIR: {LOGS_DIR}")
    print(f"  CONFIG_DIR: {CONFIG_DIR}")

    print("\n[Environment]")
    print(f"  DEVELOPMENT: {DEVELOPMENT}")
    print(f"  LOG_LEVEL: {LOG_LEVEL}")
    print(f"  LOG_RETENTION_DAYS: {LOG_RETENTION_DAYS}")

    print("\n[Database]")
    print(f"  DB_SERVER: {DB_SERVER}")
    print(f"  DB_NAME: {DB_NAME}")
    print(f"  DB_AUTH_METHOD: {DB_AUTH_METHOD}")
    if DB_AUTH_METHOD == 'sql':
        print(f"  DB_USER: {DB_USER}")
        print(f"  DB_PASSWORD: {'*' * len(DB_PASSWORD) if DB_PASSWORD else 'NOT SET'}")

    print("\n[Tables]")
    print(f"  TABLE_EVENTS: {TABLE_EVENTS}")
    print(f"  TABLE_EMPLOYEES: {TABLE_EMPLOYEES}")
    print(f"  TABLE_WEIGHT_RECORDS: {TABLE_WEIGHT_RECORDS}")
    print(f"  TABLE_ORPHAN_BUCKETS: {TABLE_ORPHAN_BUCKETS}")

    print("\n[Scale - Serial]")
    print(f"  SERIAL_PORT: {SERIAL_PORT}")
    print(f"  SERIAL_BAUDRATE: {SERIAL_BAUDRATE}")
    print(f"  SERIAL_BYTESIZE: {SERIAL_BYTESIZE}")
    print(f"  SERIAL_PARITY: {SERIAL_PARITY}")
    print(f"  SERIAL_STOPBITS: {SERIAL_STOPBITS}")
    print(f"  SERIAL_TIMEOUT: {SERIAL_TIMEOUT}s")
    print(f"  SERIAL_RECONNECT_ENABLED: {SERIAL_RECONNECT_ENABLED}")
    print(f"  SERIAL_RETRY_INTERVAL: {SERIAL_RETRY_INTERVAL}s")
    print(f"  SERIAL_MAX_RETRIES: {SERIAL_MAX_RETRIES}")
    print(f"  SCALE_MAX_ATTEMPTS: {SCALE_MAX_ATTEMPTS}")
    print(f"  SCALE_POLL_INTERVAL: {SCALE_POLL_INTERVAL}s")

    print("\n[Thermal Printer]")
    print(f"  PRINTER_IP: {PRINTER_IP}")
    print(f"  PRINTER_PORT: {PRINTER_PORT}")
    print(f"  PRINTER_TIMEOUT: {PRINTER_TIMEOUT}")
    print(f"  PRINT_STRATEGY: {PRINT_STRATEGY}")

    print("\n[Epson Printer]")
    print(f"  EPSON_VENDOR_ID: {EPSON_VENDOR_ID}")
    print(f"  EPSON_PRODUCT_ID: {EPSON_PRODUCT_ID}")
    print(f"  EPSON_PRINTER_NAME: {EPSON_PRINTER_NAME or '(auto-detect)'}")

    print("\n[ADAM-6060]")
    print(f"  ADAM_IP: {ADAM_IP}")
    print(f"  ADAM_PORT: {ADAM_PORT}")

    print("\n[Monitoring]")
    print(f"  PHOTOCELL_POLL_INTERVAL: {PHOTOCELL_POLL_INTERVAL}s")
    print(f"  ADAM_MAX_FAILURES: {ADAM_MAX_FAILURES}")
    print(f"  VEHICLE_CHANGE_WEIGHT_THRESHOLD: {VEHICLE_CHANGE_WEIGHT_THRESHOLD}kg")
    print(f"  BUTTON_DEBOUNCE_SECONDS: {BUTTON_DEBOUNCE_SECONDS}s")
    print(f"  LIGHTS_ON_DURATION: {LIGHTS_ON_DURATION}s")
    print(f"  POLL_INTERVAL: {POLL_INTERVAL}s")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    print_settings()
    print("\nValidating settings...")
    try:
        validate_settings()
        print("✓ All settings validated successfully")
    except ValueError as e:
        print(f"✗ Validation failed: {e}")