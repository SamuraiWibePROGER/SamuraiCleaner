"""
Движок для корзины Windows и файла гибернации.
"""
import os
from pathlib import Path

from utils.helpers import run_hidden
from utils.system import empty_recycle_bin


def get_recycle_size() -> int:
    rb = Path(r"C:\$Recycle.Bin")
    if not rb.exists():
        return 0
    total = 0
    try:
        for root, dirs, files in os.walk(str(rb)):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                except Exception:
                    pass
    except Exception:
        pass
    return total


def get_hiber_size() -> int:
    hp = Path(os.environ.get("SystemDrive", "C:") + r"\hiberfil.sys")
    try:
        return hp.stat().st_size if hp.exists() else 0
    except Exception:
        return 0


def clean_recycle_bin(dry_run: bool = False) -> tuple:
    size = get_recycle_size()
    if dry_run:
        return 0, size, 0
    ok = empty_recycle_bin()
    return (1, size, 0) if ok else (0, 0, 1)


def clean_hibernation(dry_run: bool = False) -> tuple:
    size = get_hiber_size()
    if dry_run:
        return 0, size, 0
    res = run_hidden(["powercfg", "-h", "off"], 30)
    ok = res is not None and getattr(res, "returncode", 1) == 0
    return (0, size, 0) if ok else (0, 0, 1)