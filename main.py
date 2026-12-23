"""
Entry point for Samurai PC Guardian.
"""
from __future__ import annotations

import platform
import sys


def _check_env() -> None:
    if platform.system() != "Windows":
        print("Samurai PC Guardian works only on Windows.")
        sys.exit(1)

    if sys.version_info < (3, 12):
        print("Python 3.12+ is required.")
        sys.exit(1)

    try:
        import customtkinter  # noqa: F401
        import psutil  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError as exc:
        print("Install dependencies: pip install -r requirements.txt")
        print(f"Error: {exc}")
        sys.exit(1)


def main() -> None:
    _check_env()
    from ui.app import SamuraiPCGuardianApp
    from utils.logger import log_line
    import traceback

    try:
        app = SamuraiPCGuardianApp()
        app.mainloop()
    except Exception:
        tb = traceback.format_exc()
        log_line("Unhandled exception in main():")
        log_line(tb)
        print(tb)
        sys.exit(1)


if __name__ == "__main__":
    main()
