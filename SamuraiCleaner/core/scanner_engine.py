"""
Список категорий мусора и функции их сканирования.
Никакого антивируса/майнер-детектора — только очистка.
"""
import os

from core.recycle_engine import get_hiber_size, get_recycle_size
from ui.theme import AMBER, GREEN
from utils.system import scan_folder


def build_categories() -> list:
    local = os.environ.get("LOCALAPPDATA", "")
    temp = os.environ.get("TEMP", "")
    windir = os.environ.get("WINDIR", r"C:\Windows")
    progdata = os.environ.get("ProgramData", r"C:\ProgramData")
    user = os.environ.get("USERPROFILE", "")
    return [
        {"id": "user_temp", "name_key": "cat_user_temp",
         "desc_key": "cat_user_temp_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "folder", "paths": [temp] if temp else []},

        {"id": "sys_temp", "name_key": "cat_sys_temp",
         "desc_key": "cat_sys_temp_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "folder", "paths": [os.path.join(windir, "Temp")]},

        {"id": "win_update", "name_key": "cat_win_update",
         "desc_key": "cat_win_update_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "folder",
         "paths": [os.path.join(windir, "SoftwareDistribution", "Download")]},

        {"id": "delivery", "name_key": "cat_delivery",
         "desc_key": "cat_delivery_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "folder",
         "paths": [os.path.join(
             windir,
             r"ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache"
         )]},

        {"id": "dumps", "name_key": "cat_dumps",
         "desc_key": "cat_dumps_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "folder",
         "paths": [
             os.path.join(windir, "Minidump"),
             os.path.join(windir, "MEMORY.DMP"),
             os.path.join(progdata, r"Microsoft\Windows\WER\ReportArchive"),
             os.path.join(progdata, r"Microsoft\Windows\WER\ReportQueue"),
             os.path.join(local, "CrashDumps"),
         ]},

        {"id": "prefetch", "name_key": "cat_prefetch",
         "desc_key": "cat_prefetch_desc",
         "risk": "safe", "color": GREEN, "enabled": False,
         "type": "folder",
         "paths": [os.path.join(windir, "Prefetch")]},

        {"id": "recent", "name_key": "cat_recent",
         "desc_key": "cat_recent_desc",
         "risk": "safe", "color": GREEN, "enabled": False,
         "type": "folder",
         "paths": [os.path.join(
             os.environ.get("APPDATA", ""),
             r"Microsoft\Windows\Recent"
         )]},

        {"id": "browsers", "name_key": "cat_browsers",
         "desc_key": "cat_browsers_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "folder",
         "paths": [
             os.path.join(local, r"Microsoft\Edge\User Data\Default\Cache"),
             os.path.join(local, r"Microsoft\Edge\User Data\Default\Code Cache"),
             os.path.join(local, r"Google\Chrome\User Data\Default\Cache"),
             os.path.join(local, r"Google\Chrome\User Data\Default\Code Cache"),
             os.path.join(local, r"BraveSoftware\Brave-Browser\User Data\Default\Cache"),
             os.path.join(local, r"Vivaldi\User Data\Default\Cache"),
             os.path.join(local, r"Yandex\YandexBrowser\User Data\Default\Cache"),
             os.path.join(local, r"Opera Software\Opera Stable\Cache"),
         ]},

        {"id": "firefox", "name_key": "cat_firefox",
         "desc_key": "cat_firefox_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "firefox_profiles"},

        {"id": "apps", "name_key": "cat_apps",
         "desc_key": "cat_apps_desc",
         "risk": "safe", "color": GREEN, "enabled": True,
         "type": "folder",
         "paths": [
             os.path.join(local, r"Discord\Cache"),
             os.path.join(local, r"Discord\Code Cache"),
             os.path.join(local, r"Discord\GPUCache"),
             os.path.join(local, r"Spotify\Storage"),
             os.path.join(local, r"Steam\htmlcache"),
             os.path.join(local, r"EpicGamesLauncher\Saved\webcache"),
             os.path.join(local, r"Battle.net\Cache"),
             os.path.join(local, r"npm-cache"),
             os.path.join(local, r"pip\Cache"),
         ]},

        {"id": "shaders", "name_key": "cat_shaders",
         "desc_key": "cat_shaders_desc",
         "risk": "optional", "color": AMBER, "enabled": False,
         "type": "folder",
         "paths": [
             os.path.join(local, r"NVIDIA\DXCache"),
             os.path.join(local, r"NVIDIA\GLCache"),
             os.path.join(local, r"AMD\DxCache"),
             os.path.join(local, r"Intel\ShaderCache"),
             os.path.join(local, r"D3DSCache"),
         ]},

        {"id": "recycle", "name_key": "cat_recycle",
         "desc_key": "cat_recycle_desc",
         "risk": "safe", "color": GREEN, "enabled": False,
         "type": "recycle"},

        {"id": "downloads_old", "name_key": "cat_downloads_old",
         "desc_key": "cat_downloads_old_desc",
         "risk": "optional", "color": AMBER, "enabled": False,
         "type": "folder",
         "paths": [os.path.join(user, "Downloads")], "min_age": 30},

        {"id": "win_old", "name_key": "cat_win_old",
         "desc_key": "cat_win_old_desc",
         "risk": "optional", "color": AMBER, "enabled": False,
         "type": "folder",
         "paths": [r"C:\Windows.old", r"C:\$WINDOWS.~BT", r"C:\$WINDOWS.~WS"]},

        {"id": "hiber", "name_key": "cat_hiber",
         "desc_key": "cat_hiber_desc",
         "risk": "optional", "color": AMBER, "enabled": False,
         "type": "hiber"},
    ]


def _firefox_cache_dirs() -> list:
    """Только кэш-папки профилей Firefox, без bookmarks/passwords."""
    base = os.path.join(
        os.environ.get("LOCALAPPDATA", ""),
        r"Mozilla\Firefox\Profiles"
    )
    if not os.path.isdir(base):
        return []
    res = []
    try:
        for prof in os.listdir(base):
            pdir = os.path.join(base, prof)
            if os.path.isdir(pdir):
                for sub in ("cache2", "startupCache", "shader-cache"):
                    sp = os.path.join(pdir, sub)
                    if os.path.isdir(sp):
                        res.append(sp)
    except Exception:
        pass
    return res


def scan_category(cat: dict, exclusions=None, default_min_age: int = 0, stop_event=None):
    t = cat["type"]
    if t == "recycle":
        return get_recycle_size(), 1
    if t == "hiber":
        return get_hiber_size(), 1
    if t == "firefox_profiles":
        dirs = _firefox_cache_dirs()
        total_s = total_f = 0
        for d in dirs:
            if stop_event and stop_event.is_set():
                break
            s, f = scan_folder(d, exclusions, 0, stop_event)
            total_s += s
            total_f += f
        return total_s, total_f
    min_age = cat.get("min_age", default_min_age)
    total_s = total_f = 0
    for p in cat.get("paths", []):
        if stop_event and stop_event.is_set():
            break
        s, f = scan_folder(p, exclusions, min_age, stop_event)
        total_s += s
        total_f += f
    return total_s, total_f