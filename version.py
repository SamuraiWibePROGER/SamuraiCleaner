"""
Samurai PC Guardian — version and build constants.
"""

APP_NAME = "Samurai PC Guardian"
APP_SHORT = "SamuraiPCGuardian"
VERSION = "2.0.0"
BUILD = "003"

WATERMARK = "Samurai_PROGRAMER"
GITHUB_URL = "https://github.com/SamuraiWibePROGER"
GITHUB_LABEL = "github.com/SamuraiWibePROGER"

UPDATE_MANIFEST_URL = (
    "https://raw.githubusercontent.com/SamuraiWibePROGER/"
    "SamuraiPCGuardian/main/latest.json"
)

DONATE_URL = "https://www.donationalerts.com/r/samurai_proger"

WINDOW_SIZE = "1420x920"
WINDOW_MIN_SIZE = (1220, 800)

DEFAULT_LANGUAGE = "ru"
SUPPORTED_LANGUAGES = ("ru", "en")

DEFAULT_THEME = "guardian"
SUPPORTED_THEME_MODES = ("dark", "light")


def get_version_line() -> str:
    return f"{APP_NAME} v{VERSION} (build {BUILD})"


def get_watermark_line() -> str:
    return f"{WATERMARK}  //  {GITHUB_LABEL}"
