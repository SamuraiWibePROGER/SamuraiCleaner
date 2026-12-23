"""
Build Samurai PC Guardian with PyInstaller.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ICON = ROOT / "assets" / "logo.ico"


def main() -> int:
    print("=" * 60)
    print("  Building Samurai PC Guardian.exe")
    print("=" * 60)

    if not (ROOT / "main.py").exists():
        print("[ERROR] main.py not found")
        return 1

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--uac-admin",
        "--name",
        "SamuraiPCGuardian",
        "--collect-all",
        "customtkinter",
        "--collect-all",
        "psutil",
        "--collect-all",
        "PIL",
        "--add-data",
        f"{ROOT / 'localization'};localization",
        "--add-data",
        f"{ROOT / 'themes'};themes",
    ]

    if ICON.exists():
        cmd += ["--icon", str(ICON), "--add-data", f"{ICON};assets"]

    cmd.append(str(ROOT / "main.py"))

    print("Running:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        print("[ERROR] PyInstaller failed")
        return res.returncode

    exe = DIST / "SamuraiPCGuardian.exe"
    if exe.exists():
        desktop = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"
        try:
            shutil.copy2(exe, desktop / "SamuraiPCGuardian.exe")
            print(f"[OK] Copied to {desktop / 'SamuraiPCGuardian.exe'}")
        except Exception as exc:
            print(f"[WARN] Could not copy to Desktop: {exc}")
        print("[OK] Build complete")
    else:
        print("[ERROR] EXE not found in dist/")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
