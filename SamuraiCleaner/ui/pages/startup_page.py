"""
Страница менеджера автозагрузки, служб и задач (без антивирусных проверок).
"""
import threading
import customtkinter as ctk
from tkinter import messagebox, ttk

from core.startup_engine import (
    get_services,
    get_startup_entries,
    get_tasks,
    toggle_entry,
)
from ui.theme import (
    ACCENT,
    ACCENT_HOVER,
    BG_CARD,
    BG_PANEL,
    BORDER,
    GREEN,
    RED,
    TEXT,
    TEXT_DIM,
)
from ui.widgets import accent_btn, ghost_btn
from utils.i18n import t


class StartupPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.busy = False
        self._build()
        app.queue.register("startup_done", self._on_done)

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        tabs = ctk.CTkTabview(
            self,
            fg_color=BG_PANEL,
            segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color=ACCENT_HOVER,
            segmented_button_unselected_color=BG_CARD,
            text_color=TEXT,
        )
        tabs.pack(fill="both", expand=True, padx=10, pady=10)

        t1 = tabs.add(t("startup_tab_apps"))
        t2 = tabs.add(t("startup_tab_services"))
        t3 = tabs.add(t("startup_tab_tasks"))

        head = ctk.CTkFrame(t1, fg_color="transparent")
        head.pack(fill="x", padx=8, pady=6)
        accent_btn(head, f"🔄 {t('refresh')}", self.refresh, width=120).pack(side="left")
        self.t1_scroll = ctk.CTkScrollableFrame(t1, fg_color=BG_CARD)
        self.t1_scroll.pack(fill="both", expand=True, padx=6, pady=4)

        self.tree2 = self._make_tree(t2)
        self.tree3 = self._make_tree(t3)
        self.tree2.configure(columns=("n", "d", "m", "s"))
        for c, tx, w in [("n", "NAME", 160), ("d", "DESCRIPTION", 240),
                         ("m", "MODE", 90), ("s", "STATE", 90)]:
            self.tree2.heading(c, text=tx)
            self.tree2.column(c, width=w)
        self.tree3.configure(columns=("n", "p", "a"))
        for c, tx, w in [("n", "NAME", 200), ("p", "PATH", 160), ("a", "ACTION", 360)]:
            self.tree3.heading(c, text=tx)
            self.tree3.column(c, width=w)

    def _make_tree(self, parent):
        wrap = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=8,
                            border_width=1, border_color=BORDER)
        wrap.pack(fill="both", expand=True, padx=6, pady=6)
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        tree = ttk.Treeview(wrap, show="headings", style="T.Treeview")
        tree.grid(row=0, column=0, sticky="nsew")
        vs = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vs.set)
        vs.grid(row=0, column=1, sticky="ns")
        return tree

    def refresh(self):
        if self.busy:
            return
        self.busy = True
        self.app.loading_start(t("loading"), t("startup_title"), progress=None)
        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self):
        st = get_startup_entries()
        sv = get_services()
        tk = get_tasks()
        self.app.post("startup_done", (st, sv, tk))

    def _on_done(self, data):
        self.busy = False
        self.app.loading_stop()
        st, sv, tk = data

        for w in self.t1_scroll.winfo_children():
            w.destroy()

        for e in st:
            row = ctk.CTkFrame(self.t1_scroll, corner_radius=8, fg_color=BG_PANEL,
                               border_width=1, border_color=BORDER)
            row.pack(fill="x", padx=4, pady=2)
            ctk.CTkLabel(
                row, text=t("startup_enabled") if e["enabled"] else t("startup_disabled"),
                fg_color="#063d2c" if e["enabled"] else "#3b0a18",
                text_color=GREEN if e["enabled"] else RED,
                corner_radius=5, width=54,
                font=ctk.CTkFont(size=10, weight="bold")
            ).pack(side="left", padx=8, pady=4)
            ctk.CTkLabel(
                row, text=f"{e['name']} ({e['label']})",
                text_color=TEXT, font=ctk.CTkFont(size=11, weight="bold")
            ).pack(side="left", padx=4)
            ctk.CTkLabel(
                row, text=e["value"][:90] + ("…" if len(e["value"]) > 90 else ""),
                text_color=TEXT_DIM, font=ctk.CTkFont(size=10)
            ).pack(side="left", padx=6)
            ghost_btn(row, t("startup_toggle"), lambda ent=e: self._toggle(ent),
                      width=80).pack(side="right", padx=6)

        for iid in self.tree2.get_children():
            self.tree2.delete(iid)
        for s in sv:
            self.tree2.insert("", "end", values=(
                s.get("Name", ""), s.get("DisplayName", ""),
                s.get("StartMode", ""), s.get("State", "")))

        for iid in self.tree3.get_children():
            self.tree3.delete(iid)
        for tk_item in tk:
            self.tree3.insert("", "end", values=(
                tk_item.get("Name", ""), tk_item.get("Path", ""),
                tk_item.get("Actions", "")))

    def _toggle(self, entry):
        if toggle_entry(entry):
            self.app.post("log", f"{t('startup_title')}: {entry['name']}")
            self.refresh()
        else:
            messagebox.showerror(t("error"), t("grant_admin"))