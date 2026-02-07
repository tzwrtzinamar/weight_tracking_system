"""
Print cache - stores last printed receipt for reprinting
Thread-safe caching with singleton pattern
"""
import logging
import threading
from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CachedReceipt:
    """Cached receipt data"""
    body_lines: List[str]
    timestamp: datetime
    receipt_type: str  # 'first', 'second', 'vkt', 'cv', 'ad_hoc'


class PrintCache:
    """
    Thread-safe cache for last printed receipt
    Singleton pattern - use get_cache() to access
    """

    def __init__(self):
        self._cached: Optional[CachedReceipt] = None
        self._lock = threading.Lock()

    def cache(self, body_lines: List[str], receipt_type: str = 'unknown'):
        """
        Cache receipt for reprinting

        Args:
            body_lines: Receipt body lines (without header)
            receipt_type: Type of receipt for logging
        """
        with self._lock:
            self._cached = CachedReceipt(
                body_lines=body_lines.copy(),  # Copy to prevent modification
                timestamp=datetime.now(),
                receipt_type=receipt_type
            )
            logger.info(f"Cached receipt: Type={receipt_type}")

    def get_cached(self) -> Optional[CachedReceipt]:
        """
        Get cached receipt

        Returns:
            CachedReceipt or None if nothing cached
        """
        with self._lock:
            return self._cached

    def has_cached(self) -> bool:
        """Check if there's a cached receipt"""
        with self._lock:
            return self._cached is not None

    def clear(self):
        """Clear cached receipt"""
        with self._lock:
            self._cached = None
            logger.info("Print cache cleared")


# Singleton instance
_print_cache: Optional[PrintCache] = None


def get_cache() -> PrintCache:
    """
    Get print cache singleton

    Returns:
        PrintCache: Singleton cache instance
    """
    global _print_cache
    if _print_cache is None:
        _print_cache = PrintCache()
    return _print_cache