"""
Системные операции: защита путей, сканирование, удаление, диски, утилиты Windows.
"""
import ctypes
import os
import platform
import stat
import subprocess
import time
from pathlib import Path

from utils.helpers import clean_path, norm_path, run_hidden

PROTECTED_ROOTS = [
    r"c:\windows\system32", r"c:\windows\syswow64", r"c:\windows\winsxs",
    r"c:\windows\boot", r"c:\windows\servicing", r"c:\windows",
    r"c:\program files", r"c:\program files (x86)",
    r"c:\$recycle.bin", r"c:\system volume information",
    r"c:\programdata\microsoft", r"c:\users\default",
]

ALLOWED_UNDER_PROTECTED = (
    r"c:\windows\temp",
    r"c:\windows\softwaredistribution\download",
    r"c:\windows\serviceprofiles\networkservice\appdata\local\microsoft\windows\deliveryoptimization\cache",
    r"c:\windows\minidump", r"c:\windows\memory.dmp",
    r"c:\windows\logs", r"c:\windows\prefetch",
    r"c:\programdata\microsoft\windows\wer\reportarchive",
    r"c:\programdata\microsoft\windows\wer\reportqueue",
    r"c:\programdata\microsoft\windows\wer\temp",
)

WHITELIST_ROOTS = [
    r"c:\windows\system32", r"c:\windows\syswow64", r"c:\windows\systemapps",
    r"c:\windows\explorer.exe", r"c:\program files", r"c:\program files (x86)",
    r"c:\programdata\microsoft", r"c:\programdata\battle.net",
    r"c:\programdata\faceit", r"c:\programdata\discord",
    r"c:\programdata\steam", r"c:\programdata\epic", r"c:\users\default",
]


def _is_reparse_point(entry) -> bool:
    """Symlink или Windows junction (Directory Reparse Point)."""
    try:
        if entry.is_symlink():
            return True
        st = entry.stat(follow_symlinks=False)
        attrs = getattr(st, "st_file_attributes", 0)
        return bool(attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
    except Exception:
        return True


def is_protected_path(path_str: str) -> bool:
    n = norm_path(path_str)
    if not n:
        return True
    _, rest = os.path.splitdrive(n)
    if not rest or rest in ("\\", "/"):
        return True
    for root in PROTECTED_ROOTS:
        if n == root or n.startswith(root + "\\"):
            if any(n == a or n.startswith(a + "\\") for a in ALLOWED_UNDER_PROTECTED):
                return False
            return True
    return False


def is_excluded(path_str: str, exclusions) -> bool:
    n = norm_path(path_str)
    for ex in exclusions or []:
        en = norm_path(ex)
        if en and (n == en or n.startswith(en + "\\")):
            return True
    return False


def is_whitelisted(path: str) -> bool:
    n = norm_path(path)
    return any(n == w or n.startswith(w + "\\") for w in WHITELIST_ROOTS)


def send_to_recycle_bin(path: str) -> bool:
    try:
        class SHFILEOPSTRUCTW(ctypes.Structure):
            _fields_ = [
                ("hwnd", ctypes.c_void_p), ("wFunc", ctypes.c_uint),
                ("pFrom", ctypes.c_wchar_p), ("pTo", ctypes.c_wchar_p),
                ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", ctypes.c_int),
                ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", ctypes.c_wchar_p),
            ]
        op = SHFILEOPSTRUCTW()
        op.hwnd = None
        op.wFunc = 3
        op.pFrom = os.path.abspath(path) + "\0\0"
        op.pTo = None
        op.fFlags = 0x40 | 0x10 | 0x4 | 0x400
        return ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) == 0
    except Exception:
        return False


def empty_recycle_bin() -> bool:
    res = run_hidden(
        ["powershell", "-NoProfile", "-Command",
         "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"], 30
    )
    return res is not None and getattr(res, "returncode", 1) == 0


def scan_folder(path_str: str, exclusions=None, min_age_days: int = 0, stop_event=None):
    p = Path(path_str)
    if not p.exists():
        return 0, 0
    cutoff = time.time() - min_age_days * 86400 if min_age_days > 0 else 0
    total_size = 0
    total_files = 0
    if p.is_file():
        if is_protected_path(path_str) or is_excluded(path_str, exclusions):
            return 0, 0
        try:
            st = p.stat()
            if cutoff and st.st_mtime > cutoff:
                return 0, 0
            return st.st_size, 1
        except Exception:
            return 0, 0
    stack = [str(p)]
    while stack:
        if stop_event and stop_event.is_set():
            break
        cur = stack.pop()
        if is_protected_path(cur) or is_excluded(cur, exclusions):
            continue
        try:
            with os.scandir(cur) as it:
                for e in it:
                    if stop_event and stop_event.is_set():
                        break
                    try:
                        if _is_reparse_point(e):
                            continue
                        if is_protected_path(e.path) or is_excluded(e.path, exclusions):
                            continue
                        if e.is_dir(follow_symlinks=False):
                            stack.append(e.path)
                        elif e.is_file(follow_symlinks=False):
                            st = e.stat(follow_symlinks=False)
                            if cutoff and st.st_mtime > cutoff:
                                continue
                            total_size += st.st_size
                            total_files += 1
                    except Exception:
                        pass
        except Exception:
            pass
    return total_size, total_files


