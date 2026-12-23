from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from core.recycle_engine import clean_recycle_bin
from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.i18n import t
from utils.system import flush_dns, open_defender, run_windows_tool


class OptimizationPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        sc = ctk.CTkScrollableFrame(self, fg_color=self.app.theme.bg_card, corner_radius=12)
        sc.pack(fill="both", expand=True, padx=10, pady=10)

        self.title_lbl = ctk.CTkLabel(sc, text=t("optimization_title"), font=ctk.CTkFont(size=18, weight="bold"), text_color=self.app.theme.text)
        self.title_lbl.pack(anchor="w", padx=14, pady=(10, 10))
        for label, fn in [
            ("tools_flush_dns", self._flush_dns),
            ("tools_recycle", self._empty_bin),
            ("tools_defender", open_defender),
            ("tools_taskmgr", lambda: run_windows_tool("taskmgr")),
            ("tools_cleanmgr", lambda: run_windows_tool("cleanmgr")),
            ("tools_resmon", lambda: run_windows_tool("resmon")),
            ("tools_sysdm", lambda: run_windows_tool("sysdm")),
        ]:
            card = SectionCard(sc, self.app.theme)
            card.pack(fill="x", padx=8, pady=4)
            ctk.CTkLabel(card, text=t(label), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=14, pady=10)
            ActionButton(card, t("run_windows_tool") if False else t("refresh"), fn, self.app.theme, kind="ghost", width=120).pack(side="right", padx=10, pady=6)

    def _flush_dns(self):
        flush_dns()
        self.app.ui_post("log", "DNS flushed")
        messagebox.showinfo(t("done"), t("tools_flush_dns"))

    def _empty_bin(self):
        clean_recycle_bin(False)
        self.app.ui_post("log", "Recycle Bin emptied")
        messagebox.showinfo(t("done"), t("tools_recycle"))

    def refresh_texts(self):
        self.title_lbl.configure(text=t("optimization_title"))
