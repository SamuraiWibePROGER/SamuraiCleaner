"""
Движок очистки: удаление выбранных категорий.
"""
from core.recycle_engine import clean_hibernation, clean_recycle_bin
from core.scanner_engine import _firefox_cache_dirs
from utils.system import delete_folder_contents


def delete_category(cat: dict, exclusions=None, default_min_age: int = 0,
                    dry_run: bool = False, use_bin: bool = False, stop_event=None):
    t = cat["type"]
    if t == "recycle":
        return clean_recycle_bin(dry_run)
    if t == "hiber":
        return clean_hibernation(dry_run)

    if t == "firefox_profiles":
        dirs = _firefox_cache_dirs()
        files = freed = errs = 0
        for d in dirs:
            if stop_event and stop_event.is_set():
                break
            fd, ff, fe = delete_folder_contents(
                d, exclusions, 0, dry_run, use_bin, stop_event
            )
            files += fd
            freed += ff
            errs += fe
        return files, freed, errs

    min_age = cat.get("min_age", default_min_age)
    files = freed = errs = 0
    for p in cat.get("paths", []):
        if stop_event and stop_event.is_set():
            break
        fd, ff, fe = delete_folder_contents(
            p, exclusions, min_age, dry_run, use_bin, stop_event
        )
        files += fd
        freed += ff
        errs += fe
    return files, freed, errs