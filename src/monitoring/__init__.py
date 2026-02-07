"""
Monitoring module - photocell and button monitoring
"""
from src.monitoring.photocell_monitor import (
    PhotocellMonitor,
    get_monitor,
    start_monitoring,
    stop_monitoring,
    set_lights_safe,
    check_position
)

from src.monitoring.scale_monitor import (
    ScaleMonitor,
    get_scale_monitor,
    start_scale_monitoring,
    stop_scale_monitoring

)

__all__ = [
    'PhotocellMonitor',
    'get_monitor',
    'start_monitoring',
    'stop_monitoring',
    'set_lights_safe',
    'check_position',
    'get_scale_monitor',
    'start_scale_monitoring',
    'stop_scale_monitoring'
]