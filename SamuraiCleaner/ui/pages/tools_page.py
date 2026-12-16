"""
Страница инструментов Windows.
"""
import customtkinter as ctk
from tkinter import messagebox

from ui.theme import ACCENT, BG_CARD, BORDER, TEXT, TEXT_DIM
from ui.widgets import accent_btn, card, danger_btn, ghost_btn
from utils.i18n import t
from utils.system import (
    empty_recycle_bin,
    flush_dns,
    open_defender,
    open_hosts,
    open_registry,
    run_windows_tool,
)


class ToolsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        top = card(self)
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        ctk.CTkLabel(
            top, text=t("tools_title"),
            font=ctk.CTkFont(size=16, weight="bold"), text_color=TEXT
        ).pack(anchor="w", padx=14, pady=10)

        sc = ctk.CTkScrollableFrame(self, fg_color=BG_CARD, corner_radius=12)
        sc.grid(row=1, column=0, sticky="nsew", padx=12, pady=6)

        tools = [
            ("tools_taskmgr", lambda: run_windows_tool("taskmgr")),
            ("tools_cleanmgr", lambda: run_windows_tool("cleanmgr")),
            ("tools_devmgmt", lambda: run_windows_tool("devmgmt")),
            ("tools_services", lambda: run_windows_tool("services")),
            ("tools_open_hosts", open_hosts),
            ("tools_registry", open_registry),
            ("tools_defender", open_defender),
            ("tools_flush_dns", self._flush_dns),
            ("tools_recycle", self._empty_bin),
        ]
        for key, fn in tools:
            ghost_btn(sc, t(key), fn).pack(fill="x", padx=8, pady=3)

        ctk.CTkFrame(sc, height=1, fg_color=BORDER).pack(fill="x", padx=8, pady=8)

        for key, tool in [
            ("msinfo32", "msinfo32"),
            ("dxdiag", "dxdiag"),
            ("resmon", "resmon"),
            ("ncpa", "ncpa"),
        ]:
            ghost_btn(
                sc, key.upper(), lambda tl=tool: run_windows_tool(tl)
            ).pack(fill="x", padx=8, pady=3)

    def _flush_dns(self):
        flush_dns()
        self.app.post("log", "DNS flushed")
        messagebox.showinfo(t("done"), t("tools_flush_dns"))

    def _empty_bin(self):
        if messagebox.askyesno(t("tools_recycle"), t("tools_recycle")):
            empty_recycle_bin()
            self.app.post("log", "Recycle Bin emptied")
            messagebox.showinfo(t("done"), t("tools_recycle"))