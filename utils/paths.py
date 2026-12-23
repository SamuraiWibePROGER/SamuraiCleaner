"""
Path helpers for Samurai PC Guardian.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from version import APP_SHORT

FROZEN = getattr(sys, "frozen", False)
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))

CONFIG_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / APP_SHORT
DATA_DIR = CONFIG_DIR / "data"
LOGS_DIR = CONFIG_DIR / "logs"
LOGS_ARCHIVE_DIR = LOGS_DIR / "archive"
THEMES_USER_DIR = CONFIG_DIR / "themes"
WALLPAPERS_USER_DIR = CONFIG_DIR / "wallpapers"

CONFIG_FILE = DATA_DIR / "config.json"
HISTORY_FILE = DATA_DIR / "history.json"
LATEST_LOG_FILE = LOGS_DIR / "latest.log"
CRASH_LOG_FILE = LOGS_DIR / "crash_report.log"

ASSETS_DIR = BASE_DIR / "assets"
LOCALIZATION_DIR = BASE_DIR / "localization"
THEMES_DIR = BASE_DIR / "themes"
WALLPAPERS_DIR = BASE_DIR / "wallpapers"


def ensure_dirs() -> None:
    for d in (
        DATA_DIR,
        LOGS_DIR,
        LOGS_ARCHIVE_DIR,
        THEMES_USER_DIR,
        WALLPAPERS_USER_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


def resource_path(rel: str) -> Path:
    return BASE_DIR / rel


def user_theme_path(name: str) -> Path:
    return THEMES_USER_DIR / name
