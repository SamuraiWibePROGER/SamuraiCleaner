"""
SamuraiCleaner — версия и основные константы проекта.
"""

APP_NAME = "SamuraiCleaner"
VERSION = "1.0.0"
BUILD = "001"

WATERMARK = "Samurai_PROGRAMER"
GITHUB_URL = "https://github.com/SamuraiWibePROGER"
GITHUB_LABEL = "github.com/SamuraiWibePROGER"
DONATE_URL = "https://www.donationalerts.com/r/samurai_proger"

UPDATE_MANIFEST_URL = (
    "https://raw.githubusercontent.com/SamuraiWibePROGER/"
    "SamuraiCleaner/main/latest.json"
)

WINDOW_SIZE = "1280x820"
WINDOW_MIN_SIZE = (1080, 720)

DEFAULT_LANGUAGE = "en"
SUPPORTED_LANGUAGES = ("en", "ru")


def get_version_line() -> str:
    return f"{APP_NAME} v{VERSION} (build {BUILD})"


def get_watermark_line() -> str:
    return f"{WATERMARK}  //  {GITHUB_LABEL}"