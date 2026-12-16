"""
Точка входа SamuraiCleaner.
"""
import sys
import platform


def _check_env():
    if platform.system() != "Windows":
        print("SamuraiCleaner works only on Windows.")
        sys.exit(1)
    if sys.version_info < (3, 10):
        print("Python 3.10+ is required.")
        sys.exit(1)
    try:
        import customtkinter  # noqa
        import psutil  # noqa
    except ImportError as e:
        print("Install dependencies: pip install customtkinter psutil")
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    _check_env()
    from ui.app import SamuraiCleanerApp
    app = SamuraiCleanerApp()
    app.mainloop()