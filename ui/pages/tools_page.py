from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.i18n import t
from utils.system import (
    empty_recycle_bin, flush_dns, open_defender,
    open_hosts, open_registry, open_url, run_windows_tool, set_wallpaper,
)


class ToolsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        top = SectionCard(self, self.app.theme)
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        self.title_lbl = ctk.CTkLabel(top, text=t("tools_title"), font=ctk.CTkFont(size=16, weight="bold"), text_color=self.app.theme.text)
        self.title_lbl.pack(anchor="w", padx=14, pady=10)

        sc = ctk.CTkScrollableFrame(self, fg_color=self.app.theme.bg_card, corner_radius=12)
        sc.grid(row=1, column=0, sticky="nsew", padx=12, pady=6)

        tools = [
            (t("tools_taskmgr"), lambda: run_windows_tool("taskmgr")),
            (t("tools_cleanmgr"), lambda: run_windows_tool("cleanmgr")),
            (t("tools_devmgmt"), lambda: run_windows_tool("devmgmt")),
            (t("tools_services"), lambda: run_windows_tool("services")),
            (t("tools_taskschd"), lambda: run_windows_tool("tasksched")),
            (t("tools_msinfo32"), lambda: run_windows_tool("msinfo32")),
            (t("tools_dxdiag"), lambda: run_windows_tool("dxdiag")),
            (t("tools_resmon"), lambda: run_windows_tool("resmon")),
            (t("tools_sysdm"), lambda: run_windows_tool("sysdm")),
            (t("tools_open_hosts"), open_hosts),
            (t("tools_registry"), open_registry),
            (t("tools_defender"), open_defender),
            (t("tools_flush_dns"), self._flush_dns),
            (t("tools_recycle"), self._empty_bin),
        ]
        for label, fn in tools:
            ActionButton(sc, label, fn, self.app.theme, kind="ghost").pack(fill="x", padx=8, pady=3)

        SectionCard(sc, self.app.theme).pack(fill="x", padx=8, pady=12)
        ctk.CTkLabel(sc, text="Wallpapers", text_color=self.app.theme.text, font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=12, pady=(4, 2))
        ctk.CTkLabel(sc, text="Open theme manager to apply or change wallpapers.", text_color=self.app.theme.text_dim, wraplength=900, justify="left").pack(anchor="w", padx=12, pady=(0, 6))
        ActionButton(sc, t("wallpaper_apply"), lambda: self.app.show_page("themes"), self.app.theme).pack(anchor="w", padx=12, pady=(0, 12))

    def _flush_dns(self):
        flush_dns()
        self.app.ui_post("log", "DNS flushed")
        messagebox.showinfo(t("done"), t("tools_flush_dns"))

    def _empty_bin(self):
        if messagebox.askyesno(t("tools_recycle"), t("tools_recycle")):
            empty_recycle_bin()
            self.app.ui_post("log", "Recycle Bin emptied")
            messagebox.showinfo(t("done"), t("tools_recycle"))

    def refresh_texts(self):
        self.title_lbl.configure(text=t("tools_title"))
