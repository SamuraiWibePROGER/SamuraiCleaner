"""
Utility helpers.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)

if hasattr(subprocess, "STARTUPINFO"):
    _SI = subprocess.STARTUPINFO()
    _SI.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    _SI.wShowWindow = 0
else:
    _SI = None

_PS_CACHE = {}
_PS_LOCK = threading.Lock()
PS_CACHE_TTL = 45


def format_size(n) -> str:
    n = float(n or 0)
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return f"{n:.2f} {u}"
        n /= 1024.0
    return "0 B"


def format_time(ts) -> str:
    if not ts:
        return "—"
    try:
        return time.strftime("%d.%m.%Y %H:%M:%S", time.localtime(ts))
    except Exception:
        return "—"


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def relaunch_as_admin() -> bool:
    try:
        params = " ".join(f'"{a}"' for a in sys.argv)
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, params, None, 1
        )
        return True
    except Exception:
        return False


def clean_path(p) -> str:
    if not p:
        return ""
    s = str(p).strip().strip('"')
    if s.startswith("\\??\\"):
        s = s[4:]
    return s.strip()


def norm_path(p) -> str:
    s = clean_path(p)
    if not s:
        return ""
    try:
        return os.path.normcase(os.path.abspath(s))
    except Exception:
        return ""


def run_hidden(cmd, timeout=60):
    try:
        kwargs = dict(
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            creationflags=CREATE_NO_WINDOW,
            timeout=timeout,
        )
        if _SI is not None:
            kwargs["startupinfo"] = _SI
        return subprocess.run(cmd, **kwargs)
    except Exception:
        return None


def run_ps(script: str, timeout: int = 90) -> str:
    try:
        full = "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; " + script
        kwargs = dict(
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            creationflags=CREATE_NO_WINDOW,
            timeout=timeout,
        )
        if _SI is not None:
            kwargs["startupinfo"] = _SI
        res = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", full], **kwargs)
        return res.stdout.strip()
    except Exception:
        return ""


def run_ps_cached(key: str, script: str, timeout: int = 90, ttl: int = PS_CACHE_TTL) -> str:
    now = time.time()
    with _PS_LOCK:
        hit = _PS_CACHE.get(key)
        if hit and now - hit[0] < ttl:
            return hit[1]
    out = run_ps(script, timeout)
    with _PS_LOCK:
        _PS_CACHE[key] = (time.time(), out)
    return out


def clear_ps_cache() -> None:
    with _PS_LOCK:
        _PS_CACHE.clear()


def parse_json(out: str) -> list:
    if not out:
        return []
    out = out.lstrip("\ufeff").strip()
    try:
        d = json.loads(out)
        return [d] if isinstance(d, dict) else (d if isinstance(d, list) else [])
    except Exception:
        return []


def hash_first_block(path: str, size: int = 65536):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            h.update(f.read(size))
        return h.hexdigest()
    except Exception:
        return None


def sha256_file(path: str, chunk: int = 1024 * 1024, stop_event=None):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            while True:
                if stop_event and stop_event.is_set():
                    return None
                b = f.read(chunk)
                if not b:
                    break
                h.update(b)
        return h.hexdigest()
    except Exception:
        return None


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def copytree_safe(src: Path, dst: Path, ignore=None) -> None:
    if dst.exists():
        shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, ignore=ignore)
