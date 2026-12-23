"""
Persistent settings/history storage.
"""
from __future__ import annotations

import copy
import json

from utils.paths import CONFIG_FILE, HISTORY_FILE, ensure_dirs

DEFAULT_CONFIG = {
    "language": "ru",
    "theme": "guardian",
    "appearance": "dark",
    "animation_quality": "standard",
    "effects": "sakura",
    "wallpaper_mode": "static",
    "wallpaper_path": "",
    "auto_scan": False,
    "dry_run": False,
    "use_recycle_bin": False,
    "confirm_delete": True,
    "backup_before_delete": True,
    "check_updates": True,
    "show_gpu": True,
    "widget_enabled": False,
    "widget_position": "top-right",
    "widget_metrics": ["cpu", "gpu", "ram", "disk", "net", "temp"],
    "widget_alpha": 0.88,
    "widget_compact": True,
    "large_file_mb": 100,
    "map_min_mb": 30,
    "min_age_days": 0,
    "exclusions": [],
    "monitor_interval_ms": 1500,
}

def load_config() -> dict:
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    try:
        ensure_dirs()
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text("utf-8"))
            if isinstance(data, dict):
                cfg.update(data)
    except Exception:
        pass
    return cfg


def save_config(cfg: dict) -> None:
    try:
        ensure_dirs()
        CONFIG_FILE.write_text(
            json.dumps(cfg, ensure_ascii=False, indent=2),
            "utf-8",
        )
    except Exception:
        pass


def load_history() -> list:
    try:
        ensure_dirs()
        if HISTORY_FILE.exists():
            data = json.loads(HISTORY_FILE.read_text("utf-8"))
            if isinstance(data, list):
                return data
    except Exception:
        pass
    return []


def save_history(hist: list) -> None:
    try:
        ensure_dirs()
        HISTORY_FILE.write_text(
            json.dumps(hist[-500:], ensure_ascii=False, indent=2),
            "utf-8",
        )
    except Exception:
        pass
