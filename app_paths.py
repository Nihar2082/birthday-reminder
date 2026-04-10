"""Helpers for locating writable app data paths for source and packaged builds."""
from __future__ import annotations

import os
import sys
from pathlib import Path

APP_DIR_NAME = "Birthday Reminder"


def get_base_dir() -> Path:
    """Return a writable directory for app data.

    - Source run: project folder
    - Frozen Windows build: %APPDATA%\\Birthday Reminder
    - Frozen macOS: ~/Library/Application Support/Birthday Reminder
    - Frozen Linux: ~/.local/share/Birthday Reminder
    """
    if getattr(sys, "frozen", False):
        if sys.platform.startswith("win"):
            base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        elif sys.platform == "darwin":
            base = Path.home() / "Library" / "Application Support"
        else:
            base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        app_dir = base / APP_DIR_NAME
        app_dir.mkdir(parents=True, exist_ok=True)
        return app_dir

    return Path(__file__).resolve().parent


def get_db_path() -> Path:
    return get_base_dir() / "birthdays.db"


def get_icon_path() -> Path:
    return Path(__file__).resolve().parent / "assets" / "birthday.ico"
