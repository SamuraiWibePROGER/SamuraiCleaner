"""
Главное окно SamuraiCleaner. Сайдбар с водяным знаком, статус-бар, страницы.
"""
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
from ui.pages.diskmap_page import DiskMapPage

from ui.pages.cleaner_page import CleanerPage
from ui.pages.info_page import InfoPage
from ui.pages.settings_page import SettingsPage
from ui.pages.startup_page import StartupPage
from ui.pages.statistics_page import StatisticsPage
from ui.pages.tools_page import ToolsPage
from ui.theme import (
    ACCENT,
    ACCENT_HOVER,
    AMBER,
    BG_CARD,
    BG_INPUT,
    BG_PANEL,
    BG_ROOT,
    BORDER,
    GREEN,
    RED,
    TEXT,
    TEXT_DIM,
    TEXT_MUTED,
)
from ui.widgets import LoadingOverlay
from utils.helpers import is_admin, relaunch_as_admin
from utils.i18n import init_i18n, subscribe, t
from utils.logger import install_exception_hooks, log_line, log_startup
from utils.paths import ensure_dirs
from utils.storage import load_config, save_config
from version import (
    APP_NAME,
    GITHUB_LABEL,
    GITHUB_URL,
    WATERMARK,
    WINDOW_MIN_SIZE,
    WINDOW_SIZE,
)


class UIQueue:
    def __init__(self, root, delay=70):
        import queue
        self.q = queue.Queue()
        self.root = root
        self.delay = delay
        self.handlers = {}
        self._running = False

    def post(self, kind, *args):
        self.q.put((kind,) + args)

    def register(self, kind, fn):
        self.handlers[kind] = fn

    def start(self):
        if not self._running:
            self._running = True
            self.root.after(self.delay, self._drain)

    def _drain(self):
        n = 0
        while n < 80:
            try:
                item = self.q.get_nowait()
            except Exception:
                break
            n += 1
            h = self.handlers.get(item[0])
            if h:
                try:
                    h(*item[1:])
                except Exception as e:
                    log_line(f"UI error: {e}")
        self.root.after(self.delay if n < 80 else 20, self._drain)


class SamuraiCleanerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ensure_dirs()
        install_exception_hooks()
        self.cfg = load_config()
        init_i18n(self.cfg.get("language"))
        log_startup()

        self.stop_event = threading.Event()
        self.busy = False

        ctk.set_appearance_mode("Dark")
        self.title(f"{APP_NAME} v1.0.0")
        try:
            from utils.paths import resource_path
            ico = resource_path("assets/logo.ico")
            if ico.exists():
                self.iconbitmap(str(ico))
        except Exception:
            pass
        self.geometry(WINDOW_SIZE)
        self.minsize(*WINDOW_MIN_SIZE)
        self.configure(fg_color=BG_ROOT)

        self.queue = UIQueue(self)
        self._style_trees()
        self._build_layout()
        self._build_pages()
        self.show("cleaner")
        self.queue.start()
        self._tick()

        if self.cfg.get("auto_scan"):
            self.after(1000, lambda: (self.show("cleaner"), self.pages["cleaner"].scan()))

        subscribe(self._on_lang_change)

    def _on_lang_change(self, lang):
        self.post("log", f"Language: {lang}")

    def _tick(self):
        try:
            self.clock.configure(text=time.strftime("%H:%M:%S  //  %d.%m.%Y"))
        except Exception:
            pass
        self.after(1000, self._tick)

    def post(self, kind, *args):
        self.queue.post(kind, *args)

    def loading_start(self, title="Loading...", sub="", progress=None):
        self.stop_event.clear()
        self.loading.start(title=title, sub=sub, progress=progress)

    def loading_update(self, title=None, sub=None, progress="keep"):
        self.loading.update(title=title, sub=sub, progress=progress)

    def loading_stop(self):
        self.loading.stop()

    def _cancel_loading(self):
        self.stop_event.set()
        self.status_lbl.configure(text=f"● {t('cancel')}...")

    def _style_trees(self):
        st = ttk.Style()
        st.theme_use("clam")
        st.configure("T.Treeview", background=BG_CARD, foreground=TEXT,
                     fieldbackground=BG_CARD, rowheight=26, borderwidth=0,
                     font=("Consolas", 10))
        st.configure("T.Treeview.Heading", background=BG_PANEL,
                     foreground=ACCENT, font=("Consolas", 10, "bold"), borderwidth=0)
        st.map("T.Treeview", background=[("selected", "#1f6feb")],
               foreground=[("selected", "#ffffff")])

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        side = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=BG_PANEL)
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_propagate(False)

        ctk.CTkLabel(side, text="⚔ SamuraiCleaner",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color=TEXT).pack(anchor="w", padx=18, pady=(18, 2))
        ctk.CTkLabel(side, text=f"v1.0.0 // {WATERMARK}",
                     font=ctk.CTkFont(size=10),
                     text_color=TEXT_DIM).pack(anchor="w", padx=18, pady=(0, 10))

        adm = is_admin()
        ctk.CTkLabel(
            side, text=f"● {t('admin')}" if adm else f"● {t('user')}",
            fg_color="#063d2c" if adm else "#3d1f06",
            text_color=GREEN if adm else AMBER,
            border_width=1, border_color=GREEN if adm else AMBER,
            corner_radius=8, padx=8, pady=3,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=18, pady=(0, 8))
        if not adm:
            ctk.CTkButton(side, text=f"🔐 {t('grant_admin')}",
                          fg_color="#2b1a04", text_color=AMBER,
                          border_width=1, border_color=AMBER,
                          hover_color="#4a2c06",
                          command=relaunch_as_admin,
                          height=32).pack(fill="x", padx=14, pady=(0, 10))

        self.nav = {}
        nav_items = [
            ("cleaner", "nav_cleaner"),
            ("startup", "nav_startup"),
            ("tools", "nav_tools"),
            ("statistics", "nav_statistics"),
            ("settings", "nav_settings"),
            ("info", "nav_info"),
            ("diskmap", "nav_diskmap"),
        ]
        nav_items.sort(key=lambda kv: len(t(kv[1])), reverse=True)
        for key, icon_key in nav_items:
            b = ctk.CTkButton(
                side, text=t(icon_key), anchor="w", height=38,
                corner_radius=8, fg_color="transparent",
                hover_color="#1f2937", text_color=TEXT_DIM,
                font=ctk.CTkFont(size=13),
                command=lambda k=key: self.show(k)
            )
            b.pack(fill="x", padx=12, pady=2)
            self.nav[key] = b

        # Водяной знак (постоянный элемент в сайдбаре)
        ctk.CTkButton(
            side, text=f"💙 {t('donate_btn')}",
            fg_color="#1f2937", hover_color="#2b3a55",
            text_color="#60a5fa", border_width=1, border_color=ACCENT,
            corner_radius=8, height=36,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: __import__("webbrowser").open("https://www.donationalerts.com/r/samurai_proger"),
        ).pack(side="bottom", fill="x", padx=14, pady=(0, 8))
        wm_frame = ctk.CTkFrame(side, fg_color="transparent")
        wm_frame.pack(side="bottom", fill="x", padx=14, pady=(0, 14))
        ctk.CTkLabel(
            wm_frame, text=f"⚔ {WATERMARK}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=ACCENT,
        ).pack(anchor="w")
        gh = ctk.CTkLabel(
            wm_frame, text=GITHUB_LABEL,
            font=ctk.CTkFont(size=9),
            text_color=TEXT_DIM,
            cursor="hand2",
        )
        gh.pack(anchor="w")
        gh.bind("<Button-1>", lambda e: __import__("webbrowser").open(GITHUB_URL))

        main = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_ROOT)
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(main, height=54, corner_radius=0, fg_color=BG_PANEL)
        top.grid(row=0, column=0, sticky="ew")
        self.title_lbl = ctk.CTkLabel(top, text="", font=ctk.CTkFont(size=18, weight="bold"),
                                      text_color=TEXT)
        self.title_lbl.pack(side="left", padx=20, pady=12)
        self.clock = ctk.CTkLabel(top, text="", font=ctk.CTkFont(size=12), text_color=TEXT_DIM)
        self.clock.pack(side="right", padx=16)
        ctk.CTkFrame(main, height=1, fg_color=ACCENT).grid(row=0, column=0, sticky="sew")

        self.container = ctk.CTkFrame(main, corner_radius=0, fg_color="transparent")
        self.container.grid(row=1, column=0, sticky="nsew", padx=14, pady=12)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        bar = ctk.CTkFrame(main, height=32, corner_radius=0, fg_color=BG_PANEL)
        bar.grid(row=2, column=0, sticky="ew")
        self.status_lbl = ctk.CTkLabel(bar, text="● SYSTEM READY",
                                       font=ctk.CTkFont(size=11), text_color=ACCENT)
        self.status_lbl.pack(side="left", padx=16)

    def _build_pages(self):
        self.pages = {
            "cleaner": CleanerPage(self.container, self),
            "startup": StartupPage(self.container, self),
            "tools": ToolsPage(self.container, self),
            "statistics": StatisticsPage(self.container, self),
            "settings": SettingsPage(self.container, self),
            "info": InfoPage(self.container, self),
            "diskmap": DiskMapPage(self.container, self),
        }
        for p in self.pages.values():
            p.grid(row=0, column=0, sticky="nsew")
        self.loading = LoadingOverlay(self.container, on_cancel=self._cancel_loading)
        self.queue.register("log", self._on_log)

    def refresh_language(self):
        """Пересобирает подписи меню и заголовки без перезапуска."""
        for key, btn in self.nav.items():
            label_map = {
                "cleaner": "nav_cleaner",
                "startup": "nav_startup",
                "tools": "nav_tools",
                "statistics": "nav_statistics",
                "settings": "nav_settings",
                "info": "nav_info",
                "diskmap": "nav_diskmap",
            }
            btn.configure(text=t(label_map[key]))
        # обновляем заголовок текущей страницы
        self.show(getattr(self, "_current_page", "cleaner"))

    def _on_log(self, text):
        self.status_lbl.configure(text=f"● {text[:100]}")
        log_line(text)

    def show(self, key):
        self._current_page = key
        titles = {
            "cleaner": t("nav_cleaner"),
            "startup": t("nav_startup"),
            "tools": t("nav_tools"),
            "statistics": t("nav_statistics"),
            "settings": t("nav_settings"),
            "info": t("nav_info"),
            "diskmap": t("nav_diskmap"),
        }
        self.title_lbl.configure(text=titles.get(key, ""))
        self.pages[key].tkraise()
        for k, b in self.nav.items():
            b.configure(
                fg_color="#1f6feb" if k == key else "transparent",
                text_color="#ffffff" if k == key else TEXT_DIM
            )
        if key == "statistics":
            self.after(30, self.pages["statistics"].refresh)
        elif key == "cleaner":
            pass
        elif key == "startup":
            self.after(30, self.pages["startup"].refresh)
        elif key == "diskmap":
            self.after(150, self.pages["diskmap"].refresh)