from __future__ import annotations

import customtkinter as ctk
from tkinter import filedialog, messagebox

from core.updater import check_update
from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.i18n import get_language, set_language, t
from utils.paths import THEMES_USER_DIR, WALLPAPERS_USER_DIR, BASE_DIR
from utils.storage import save_config
from version import SUPPORTED_LANGUAGES, VERSION


class SettingsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._build()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color=self.app.theme.bg_card, corner_radius=12)
        sc.pack(fill="both", expand=True, padx=10, pady=10)

        self.title_lbl = ctk.CTkLabel(sc, text=t("settings_title"), font=ctk.CTkFont(size=16, weight="bold"), text_color=self.app.theme.text)
        self.title_lbl.pack(anchor="w", padx=10, pady=(10, 10))

        # Language / Theme / Appearance
        row1 = SectionCard(sc, self.app.theme)
        row1.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(row1, text=t("settings_language"), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 4))
        self.lang_var = ctk.StringVar(value=get_language())
        ctk.CTkSegmentedButton(row1, values=[l.upper() for l in SUPPORTED_LANGUAGES], variable=self.lang_var, selected_color=self.app.theme.accent, command=self._lang_changed).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 10))

        ctk.CTkLabel(row1, text=t("settings_theme"), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=1, sticky="w", padx=12, pady=(10, 4))
        from ui.theme import theme_label_key, list_themes
        self.theme_var = ctk.StringVar(value=self.app.cfg.get("theme", "guardian"))
        self.theme_menu = ctk.CTkOptionMenu(row1, values=[t(theme_label_key(th.id)) for th in list_themes()], variable=ctk.StringVar(value=t(theme_label_key(self.app.cfg.get("theme", "guardian")))), command=self._theme_changed, fg_color=self.app.theme.bg_input, button_color=self.app.theme.accent, button_hover_color=self.app.theme.accent_2, text_color=self.app.theme.text)
        self.theme_menu.grid(row=1, column=1, sticky="w", padx=12, pady=(0, 10))
        self._theme_map = {t(theme_label_key(th.id)): th.id for th in list_themes()}

        ctk.CTkLabel(row1, text=t("settings_appearance"), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=2, sticky="w", padx=12, pady=(10, 4))
        self.appearance_var = ctk.StringVar(value=self.app.cfg.get("appearance", self.app.theme.appearance))
        ctk.CTkSegmentedButton(row1, values=["Dark", "Light"], variable=self.appearance_var, selected_color=self.app.theme.accent, command=self._appearance_changed).grid(row=1, column=2, sticky="w", padx=12, pady=(0, 10))

        # Behavior toggles
        row2 = SectionCard(sc, self.app.theme)
        row2.pack(fill="x", padx=6, pady=6)
        self.dry_var = ctk.BooleanVar(value=self.app.cfg.get("dry_run", False))
        self.bin_var = ctk.BooleanVar(value=self.app.cfg.get("use_recycle_bin", False))
        self.confirm_var = ctk.BooleanVar(value=self.app.cfg.get("confirm_delete", True))
        self.auto_var = ctk.BooleanVar(value=self.app.cfg.get("auto_scan", False))
        self.upd_var = ctk.BooleanVar(value=self.app.cfg.get("check_updates", True))
        self.widget_var = ctk.BooleanVar(value=self.app.cfg.get("widget_enabled", False))
        self.show_gpu_var = ctk.BooleanVar(value=self.app.cfg.get("show_gpu", True))

        self._chk(row2, t("settings_dry_run"), self.dry_var)
        self._chk(row2, t("settings_recycle_bin"), self.bin_var)
        self._chk(row2, t("settings_confirm"), self.confirm_var)
        self._chk(row2, t("settings_auto_scan"), self.auto_var)
        self._chk(row2, t("settings_check_updates"), self.upd_var)
        self._chk(row2, t("settings_widget"), self.widget_var)
        self._chk(row2, "GPU", self.show_gpu_var)

        # Widget customization
        row2b = SectionCard(sc, self.app.theme)
        row2b.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(row2b, text=t("settings_widget_metrics_title"), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=12, pady=(10, 4))
        ctk.CTkLabel(row2b, text=t("settings_widget_metrics_hint"), text_color=self.app.theme.text_dim, wraplength=900, justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        self.widget_compact_var = ctk.BooleanVar(value=self.app.cfg.get("widget_compact", True))
        self.widget_alpha_var = ctk.DoubleVar(value=float(self.app.cfg.get("widget_alpha", 0.88)))

        controls = ctk.CTkFrame(row2b, fg_color="transparent")
        controls.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkCheckBox(
            controls,
            text=t("settings_widget_compact"),
            variable=self.widget_compact_var,
            text_color=self.app.theme.text,
            fg_color=self.app.theme.accent,
            checkmark_color="#ffffff",
        ).pack(side="left", padx=(0, 20))

        ctk.CTkLabel(controls, text=t("settings_widget_opacity"), text_color=self.app.theme.text_dim).pack(side="left", padx=(0, 8))
        self.alpha_slider = ctk.CTkSlider(controls, from_=0.45, to=1.0, number_of_steps=55, command=self._alpha_changed)
        self.alpha_slider.set(self.widget_alpha_var.get())
        self.alpha_slider.pack(side="left", fill="x", expand=True, padx=(0, 12))

        grid_metrics = ctk.CTkFrame(row2b, fg_color="transparent")
        grid_metrics.pack(fill="x", padx=12, pady=(0, 10))
        for i in range(3):
            grid_metrics.grid_columnconfigure(i, weight=1)
        self.metric_vars = {}
        metric_defs = [
            ("cpu", t("widget_metric_cpu")),
            ("gpu", t("widget_metric_gpu")),
            ("ram", t("widget_metric_ram")),
            ("disk", t("widget_metric_disk")),
            ("net", t("widget_metric_net")),
            ("temp", t("widget_metric_temp")),
        ]
        selected = set(self.app.cfg.get("widget_metrics", ["cpu", "gpu", "ram", "disk", "net", "temp"]))
        for idx, (key, label) in enumerate(metric_defs):
            var = ctk.BooleanVar(value=key in selected)
            self.metric_vars[key] = var
            ctk.CTkCheckBox(
                grid_metrics,
                text=label,
                variable=var,
                text_color=self.app.theme.text,
                fg_color=self.app.theme.accent,
                checkmark_color="#ffffff",
            ).grid(row=idx // 3, column=idx % 3, sticky="w", padx=6, pady=4)

        # Advanced
        row3 = SectionCard(sc, self.app.theme)
        row3.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(row3, text=t("settings_exclusions"), text_color=self.app.theme.text, font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=12, pady=(8, 2))
        self.excl = ctk.CTkTextbox(row3, height=100, fg_color=self.app.theme.bg_input, border_width=1, border_color=self.app.theme.border, text_color=self.app.theme.text, font=ctk.CTkFont(size=11))
        self.excl.pack(fill="x", padx=12, pady=4)
        self.excl.insert("1.0", "\n".join(self.app.cfg.get("exclusions", [])))

        grid = ctk.CTkFrame(row3, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=(4, 8))
        for i in range(2):
            grid.grid_columnconfigure(i, weight=1)
        ctk.CTkLabel(grid, text=t("settings_large_mb"), text_color=self.app.theme.text_dim).grid(row=0, column=0, sticky="w")
        self.big_var = ctk.StringVar(value=str(self.app.cfg.get("large_file_mb", 100)))
        ctk.CTkEntry(grid, textvariable=self.big_var, width=120, fg_color=self.app.theme.bg_input, border_color=self.app.theme.border, text_color=self.app.theme.text).grid(row=1, column=0, sticky="w", pady=(2, 8))
        ctk.CTkLabel(grid, text=t("settings_map_mb"), text_color=self.app.theme.text_dim).grid(row=0, column=1, sticky="w")
        self.map_var = ctk.StringVar(value=str(self.app.cfg.get("map_min_mb", 30)))
        ctk.CTkEntry(grid, textvariable=self.map_var, width=120, fg_color=self.app.theme.bg_input, border_color=self.app.theme.border, text_color=self.app.theme.text).grid(row=1, column=1, sticky="w", pady=(2, 8))
        ctk.CTkLabel(grid, text=t("settings_age_days"), text_color=self.app.theme.text_dim).grid(row=2, column=0, sticky="w")
        self.age_var = ctk.StringVar(value=str(self.app.cfg.get("min_age_days", 0)))
        ctk.CTkEntry(grid, textvariable=self.age_var, width=120, fg_color=self.app.theme.bg_input, border_color=self.app.theme.border, text_color=self.app.theme.text).grid(row=3, column=0, sticky="w", pady=(2, 8))
        ctk.CTkLabel(grid, text=t("settings_monitor_interval"), text_color=self.app.theme.text_dim).grid(row=2, column=1, sticky="w")
        self.mon_var = ctk.StringVar(value=str(self.app.cfg.get("monitor_interval_ms", 1500)))
        ctk.CTkEntry(grid, textvariable=self.mon_var, width=120, fg_color=self.app.theme.bg_input, border_color=self.app.theme.border, text_color=self.app.theme.text).grid(row=3, column=1, sticky="w", pady=(2, 8))

        # Wallpaper and themes
        row4 = SectionCard(sc, self.app.theme)
        row4.pack(fill="x", padx=6, pady=6)
        ActionButton(row4, t("settings_open_themes"), self._open_theme_folder, self.app.theme, kind="ghost", width=180).pack(side="left", padx=8, pady=8)
        ActionButton(row4, t("settings_import_theme"), self._import_theme, self.app.theme, width=160).pack(side="left", padx=8, pady=8)
        ActionButton(row4, t("settings_widget"), self.app.toggle_widget, self.app.theme, kind="ghost", width=160).pack(side="left", padx=8, pady=8)
        ActionButton(row4, t("settings_update_btn"), self._check_update, self.app.theme, width=180).pack(side="left", padx=8, pady=8)

        ActionButton(sc, t("save"), self._save, self.app.theme, width=220).pack(pady=12)

    def _chk(self, parent, text, var):
        ctk.CTkCheckBox(parent, text=text, variable=var, text_color=self.app.theme.text, fg_color=self.app.theme.accent, checkmark_color="#ffffff").pack(anchor="w", padx=12, pady=3)

    def _lang_changed(self, value):
        lang = value.lower()
        set_language(lang)
        self.app.cfg["language"] = lang
        save_config(self.app.cfg)
        self.app.ui_post("log", f"{t('settings_language')}: {lang}")
        self.app.refresh_ui()

    def _theme_changed(self, label):
        theme_id = self._theme_map.get(label, "guardian")
        self.app.apply_theme(theme_id)

    def _appearance_changed(self, value):
        self.app.cfg["appearance"] = value.lower()
        save_config(self.app.cfg)
        self.app.apply_theme(self.app.cfg.get("theme", "guardian"), appearance=self.app.cfg["appearance"])

    def _alpha_changed(self, value):
        try:
            self.widget_alpha_var.set(float(value))
        except Exception:
            pass

    def _open_theme_folder(self):
        from utils.paths import THEMES_USER_DIR
        THEMES_USER_DIR.mkdir(parents=True, exist_ok=True)
        self.app.open_folder(str(THEMES_USER_DIR))

    def _import_theme(self):
        src = filedialog.askdirectory(title="Select theme folder")
        if not src:
            return
        import shutil, os
        from utils.paths import THEMES_USER_DIR
        name = os.path.basename(src.rstrip("/\\"))
        dst = THEMES_USER_DIR / name
        try:
            if dst.exists():
                shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(src, dst)
            messagebox.showinfo(t("done"), f"Theme imported: {name}")
            self.app.refresh_theme_list()
        except Exception as e:
            messagebox.showerror(t("error"), str(e))

    def _save(self):
        self.app.cfg["dry_run"] = bool(self.dry_var.get())
        self.app.cfg["use_recycle_bin"] = bool(self.bin_var.get())
        self.app.cfg["confirm_delete"] = bool(self.confirm_var.get())
        self.app.cfg["auto_scan"] = bool(self.auto_var.get())
        self.app.cfg["check_updates"] = bool(self.upd_var.get())
        self.app.cfg["widget_enabled"] = bool(self.widget_var.get())
        self.app.cfg["show_gpu"] = bool(self.show_gpu_var.get())
        self.app.cfg["widget_compact"] = bool(self.widget_compact_var.get())
        try:
            self.app.cfg["widget_alpha"] = float(self.widget_alpha_var.get())
        except Exception:
            self.app.cfg["widget_alpha"] = 0.88
        self.app.cfg["widget_metrics"] = [k for k, v in self.metric_vars.items() if bool(v.get())]
        for key, var, fallback, mn in (
            ("large_file_mb", self.big_var, 100, 10),
            ("map_min_mb", self.map_var, 30, 1),
            ("min_age_days", self.age_var, 0, 0),
            ("monitor_interval_ms", self.mon_var, 1500, 500),
        ):
            try:
                self.app.cfg[key] = max(mn, int(var.get()))
            except Exception:
                self.app.cfg[key] = fallback
        excl_text = self.excl.get("1.0", "end").strip()
        self.app.cfg["exclusions"] = [l.strip() for l in excl_text.splitlines() if l.strip()]
        save_config(self.app.cfg)
        self.app.ui_post("log", t("ready"))

        if self.widget_var.get():
            self.app.show_widget()
        else:
            self.app.hide_widget()

        messagebox.showinfo(t("done"), t("ready"))

    def _check_update(self):
        res = check_update()
        if res.get("error"):
            messagebox.showwarning(t("error"), res["error"])
            return
        if res.get("available"):
            messagebox.showinfo(t("settings_update_btn"), f"{res['latest']} > {res['current']}\n{res.get('notes', '')}")
        else:
            messagebox.showinfo(t("settings_update_btn"), f"{t('done')} ({res['current']})")

    def refresh_texts(self):
        for child in list(self.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass
        self._build()

    def refresh_theme(self):
        for child in list(self.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass
        self._build()