def delete_folder_contents(path_str: str, exclusions=None, min_age_days: int = 0,
                           dry_run: bool = False, use_bin: bool = False, stop_event=None):
    if is_protected_path(path_str):
        return 0, 0, 1
    p = Path(path_str)
    if not p.exists():
        return 0, 0, 0
    cutoff = time.time() - min_age_days * 86400 if min_age_days > 0 else 0
    deleted = freed = errors = 0

    def handle(fp: str):
        nonlocal deleted, freed, errors
        try:
            if is_protected_path(fp) or is_excluded(fp, exclusions):
                return
            st = os.stat(fp)
            if cutoff and st.st_mtime > cutoff:
                return
            size = st.st_size
            if dry_run:
                deleted += 1
                freed += size
                return
            if use_bin and send_to_recycle_bin(fp):
                deleted += 1
                freed += size
                return
            os.chmod(fp, stat.S_IWRITE)
            os.remove(fp)
            deleted += 1
            freed += size
        except Exception:
            errors += 1

    if p.is_file():
        handle(str(p))
        return deleted, freed, errors

    for root, dirs, files in os.walk(str(p), topdown=False, followlinks=False):
        if stop_event and stop_event.is_set():
            break
        if is_protected_path(root) or is_excluded(root, exclusions):
            continue
        kept_dirs = []
        for d in dirs:
            dp = os.path.join(root, d)
            try:
                st = os.stat(dp, follow_symlinks=False)
                attrs = getattr(st, "st_file_attributes", 0)
                if attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
                    continue
                if os.path.islink(dp):
                    continue
            except Exception:
                continue
            if not is_protected_path(dp) and not is_excluded(dp, exclusions):
                kept_dirs.append(dp)
        for f in files:
            handle(os.path.join(root, f))
        for dp in kept_dirs:
            try:
                os.rmdir(dp)
            except Exception:
                pass
    return deleted, freed, errors


def get_drives() -> list:
    drives = []
    try:
        mask = ctypes.windll.kernel32.GetLogicalDrives()
        for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
            if mask & (1 << i):
                r = f"{ch}:\\"
                if os.path.exists(r):
                    drives.append(r)
    except Exception:
        pass
    return drives


def get_system_info():
    os_name = platform.platform()
    cpu = os.environ.get("PROCESSOR_IDENTIFIER", platform.processor() or "Unknown")
    ram = "—"
    try:
        class MS(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        m = MS()
        m.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        ram = f"{m.ullTotalPhys / (1024 ** 3):.1f} GB"
    except Exception:
        pass
    return os_name, cpu, ram


def open_folder(path: str) -> None:
    try:
        if os.path.isfile(path):
            subprocess.Popen(["explorer", "/select,", path])
        else:
            subprocess.Popen(["explorer", path])
    except Exception:
        pass


def open_registry(key: str = None) -> None:
    try:
        subprocess.Popen(["regedit"] + ([key] if key else []))
    except Exception:
        pass


def open_hosts() -> None:
    try:
        subprocess.Popen(["notepad", r"C:\Windows\System32\drivers\etc\hosts"])
    except Exception:
        pass


def open_defender() -> None:
    try:
        os.startfile("windowsdefender:")
    except Exception:
        try:
            subprocess.Popen("start windowsdefender:", shell=True)
        except Exception:
            pass


def flush_dns() -> None:
    run_hidden(["ipconfig", "/flushdns"], 15)


def run_windows_tool(tool: str) -> None:
    tools = {
        "taskmgr": ["taskmgr"],
        "cleanmgr": ["cleanmgr"],
        "devmgmt": ["devmgmt.msc"],
        "services": ["services.msc"],
        "msinfo32": ["msinfo32"],
        "dxdiag": ["dxdiag"],
        "resmon": ["resmon"],
        "ncpa": ["ncpa.cpl"],
    }
    cmd = tools.get(tool)
    if cmd:
        try:
            subprocess.Popen(cmd)
        except Exception:
            pass