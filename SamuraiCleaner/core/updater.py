"""
Обновления SamuraiCleaner: проверка latest.json на GitHub, скачивание, установка, откат.
Никаких .bat — всё через Python (subprocess/zipfile/shutil).
"""
import json
import os
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from utils.paths import BASE_DIR, CONFIG_DIR
from version import APP_NAME, BUILD, UPDATE_MANIFEST_URL, VERSION

UPDATE_DIR = CONFIG_DIR / "update"
BACKUP_DIR = CONFIG_DIR / "backup"


def _fetch_json(url: str, timeout: int = 10) -> dict:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{APP_NAME}/{VERSION}"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="ignore"))
    except Exception:
        return {}


def check_update() -> dict:
    data = _fetch_json(UPDATE_MANIFEST_URL)
    latest = str(data.get("version", ""))
    if not latest:
        return {"available": False, "error": "manifest_unavailable"}
    available = latest != VERSION
    return {
        "available": available,
        "latest": latest,
        "current": VERSION,
        "build": BUILD,
        "url": data.get("url", ""),
        "notes": data.get("notes", ""),
        "sha256": data.get("sha256", ""),
        "error": "",
    }


def download_update(url: str, progress_cb=None) -> Path:
    if not url:
        raise ValueError("empty update url")
    UPDATE_DIR.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix="sc_update_", suffix=".zip", dir=str(UPDATE_DIR))
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{APP_NAME}/{VERSION}"})
        with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
            total = int(r.headers.get("Content-Length", "0") or 0)
            done = 0
            while True:
                chunk = r.read(65536)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if progress_cb and total:
                    progress_cb(min(1.0, done / total))
        return tmp
    except Exception:
        try:
            tmp.unlink(missing_ok=True)
        except Exception:
            pass
        raise


def _backup_current() -> None:
    try:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        target = BACKUP_DIR / "last_backup"
        if target.exists():
            shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(BASE_DIR, target, ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", "build", "dist", ".git"
        ))
    except Exception:
        pass


def install_update(zip_path: Path) -> bool:
    try:
        _backup_current()
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(BASE_DIR)
        return True
    except Exception:
        return False


def rollback_update() -> bool:
    try:
        target = BACKUP_DIR / "last_backup"
        if not target.exists():
            return False
        for item in target.iterdir():
            dst = BASE_DIR / item.name
            if item.is_dir():
                if dst.exists():
                    shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(item, dst)
            else:
                shutil.copy2(item, dst)
        return True
    except Exception:
        return False