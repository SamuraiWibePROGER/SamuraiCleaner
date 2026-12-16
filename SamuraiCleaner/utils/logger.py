"""
Логирование SamuraiCleaner: latest.log с ротацией (5 МБ) и crash_report.log.
"""
import sys
import threading
import time
import traceback

from utils.paths import (
    CRASH_LOG_FILE,
    LATEST_LOG_FILE,
    LOGS_ARCHIVE_DIR,
    ensure_dirs,
)
from version import get_watermark_line

MAX_LOG_BYTES = 5 * 1024 * 1024


def _rotate_if_needed() -> None:
    try:
        if LATEST_LOG_FILE.exists() and LATEST_LOG_FILE.stat().st_size >= MAX_LOG_BYTES:
            ensure_dirs()
            ts = time.strftime("%Y%m%d_%H%M%S")
            archive = LOGS_ARCHIVE_DIR / f"latest_{ts}.log"
            LATEST_LOG_FILE.replace(archive)
    except Exception:
        pass


def log_line(text: str) -> None:
    try:
        ensure_dirs()
        _rotate_if_needed()
        with open(LATEST_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {text}\n")
    except Exception:
        pass


def log_startup() -> None:
    log_line(f"=== START {get_watermark_line()} ===")


def log_crash(exc_type, exc_value, exc_tb) -> None:
    try:
        ensure_dirs()
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        with open(CRASH_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n[{ts}] {get_watermark_line()}\n{tb}\n")
        log_line(f"CRASH: {exc_type.__name__}: {exc_value}")
    except Exception:
        pass


def install_exception_hooks() -> None:
    """Глобальные обработчики необработанных исключений."""

    def _sys_hook(exc_type, exc_value, exc_tb):
        log_crash(exc_type, exc_value, exc_tb)

    def _thread_hook(args):
        log_crash(args.exc_type, args.exc_value, args.exc_traceback)

    sys.excepthook = _sys_hook
    if hasattr(threading, "excepthook"):
        threading.excepthook = _thread_hook