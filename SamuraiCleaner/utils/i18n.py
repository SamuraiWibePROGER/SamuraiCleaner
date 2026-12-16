"""
Локализация SamuraiCleaner. Загрузка JSON-словарей (ru/en) и функция t(key).
"""
import json
import locale

from utils.paths import LOCALIZATION_DIR
from version import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES

_current_lang = DEFAULT_LANGUAGE
_strings = {}
_listeners = []


def _detect_system_lang() -> str:
    try:
        loc = locale.getdefaultlocale()[0] or ""
        if loc.lower().startswith("ru"):
            return "ru"
    except Exception:
        pass
    return DEFAULT_LANGUAGE


def _load(lang: str) -> dict:
    if lang not in SUPPORTED_LANGUAGES:
        lang = DEFAULT_LANGUAGE
    path = LOCALIZATION_DIR / f"{lang}.json"
    try:
        if path.exists():
            data = json.loads(path.read_text("utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def set_language(lang: str) -> None:
    global _current_lang, _strings
    if lang not in SUPPORTED_LANGUAGES:
        lang = DEFAULT_LANGUAGE
    _current_lang = lang
    _strings = _load(lang)
    for cb in list(_listeners):
        try:
            cb(lang)
        except Exception:
            pass


def get_language() -> str:
    return _current_lang


def t(key: str, default: str = None) -> str:
    if not _strings:
        set_language(_detect_system_lang())
    if key in _strings:
        return _strings[key]
    return default if default is not None else key


def subscribe(callback) -> None:
    _listeners.append(callback)


def init_i18n(config_lang: str = None) -> None:
    lang = config_lang or _detect_system_lang()
    set_language(lang)