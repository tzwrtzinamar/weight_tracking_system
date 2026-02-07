"""
Path utilities for assets
Works for both development and PyInstaller .exe
"""
import sys
from pathlib import Path


def get_base_dir() -> Path:
    """Get base directory - works for both dev and PyInstaller"""
    if getattr(sys, 'frozen', False):
        # Running as .exe - use the executable's directory
        return Path(sys.executable).parent
    else:
        # Running as script
        return Path(__file__).parent.parent.parent


def get_assets_dir() -> Path:
    """Get assets directory"""
    if getattr(sys, 'frozen', False):
        # PyInstaller extracts to _MEIPASS temp folder
        return Path(sys._MEIPASS) / "assets"
    else:
        return get_base_dir() / "assets"


ASSETS_DIR = get_assets_dir()
ICONS_DIR = ASSETS_DIR / "images"


def get_icon(name: str) -> str:
    """Get icon path by name"""
    return str(ICONS_DIR / name)