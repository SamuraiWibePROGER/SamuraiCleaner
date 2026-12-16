"""
Все пути проекта SamuraiCleaner (config, logs, history, localization, assets).
Поддержка как обычного запуска из .py, так и собранного PyInstaller .exe.
"""
import os
import sys
from pathlib import Path

from version import APP_NAME

# Режим PyInstaller (--onefile распаковывает во временную папку _MEIPASS)
FROZEN = getattr(sys, "frozen", False)

# Папка с ресурсами (assets, localization): для exe — _MEIPASS, для .py — корень проекта
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))

# Папка с данными пользователя (%APPDATA%\SamuraiCleaner)
CONFIG_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / APP_NAME
DATA_DIR = CONFIG_DIR / "data"
LOGS_DIR = CONFIG_DIR / "logs"
LOGS_ARCHIVE_DIR = LOGS_DIR / "archive"

CONFIG_FILE = DATA_DIR / "config.json"
HISTORY_FILE = DATA_DIR / "history.json"
LATEST_LOG_FILE = LOGS_DIR / "latest.log"
CRASH_LOG_FILE = LOGS_DIR / "crash_report.log"

ASSETS_DIR = BASE_DIR / "assets"
LOCALIZATION_DIR = BASE_DIR / "localization"


def ensure_dirs() -> None:
    """Создаёт все рабочие папки, если их нет."""
    for d in (DATA_DIR, LOGS_DIR, LOGS_ARCHIVE_DIR):
        d.mkdir(parents=True, exist_ok=True)


def resource_path(rel: str) -> Path:
    """Возвращает путь к ресурсу (assets/logo.png и т.п.) в .py или .exe."""
    return BASE_DIR / rel