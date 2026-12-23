from __future__ import annotations

import csv
import time
import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk

from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.helpers import format_size
from utils.i18n import t
from utils.storage import load_history


class StatisticsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.history = []
        self._build()

    def _build(self):
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(2, weight=1)

        top = SectionCard(self, self.app.theme)
        top.grid(row=0, column=0, columnspan=3, sticky="ew", padx=12, pady=(12, 6))
        self.title_lbl = ctk.CTkLabel(top, text=t("stats_title"), font=ctk.CTkFont(size=16, weight="bold"), text_color=self.app.theme.text)
        self.title_lbl.pack(side="left", padx=14, pady=10)
        ActionButton(top, t("refresh"), self.refresh, self.app.theme, width=110).pack(side="right", padx=6, pady=6)
        ActionButton(top, "CSV", self._export_csv, self.app.theme, kind="ghost", width=80).pack(side="right", padx=4)

        self.card_freed = self._stat_card(1, 0, t("stats_total_freed"), "0 B", self.app.theme.success)
        self.card_files = self._stat_card(1, 1, t("stats_total_files"), "0", self.app.theme.accent)
        self.card_records = self._stat_card(1, 2, t("stats_records"), "0", self.app.theme.warning)

        tf = SectionCard(self, self.app.theme)
        tf.grid(row=2, column=0, columnspan=3, sticky="nsew", padx=12, pady=6)
        tf.grid_rowconfigure(0, weight=1)
        tf.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(tf, columns=("t", "a", "f", "n"), show="headings", style="SPG.Treeview")
        for c, tx, w in [("t", "DATE", 170), ("a", "ACTION", 260), ("f", "FREED", 120), ("n", "FILES", 90)]:
            self.tree.heading(c, text=tx)
            self.tree.column(c, width=w)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        vs = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        vs.grid(row=0, column=1, sticky="ns")

        self.empty_lbl = ctk.CTkLabel(self, text="", text_color=self.app.theme.text_dim, font=ctk.CTkFont(size=11))
        self.empty_lbl.grid(row=3, column=0, columnspan=3, sticky="w", padx=16, pady=(0, 8))
        self.refresh()

    def _stat_card(self, row, col, title, value, color):
        c = SectionCard(self, self.app.theme)
        c.grid(row=row, column=col, sticky="ew", padx=(12 if col == 0 else 6, 12 if col == 2 else 6), pady=4)
        lbl = ctk.CTkLabel(c, text=title, text_color=self.app.theme.text_dim, font=ctk.CTkFont(size=11))
        lbl.pack(anchor="w", padx=12, pady=(10, 0))
        val = ctk.CTkLabel(c, text=value, text_color=color, font=ctk.CTkFont(size=22, weight="bold"))
        val.pack(anchor="w", padx=12, pady=(0, 10))
        return val

    def refresh(self):
        self.history = load_history()
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        total_freed = sum(int(h.get("freed", 0) or 0) for h in self.history)
        total_files = sum(int(h.get("files", 0) or 0) for h in self.history)

        self.card_freed.configure(text=format_size(total_freed))
        self.card_files.configure(text=str(total_files))
        self.card_records.configure(text=str(len(self.history)))

        for h in reversed(self.history):
            ts = h.get("time", 0)
            try:
                t_str = time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else "—"
            except Exception:
                t_str = "—"
            self.tree.insert("", "end", values=(t_str, h.get("action", ""), format_size(h.get("freed", 0)), h.get("files", 0)))

        self.empty_lbl.configure(text=t("stats_empty") if not self.history else "")

    def _export_csv(self):
        if not self.history:
            messagebox.showinfo(t("stats_title"), t("stats_empty"))
            return
        p = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="samurai_history.csv")
        if not p:
            return
        try:
            with open(p, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["time", "action", "freed_bytes", "files"])
                for h in self.history:
                    w.writerow([h.get("time", 0), h.get("action", ""), h.get("freed", 0), h.get("files", 0)])
            self.app.ui_post("log", f"CSV export: {p}")
        except Exception as e:
            messagebox.showerror(t("error"), str(e))

    def refresh_texts(self):
        self.title_lbl.configure(text=t("stats_title"))
        self.card_freed.master.winfo_children()[0].configure(text=t("stats_total_freed"))
        self.card_files.master.winfo_children()[0].configure(text=t("stats_total_files"))
        self.card_records.master.winfo_children()[0].configure(text=t("stats_records"))
        self.refresh()

    def refresh_theme(self):
        self.refresh()
