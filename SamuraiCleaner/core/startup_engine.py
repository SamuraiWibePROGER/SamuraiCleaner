"""
Менеджер автозагрузки: реестр Run/RunOnce, папка Startup, службы и задачи.
Без антивирусных проверок.
"""
import os
import winreg

from utils.helpers import parse_json, run_ps_cached

_SAFE_STARTUP_NAMES = {
    "securityhealth", "onedrive", "steam", "discord", "nvidia",
    "realtek", "igfx", "rtkaudioservice", "windowsdefender",
}

_OPTIONAL_STARTUP_NAMES = {
    "spotify", "telegram", "skype", "update", "googleupdate",
    "edgeupdate", "adobearm", "ccleaner",
}


def _classify(name: str) -> str:
    low = name.lower()
    if low in _SAFE_STARTUP_NAMES:
        return "safe"
    if low in _OPTIONAL_STARTUP_NAMES:
        return "optional"
    return "advanced"


def get_startup_entries() -> list:
    entries = []
    for hive, sub, label in [
        (winreg.HKEY_CURRENT_USER,
         r"Software\Microsoft\Windows\CurrentVersion\Run", "HKCU Run"),
        (winreg.HKEY_LOCAL_MACHINE,
         r"Software\Microsoft\Windows\CurrentVersion\Run", "HKLM Run"),
        (winreg.HKEY_LOCAL_MACHINE,
         r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run", "HKLM Run 32"),
        (winreg.HKEY_CURRENT_USER,
         r"Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKCU RunOnce"),
        (winreg.HKEY_LOCAL_MACHINE,
         r"Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKLM RunOnce"),
    ]:
        try:
            with winreg.OpenKey(hive, sub, 0, winreg.KEY_READ) as k:
                idx = 0
                while True:
                    try:
                        name, val, _ = winreg.EnumValue(k, idx)
                        idx += 1
                        disabled = name.startswith("_disabled_")
                        entries.append({
                            "type": "registry",
                            "label": label,
                            "hive": hive,
                            "sub": sub,
                            "name": name,
                            "value": str(val),
                            "enabled": not disabled,
                            "category": _classify(name),
                        })
                    except OSError:
                        break
        except Exception:
            pass

    for folder in [
        os.path.join(os.environ.get("APPDATA", ""),
                     r"Microsoft\Windows\Start Menu\Programs\Startup"),
        os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"),
                     r"Microsoft\Windows\Start Menu\Programs\Startup"),
    ]:
        if os.path.isdir(folder):
            try:
                for f in os.listdir(folder):
                    if f.lower().endswith("desktop.ini"):
                        continue
                    fp = os.path.join(folder, f)
                    if os.path.isfile(fp):
                        entries.append({
                            "type": "folder",
                            "label": "Startup",
                            "path": fp,
                            "name": f,
                            "value": fp,
                            "enabled": not f.lower().endswith(".disabled"),
                            "category": _classify(f),
                        })
            except Exception:
                pass
    return entries


def toggle_entry(entry: dict) -> bool:
    try:
        if entry["type"] == "registry":
            with winreg.OpenKey(entry["hive"], entry["sub"], 0, winreg.KEY_ALL_ACCESS) as k:
                nm, val = entry["name"], entry["value"]
                new_nm = nm[10:] if nm.startswith("_disabled_") else "_disabled_" + nm
                winreg.SetValueEx(k, new_nm, 0, winreg.REG_SZ, val)
                winreg.DeleteValue(k, nm)
            return True
        p = entry["path"]
        np = p[:-9] if p.lower().endswith(".disabled") else p + ".disabled"
        os.rename(p, np)
        return True
    except Exception:
        return False


def get_services() -> list:
    ps = (
        "Get-CimInstance Win32_Service | Select-Object Name,DisplayName,"
        "PathName,StartMode,State | ConvertTo-Json -Compress -Depth 3"
    )
    return parse_json(run_ps_cached("services", ps, 60, 45))


def get_tasks() -> list:
    ps = (
        "Get-ScheduledTask -ErrorAction SilentlyContinue | "
        "Where-Object {$_.State -ne 'Disabled'} | ForEach-Object { "
        "$a=@(); foreach($x in $_.Actions){$a+=($x.Execute+' '+$x.Arguments).Trim()}; "
        "[PSCustomObject]@{Name=$_.TaskName;Path=$_.TaskPath;"
        "Actions=($a -join ' | ')} } | ConvertTo-Json -Compress"
    )
    return parse_json(run_ps_cached("tasks", ps, 90, 45))