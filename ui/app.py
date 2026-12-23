from __future__ import annotations

import queue
import threading
import time
import webbrowser
from pathlib import Path
from tkinter import ttk

import customtkinter as ctk

from core.monitoring import snapshot
from ui.pages.cleaner_page import CleanerPage
from ui.pages.dashboard_page import DashboardPage
from ui.pages.diskmap_page import DiskMapPage
from ui.pages.game_mode_page import GameModePage
from ui.pages.info_page import InfoPage
from ui.pages.monitoring_page import MonitoringPage
from ui.pages.optimization_page import OptimizationPage
from ui.pages.settings_page import SettingsPage
from ui.pages.startup_page import StartupPage
from ui.pages.statistics_page import StatisticsPage
from ui.pages.themes_page import ThemesPage
from ui.pages.tools_page import ToolsPage
from ui.theme import get_theme, theme_label_key, list_themes
from ui.widgets import ActionButton, Badge, SectionCard, TopMostWidget
from utils.helpers import is_admin, relaunch_as_admin
from utils.i18n import init_i18n, subscribe, t
from utils.logger import install_exception_hooks, log_line, log_startup
from utils.paths import BASE_DIR, CONFIG_DIR, ensure_dirs, resource_path
from utils.storage import load_config, save_config
from utils.system import flush_dns, open_folder, open_url
from version import APP_NAME, APP_SHORT, BUILD, VERSION, WINDOW_MIN_SIZE, WINDOW_SIZE, GITHUB_URL, GITHUB_LABEL, WATERMARK, DONATE_URL


class LoadingOverlay(ctk.CTkFrame):
    def __init__(self, parent, theme):
        super().__init__(parent, fg_color=theme.bg_root, corner_radius=0)
        self.theme = theme
        self.box = SectionCard(self, theme)
        self.box.place(relx=0.5, rely=0.5, anchor="center")
        self.box.configure(width=520, height=240)
        self.box.pack_propagate(False)

        self.title_lbl = ctk.CTkLabel(self.box, text="Loading...", text_color=theme.text, font=ctk.CTkFont(size=18, weight="bold"))
        self.title_lbl.pack(pady=(26, 6))
        self.sub_lbl = ctk.CTkLabel(self.box, text="", text_color=theme.text_dim, font=ctk.CTkFont(size=11))
        self.sub_lbl.pack(pady=(0, 12))
        self.bar = ctk.CTkProgressBar(self.box, height=16, corner_radius=8)
        self.bar.pack(fill="x", padx=24, pady=(0, 18))
        self.bar.set(0)
        self.cancel_btn = ActionButton(self.box, "Cancel", self._cancel, theme, kind="danger", width=140)
        self.cancel_btn.pack(pady=(4, 20))

    def set_theme(self, theme):
        self.theme = theme
        self.configure(fg_color=theme.bg_root)
        self.box.configure(fg_color=theme.bg_panel, border_color=theme.border)
        self.title_lbl.configure(text_color=theme.text)
        self.sub_lbl.configure(text_color=theme.text_dim)
        self.bar.configure(progress_color=theme.accent, fg_color=theme.border)
        self.cancel_btn.configure(fg_color=theme.danger, hover_color=theme.warning)

    def start(self, title="Loading...", sub="", progress=None):
        self.title_lbl.configure(text=title)
        self.sub_lbl.configure(text=sub)
        if progress is None:
            self.bar.configure(mode="indeterminate")
            self.bar.start()
        else:
            self.bar.configure(mode="determinate")
            self.bar.set(max(0.0, min(1.0, float(progress))))
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lift()

    def update(self, title=None, sub=None, progress="keep"):
        if title is not None:
            self.title_lbl.configure(text=title)
        if sub is not None:
            self.sub_lbl.configure(text=sub)
        if progress != "keep":
            self.bar.configure(mode="determinate")
            self.bar.set(max(0.0, min(1.0, float(progress))))

    def stop(self):
        try:
            self.bar.stop()
        except Exception:
            pass
        self.place_forget()

    def _cancel(self):
        self.master.master.stop_event.set()
        self.sub_lbl.configure(text="Cancel...")




