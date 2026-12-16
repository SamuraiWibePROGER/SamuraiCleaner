"""
Сборка SamuraiCleaner в .exe через PyInstaller (один вызов, с иконкой если есть).
Запуск: python build.py
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ICON = ROOT / "assets" / "logo.ico"


def main():
    print("=" * 56)
    print("  Building SamuraiCleaner.exe")
    print("=" * 56)

    if not (ROOT / "main.py").exists():
        print("[ERROR] main.py not found")
        return 1

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onefile", "--windowed", "--uac-admin",
        "--name", "SamuraiCleaner",
        "--collect-all", "customtkinter",
        "--collect-all", "psutil",
        "--add-data", f"{ROOT / 'localization'};localization",
    ]
    if ICON.exists():
        cmd += ["--icon", str(ICON), "--add-data", f"{ICON};assets"]
    cmd.append(str(ROOT / "main.py"))

    print("Running:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        print("[ERROR] PyInstaller failed")
        return res.returncode

    exe = DIST / "SamuraiCleaner.exe"
    if exe.exists():
        desktop = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"
        try:
            shutil.copy2(exe, desktop / "SamuraiCleaner.exe")
            print(f"[OK] Copied to {desktop / 'SamuraiCleaner.exe'}")
        except Exception as e:
            print(f"[WARN] Could not copy to Desktop: {e}")
        print("[OK] Build complete")
    else:
        print("[ERROR] EXE not found in dist/")
    return 0


if __name__ == "__main__":
    sys.exit(main())