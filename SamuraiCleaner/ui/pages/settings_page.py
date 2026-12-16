"""
Страница настроек: язык, тема, dry-run, корзина, исключения, обновления.
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox

from core.updater import check_update
from ui.theme import ACCENT, BG_CARD, BG_INPUT, BORDER, TEXT, TEXT_DIM
from ui.widgets import accent_btn, card
from utils.i18n import get_language, set_language, t
from utils.storage import save_config
from version import SUPPORTED_LANGUAGES, VERSION


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._build()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color=BG_CARD, corner_radius=12)
        sc.pack(fill="both", expand=True, padx=10, pady=10)

        c0 = card(sc)
        c0.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c0, text=t("settings_language"),
                     font=ctk.CTkFont(size=13, weight="bold"), text_color=TEXT
                     ).pack(anchor="w", padx=12, pady=8)
        self.lang_var = ctk.StringVar(value=get_language())
        ctk.CTkSegmentedButton(
            c0, values=[l.upper() for l in SUPPORTED_LANGUAGES],
            variable=self.lang_var,
            selected_color=ACCENT,
            command=self._lang_changed
        ).pack(anchor="w", padx=12, pady=(0, 10))

        c1 = card(sc)
        c1.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c1, text=t("settings_title"),
                     font=ctk.CTkFont(size=13, weight="bold"), text_color=TEXT
                     ).pack(anchor="w", padx=12, pady=8)

        self.dry_var = ctk.BooleanVar(value=self.app.cfg.get("dry_run", False))
        self._chk(c1, t("settings_dry_run"), self.dry_var)

        self.bin_var = ctk.BooleanVar(value=self.app.cfg.get("use_recycle_bin", False))
        self._chk(c1, t("settings_recycle_bin"), self.bin_var)

        self.confirm_var = ctk.BooleanVar(value=self.app.cfg.get("confirm_delete", True))
        self._chk(c1, t("settings_confirm"), self.confirm_var)

        self.auto_var = ctk.BooleanVar(value=self.app.cfg.get("auto_scan", False))
        self._chk(c1, t("settings_auto_scan"), self.auto_var)

        self.upd_var = ctk.BooleanVar(value=self.app.cfg.get("check_updates", True))
        self._chk(c1, t("settings_check_updates"), self.upd_var)

        c2 = card(sc)
        c2.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c2, text=t("settings_large_mb"),
                     text_color=TEXT_DIM).pack(anchor="w", padx=12, pady=(8, 2))
        self.big_var = ctk.StringVar(value=str(self.app.cfg.get("large_file_mb", 100)))
        ctk.CTkEntry(c2, textvariable=self.big_var, width=100,
                     fg_color=BG_INPUT, border_color=BORDER, text_color=TEXT
                     ).pack(anchor="w", padx=12, pady=4)

        ctk.CTkLabel(c2, text=t("settings_map_mb"),
                     text_color=TEXT_DIM).pack(anchor="w", padx=12, pady=(8, 2))
        self.map_var = ctk.StringVar(value=str(self.app.cfg.get("map_min_mb", 30)))
        ctk.CTkEntry(c2, textvariable=self.map_var, width=100,
                     fg_color=BG_INPUT, border_color=BORDER, text_color=TEXT
                     ).pack(anchor="w", padx=12, pady=4)

        ctk.CTkLabel(c2, text=t("settings_age_days"),
                     text_color=TEXT_DIM).pack(anchor="w", padx=12, pady=(8, 2))
        self.age_var = ctk.StringVar(value=str(self.app.cfg.get("min_age_days", 0)))
        ctk.CTkEntry(c2, textvariable=self.age_var, width=100,
                     fg_color=BG_INPUT, border_color=BORDER, text_color=TEXT
                     ).pack(anchor="w", padx=12, pady=4)

        c3 = card(sc)
        c3.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c3, text=t("settings_exclusions"),
                     font=ctk.CTkFont(size=13, weight="bold"), text_color=TEXT
                     ).pack(anchor="w", padx=12, pady=8)
        self.excl = ctk.CTkTextbox(c3, height=100, fg_color=BG_INPUT,
                                   border_width=1, border_color=BORDER,
                                   text_color=TEXT, font=ctk.CTkFont(size=11))
        self.excl.pack(fill="x", padx=12, pady=4)
        self.excl.insert("1.0", "\n".join(self.app.cfg.get("exclusions", [])))
        accent_btn(c3, t("settings_exclusions"), self._add_excl, width=160
                   ).pack(anchor="w", padx=12, pady=4)

        accent_btn(sc, f"💾 {t('save')}", self._save, height=42).pack(pady=12)

        c4 = card(sc)
        c4.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c4, text=f"Version {VERSION}",
                     text_color=TEXT_DIM).pack(anchor="w", padx=12, pady=8)
        accent_btn(c4, t("settings_update_btn"), self._check_update, width=200
                   ).pack(anchor="w", padx=12, pady=(0, 10))

    def _chk(self, parent, text, var):
        ctk.CTkCheckBox(
            parent, text=text, variable=var, text_color=TEXT,
            fg_color=ACCENT, checkmark_color="#ffffff"
        ).pack(anchor="w", padx=12, pady=3)

    def _lang_changed(self, value):
        lang = value.lower()
        set_language(lang)
        self.app.cfg["language"] = lang
        save_config(self.app.cfg)
        self.app.post("log", f"{t('settings_language')}: {lang}")
        self.app.refresh_language()

    def _add_excl(self):
        d = filedialog.askdirectory()
        if d:
            cur = self.excl.get("1.0", "end").strip()
            if d not in cur.splitlines():
                self.excl.insert("end", ("\n" if cur else "") + d)

    def _save(self):
        self.app.cfg["dry_run"] = bool(self.dry_var.get())
        self.app.cfg["use_recycle_bin"] = bool(self.bin_var.get())
        self.app.cfg["confirm_delete"] = bool(self.confirm_var.get())
        self.app.cfg["auto_scan"] = bool(self.auto_var.get())
        self.app.cfg["check_updates"] = bool(self.upd_var.get())
        for key, var, fallback, mn in (
            ("large_file_mb", self.big_var, 100, 10),
            ("map_min_mb", self.map_var, 30, 1),
            ("min_age_days", self.age_var, 0, 0),
        ):
            try:
                self.app.cfg[key] = max(mn, int(var.get()))
            except Exception:
                self.app.cfg[key] = fallback
        excl_text = self.excl.get("1.0", "end").strip()
        self.app.cfg["exclusions"] = [l.strip() for l in excl_text.splitlines() if l.strip()]
        save_config(self.app.cfg)
        self.app.post("log", t("saved"))
        messagebox.showinfo(t("done"), t("saved"))

    def _check_update(self):
        res = check_update()
        if res.get("error"):
            messagebox.showwarning(t("error"), res["error"])
            return
        if res.get("available"):
            messagebox.showinfo(
                t("settings_update_btn"),
                f"{res['latest']} > {res['current']}\n{res.get('notes', '')}"
            )
        else:
            messagebox.showinfo(t("settings_update_btn"), f"{t('done')} ({res['current']})")