class ErrorPage(ctk.CTkFrame):
    def __init__(self, parent, app, title: str, message: str):
        super().__init__(parent, fg_color=app.theme.bg_root)
        self.app = app
        card = SectionCard(self, app.theme)
        card.pack(fill="both", expand=True, padx=18, pady=18)
        self.title_lbl = ctk.CTkLabel(card, text=title, text_color=app.theme.danger, font=ctk.CTkFont(size=18, weight="bold"))
        self.title_lbl.pack(anchor="w", padx=16, pady=(16, 8))
        self.msg_lbl = ctk.CTkLabel(card, text=message, text_color=app.theme.text_dim, justify="left", wraplength=900)
        self.msg_lbl.pack(anchor="w", padx=16, pady=(0, 16))
        ActionButton(card, "Reload", lambda: app.refresh_ui(), app.theme, kind="ghost", width=120).pack(anchor="w", padx=16, pady=(0, 16))

    def refresh_theme(self):
        pass

    def refresh_texts(self):
        pass

    def on_show(self):
        pass

class SamuraiPCGuardianApp(ctk.CTk):
    NAV_ITEMS = [
    ("dashboard", "menu_dashboard"),
    ("cleaner", "menu_cleaner"),
    ("diskmap", "menu_diskmap"),
    ("startup", "menu_startup"),
    ("optimization", "menu_optimization"),
    ("gaming", "menu_gaming"),
    ("monitoring", "menu_monitoring"),
    ("statistics", "menu_statistics"),
    ("tools", "menu_tools"),
    ("themes", "menu_themes"),
    ("settings", "menu_settings"),
    ("info", "menu_info"),
    ]

    def __init__(self):
        super().__init__()
        ensure_dirs()
        install_exception_hooks()
        self.cfg = load_config()
        init_i18n(self.cfg.get("language"))
        log_startup()

        self.stop_event = threading.Event()
        self.busy = False
        self._current_page = "dashboard"
        self._queue = queue.Queue()
        self._queue_handlers = {}
        self.widget = None

        self.theme_id = self.cfg.get("theme", "guardian")
        self.theme = get_theme(self.theme_id)
        ctk.set_appearance_mode(self.cfg.get("appearance", self.theme.appearance).capitalize())
        ctk.set_default_color_theme("dark-blue")

        self.title(f"{APP_NAME} v{VERSION}")
        self.geometry(WINDOW_SIZE)
        self.minsize(*WINDOW_MIN_SIZE)
        self.configure(fg_color=self.theme.bg_root)

        try:
            ico = resource_path("assets/logo.ico")
            if ico.exists():
                self.iconbitmap(str(ico))
        except Exception:
            pass

        self._style_trees()
        self._build_layout()
        self._build_pages()
        self._bind_queue()
        self._tick_clock()
        self._refresh_loop()
        self.apply_theme(self.theme_id, appearance=self.cfg.get("appearance", self.theme.appearance))
        subscribe(self._on_lang_change)

        if self.cfg.get("widget_enabled"):
            self.show_widget()

        # ===== Public helpers =====
    def open_url(self, url: str):
        open_url(url)

    def open_folder(self, path: str):
        open_folder(path)

    def set_wallpaper(self, path: str) -> bool:
        from utils.system import set_wallpaper as _set_wallpaper
        self.cfg["wallpaper_path"] = path
        save_config(self.cfg)
        ok = _set_wallpaper(path)
        self.ui_post("log", f"Wallpaper: {path}")
        return ok

    def toggle_widget(self):
        if self.widget and self.widget.winfo_exists():
            self.hide_widget()
        else:
            self.show_widget()

    def show_widget(self):
        metrics = self.cfg.get("widget_metrics", ["cpu", "gpu", "ram", "disk", "net", "temp"])
        self.hide_widget()
        self.widget = TopMostWidget(self, self.theme, metrics=metrics)
        self.widget.update_metrics(snapshot())
        self.widget.deiconify()
        self.widget.attributes("-topmost", True)

    def hide_widget(self):
        if self.widget and self.widget.winfo_exists():
            self.widget.destroy()
        self.widget = None

    def refresh_widget(self):
        if self.cfg.get("widget_enabled"):
            self.show_widget()

    def ui_post(self, kind, *args):
        self._queue.put((kind, args))

    def loading_start(self, title="Loading...", sub="", progress=None):
        self.stop_event.clear()
        self.loading.start(title=title, sub=sub, progress=progress)

    def loading_update(self, title=None, sub=None, progress="keep"):
        self.loading.update(title=title, sub=sub, progress=progress)

    def loading_stop(self):
        self.loading.stop()

        # ===== Layout =====
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=self.theme.sidebar)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = ctk.CTkFrame(self, corner_radius=0, fg_color=self.theme.bg_root)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        logo = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo.pack(fill="x", padx=18, pady=(18, 10))
        self.logo_lbl = ctk.CTkLabel(logo, text="⚔ SAMURAI", font=ctk.CTkFont(size=19, weight="bold"), text_color=self.theme.accent)
        self.logo_lbl.pack(anchor="w")
        self.name_lbl = ctk.CTkLabel(logo, text="PC GUARDIAN", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.theme.text)
        self.name_lbl.pack(anchor="w", pady=(0, 2))
        self.version_lbl = ctk.CTkLabel(logo, text=f"v{VERSION} · build {BUILD}", font=ctk.CTkFont(size=10), text_color=self.theme.text_dim)
        self.version_lbl.pack(anchor="w")

        self.admin_pill = Badge(self.sidebar, "ADMIN" if is_admin() else "USER", self.theme.success if is_admin() else self.theme.warning, fg="#081018")
        self.admin_pill.pack(anchor="w", padx=18, pady=(6, 8))
        if not is_admin():
            ActionButton(self.sidebar, "🔐 Grant admin rights", self._relaunch_admin, self.theme, kind="ghost").pack(fill="x", padx=14, pady=(0, 10))

        self.nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.nav_frame.pack(fill="both", expand=True, padx=12, pady=(4, 10))
        self.nav_buttons = {}
        self.nav_labels = {}
        for key, label_key in self.NAV_ITEMS:
            self.nav_labels[key] = label_key
            btn = ctk.CTkButton(
                self.nav_frame,
                text=t(label_key),
                anchor="w",
                height=38,
                corner_radius=12,
                fg_color="transparent",
                hover_color=self.theme.sidebar_active,
                text_color=self.theme.text_dim,
                border_width=0,
                font=ctk.CTkFont(size=13),
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(fill="x", pady=3)
            self.nav_buttons[key] = btn

        self.footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.footer.pack(fill="x", padx=12, pady=(0, 14))

        self.support_btn = ActionButton(
            self.footer,
            f"💖 {t('support')}",
            lambda: self.open_url(DONATE_URL),
            self.theme,
            kind="ghost",
        )
        self.support_btn.pack(fill="x", pady=(0, 10))

        self.pro_sidebar = ctk.CTkFrame(self.footer, corner_radius=14, fg_color=self.theme.glow, border_width=1, border_color=self.theme.border)
        self.pro_sidebar.pack(fill="x")
        self.pro_title = ctk.CTkLabel(self.pro_sidebar, text="PRO", text_color=self.theme.accent_2, font=ctk.CTkFont(size=12, weight="bold"))
        self.pro_title.pack(anchor="w", padx=12, pady=(10, 2))
        self.pro_text = ctk.CTkLabel(self.pro_sidebar, text="Themes • widgets • wallpapers • monitoring", text_color=self.theme.text_dim, font=ctk.CTkFont(size=10), justify="left", wraplength=210)
        self.pro_text.pack(anchor="w", padx=12, pady=(0, 10))

        self.topbar = ctk.CTkFrame(self.main, height=54, corner_radius=0, fg_color=self.theme.topbar)
        self.topbar.grid(row=0, column=0, sticky="ew")
        self.topbar.grid_propagate(False)
        self.topbar.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(self.topbar, text=t("menu_dashboard"), font=ctk.CTkFont(size=18, weight="bold"), text_color=self.theme.text)
        self.page_title.grid(row=0, column=0, sticky="w", padx=20)

        right = ctk.CTkFrame(self.topbar, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e", padx=10)

        self.lang_ru_btn = ctk.CTkButton(
            right,
            text="RU",
            width=44,
            height=28,
            corner_radius=9,
            fg_color=self.theme.bg_card,
            hover_color=self.theme.border,
            text_color=self.theme.text_dim,
            command=lambda: self._set_language("ru"),
        )
        self.lang_ru_btn.pack(side="left", padx=(4, 6))

        self.lang_en_btn = ctk.CTkButton(
            right,
            text="EN",
            width=44,
            height=28,
            corner_radius=9,
            fg_color=self.theme.bg_card,
            hover_color=self.theme.border,
            text_color=self.theme.text_dim,
            command=lambda: self._set_language("en"),
        )
        self.lang_en_btn.pack(side="left", padx=(0, 10))

        self.clock_lbl = ctk.CTkLabel(right, text="--:--:--", text_color=self.theme.text_dim, font=ctk.CTkFont(size=12))
        self.clock_lbl.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(right, text="● Ready", text_color=self.theme.text_dim, font=ctk.CTkFont(size=12))
        self.status_lbl.pack(side="left", padx=(0, 8))

        ctk.CTkFrame(self.main, height=1, fg_color=self.theme.accent).grid(row=0, column=0, sticky="sew")

        self.content = ctk.CTkFrame(self.main, fg_color=self.theme.bg_root, corner_radius=0)
        self.content.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.loading = LoadingOverlay(self.content, self.theme)
        self._sync_language_buttons()
    def _build_pages(self):
        self.page_classes = {
            "dashboard": DashboardPage,
            "monitoring": MonitoringPage,
            "cleaner": CleanerPage,
            "diskmap": DiskMapPage,
            "startup": StartupPage,
            "statistics": StatisticsPage,
            "themes": ThemesPage,
            "tools": ToolsPage,
            "optimization": OptimizationPage,
            "gaming": GameModePage,
            "settings": SettingsPage,
            "info": InfoPage,
        }
        self.pages = {}
        for key, cls in self.page_classes.items():
            try:
                page = cls(self.content, self)
            except Exception as exc:
                import traceback
                log_line(f"Page build failed: {key}: {exc}")
                log_line(traceback.format_exc())
                page = ErrorPage(self.content, self, key, f"{exc}")
            self.pages[key] = page
            page.grid(row=0, column=0, sticky="nsew")
        self.show_page("dashboard")

        # ===== Theme / language =====
    def apply_theme(self, theme_id: str | None = None, appearance: str | None = None):
        from utils.storage import save_config
        from ui.theme import clamp_theme_id
        if theme_id is not None:
            self.theme_id = clamp_theme_id(theme_id)
            self.cfg["theme"] = self.theme_id
        if appearance is not None:
            self.cfg["appearance"] = appearance

        self.theme = get_theme(self.theme_id)
        ctk.set_appearance_mode((appearance or self.theme.appearance).capitalize())
        self.configure(fg_color=self.theme.bg_root)
        self.sidebar.configure(fg_color=self.theme.sidebar)
        self.main.configure(fg_color=self.theme.bg_root)
        self.topbar.configure(fg_color=self.theme.topbar)
        self.content.configure(fg_color=self.theme.bg_root)
        self.pro_sidebar.configure(fg_color=self.theme.glow, border_color=self.theme.border)
        self.logo_lbl.configure(text_color=self.theme.accent)
        self.name_lbl.configure(text_color=self.theme.text)
        self.version_lbl.configure(text_color=self.theme.text_dim)
        self.pro_title.configure(text_color=self.theme.accent_2)
        self.pro_text.configure(text_color=self.theme.text_dim)
        self.page_title.configure(text_color=self.theme.text)
        self.clock_lbl.configure(text_color=self.theme.text_dim)
        self._sync_language_buttons()
        self.status_lbl.configure(text_color=self.theme.text_dim)
        if hasattr(self, "support_btn"):
            self.support_btn.configure(fg_color=self.theme.bg_card, hover_color=self.theme.border, text_color=self.theme.text)
        self.loading.set_theme(self.theme)

        for key, btn in self.nav_buttons.items():
            btn.configure(
                fg_color=self.theme.sidebar_active if key == self._current_page else "transparent",
                text_color=self.theme.text if key == self._current_page else self.theme.text_dim,
                hover_color=self.theme.sidebar_active,
            )

        # update theme aware pages
        for p in self.pages.values():
            try:
                p.refresh_theme()
            except Exception:
                pass
            try:
                p.refresh_texts()
            except Exception:
                pass

        if self.widget and self.widget.winfo_exists():
            self.widget.set_theme(self.theme)

        save_config(self.cfg)
        self.refresh_theme_list()

    def refresh_theme_list(self):
        page = self.pages.get("themes")
        if page and hasattr(page, "refresh_wallpapers"):
            page.refresh_wallpapers()

    def refresh_ui(self):
        self.apply_theme(self.cfg.get("theme", self.theme_id), appearance=self.cfg.get("appearance", self.theme.appearance))
        self.refresh_nav_labels()
        self.show_page(self._current_page)

    def _set_language(self, lang: str):
        if lang not in ("ru", "en"):
            return
        if self.cfg.get("language", "ru") == lang:
            self._sync_language_buttons()
            return
        self.cfg["language"] = lang
        save_config(self.cfg)
        init_i18n(lang)
        self.refresh_ui()

    def _toggle_language(self):
        self._set_language("en" if self.cfg.get("language", "ru") == "ru" else "ru")

    def _on_lang_change(self, lang):
        self.cfg["language"] = lang
        save_config(self.cfg)

    def _sync_language_buttons(self):
        lang = self.cfg.get("language", "ru")
        for code, btn in (("ru", self.lang_ru_btn), ("en", self.lang_en_btn)):
            active = (code == lang)
            try:
                btn.configure(
                    fg_color=self.theme.accent if active else self.theme.bg_card,
                    hover_color=self.theme.accent_2 if active else self.theme.border,
                    text_color="#071019" if active else self.theme.text_dim,
                )
            except Exception:
                pass

    def refresh_nav_labels(self):
        for key, label_key in self.nav_labels.items():
            self.nav_buttons[key].configure(text=t(label_key))

        self.page_title.configure(text=t(self.nav_labels.get(self._current_page, "menu_dashboard")))
        self._sync_language_buttons()
        try:
            self.admin_pill.configure(text="ADMIN" if is_admin() else "USER")
        except Exception:
            pass
        try:
            self.support_btn.configure(text=f"💖 {t('support')}")
        except Exception:
            pass
    # ===== Pages / queue =====
    def show_page(self, key: str):
        self._current_page = key
        self.page_title.configure(text=t(self.nav_labels.get(key, "menu_dashboard")))
        page = self.pages.get(key)
        if page is None:
            page = ErrorPage(self.content, self, key, "Page failed to load")
            self.pages[key] = page
            page.grid(row=0, column=0, sticky="nsew")
        page.tkraise()
        for k, b in self.nav_buttons.items():
            b.configure(
                fg_color=self.theme.sidebar_active if k == key else "transparent",
                text_color=self.theme.text if k == key else self.theme.text_dim,
            )
        page = self.pages[key]
        try:
            page.on_show()
        except Exception:
            pass
        try:
            page.refresh_texts()
        except Exception:
            pass

    def _bind_queue(self):
        self._queue_handlers = {
            "log": self._ui_log,
            "startup_done": lambda *a: getattr(self.pages.get("startup"), "ui_startup_done", lambda *_: None)(*a),
            "cleaner_row": lambda *a: getattr(self.pages.get("cleaner"), "ui_cleaner_row", lambda *_: None)(*a),
            "cleaner_done": lambda *a: getattr(self.pages.get("cleaner"), "ui_cleaner_done", lambda *_: None)(*a),
            "cleaner_clean_done": lambda *a: getattr(self.pages.get("cleaner"), "ui_cleaner_clean_done", lambda *_: None)(*a),
            "map_status": lambda *a: getattr(self.pages.get("diskmap"), "ui_map_status", lambda *_: None)(*a),
            "map_done": lambda *a: getattr(self.pages.get("diskmap"), "ui_map_done", lambda *_: None)(*a),
            "map_err": lambda *a: getattr(self.pages.get("diskmap"), "ui_map_err", lambda *_: None)(*a),
        }
        self.after(50, self._drain_queue)

    def _drain_queue(self):
        processed = 0
        while processed < 100:
            try:
                kind, args = self._queue.get_nowait()
            except queue.Empty:
                break
            processed += 1
            handler = self._queue_handlers.get(kind)
            if handler:
                try:
                    handler(*args)
                except Exception as exc:
                    log_line(f"Queue handler error: {kind}: {exc}")
        self.after(40, self._drain_queue)

    def _ui_log(self, text):
        # Keep the top bar compact; write the detailed message only to the log.
        clean = (text or "").strip().split(":", 1)[0].strip()
        if len(clean) > 18:
            clean = clean[:18].rstrip()
        self.status_lbl.configure(text=f"● {clean or 'Ready'}")
        log_line(text)

    def ui_post(self, kind, *args):
        self._queue.put((kind, args))

        # ===== Misc =====
    def _style_trees(self):
        st = ttk.Style()
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure("SPG.Treeview", background=self.theme.bg_card, foreground=self.theme.text,
                     fieldbackground=self.theme.bg_card, rowheight=26, borderwidth=0,
                     font=("Segoe UI", 10))
        st.configure("SPG.Treeview.Heading", background=self.theme.bg_panel,
                     foreground=self.theme.accent, font=("Segoe UI", 10, "bold"), borderwidth=0)
        st.map("SPG.Treeview", background=[("selected", self.theme.accent)], foreground=[("selected", "#ffffff")])

    def _tick_clock(self):
        self.clock_lbl.configure(text=time.strftime("%H:%M:%S"))
        self.after(1000, self._tick_clock)

    def _refresh_loop(self):
        try:
            if self.widget and self.widget.winfo_exists():
                self.widget.update_metrics(snapshot())
        except Exception:
            pass
        self.after(int(self.cfg.get("monitor_interval_ms", 1500)), self._refresh_loop)

    def _relaunch_admin(self):
        relaunch_as_admin()

    def flush_dns(self):
        flush_dns()
        self.ui_post("log", "DNS flushed")
