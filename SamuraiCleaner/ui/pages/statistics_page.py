"""
Страница статистики: история очисток, суммарно освобождено, топ категорий.
"""
import time
import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk

from ui.theme import ACCENT, AMBER, BG_CARD, BG_PANEL, BORDER, GREEN, TEXT, TEXT_DIM
from ui.widgets import accent_btn, card, ghost_btn
from utils.helpers import format_size
from utils.i18n import t
from utils.paths import ensure_dirs
from utils.storage import load_history


class StatisticsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.history = []
        self._build()

    def _build(self):
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(2, weight=1)

        top = card(self)
        top.grid(row=0, column=0, columnspan=3, sticky="ew", padx=12, pady=(12, 6))
        ctk.CTkLabel(
            top, text=t("stats_title"),
            font=ctk.CTkFont(size=16, weight="bold"), text_color=TEXT
        ).pack(side="left", padx=14, pady=10)
        accent_btn(top, f"🔄 {t('refresh')}", self.refresh, width=110).pack(side="right", padx=6, pady=6)
        ghost_btn(top, "📤 CSV", self._export_csv, width=80).pack(side="right", padx=4)

        self.card_freed = self._stat_card(1, 0, t("stats_total_freed"), "0 B", GREEN)
        self.card_files = self._stat_card(1, 1, t("stats_total_files"), "0", ACCENT)
        self.card_records = self._stat_card(1, 2, t("stats_records"), "0", AMBER)

        tf = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=10,
                          border_width=1, border_color=BORDER)
        tf.grid(row=2, column=0, columnspan=3, sticky="nsew", padx=12, pady=6)
        tf.grid_rowconfigure(0, weight=1)
        tf.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(tf, columns=("t", "a", "f", "n"),
                                 show="headings", style="T.Treeview")
        for c, tx, w in [("t", "DATE", 170), ("a", "ACTION", 220),
                         ("f", "FREED", 120), ("n", "FILES", 90)]:
            self.tree.heading(c, text=tx)
            self.tree.column(c, width=w)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        vs = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        vs.grid(row=0, column=1, sticky="ns")

        self.empty_lbl = ctk.CTkLabel(
            self, text="", text_color=TEXT_DIM, font=ctk.CTkFont(size=11)
        )
        self.empty_lbl.grid(row=3, column=0, columnspan=3, sticky="w", padx=16, pady=(0, 8))

    def _stat_card(self, row, col, title, value, color):
        c = card(self)
        c.grid(row=row, column=col, sticky="ew", padx=(12 if col == 0 else 6, 12 if col == 2 else 6), pady=4)
        ctk.CTkLabel(c, text=title, text_color=TEXT_DIM,
                     font=ctk.CTkFont(size=11)).pack(anchor="w", padx=12, pady=(10, 0))
        val = ctk.CTkLabel(c, text=value, text_color=color,
                           font=ctk.CTkFont(size=22, weight="bold"))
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
            self.tree.insert("", "end", values=(
                t_str,
                h.get("action", ""),
                format_size(h.get("freed", 0)),
                h.get("files", 0),
            ))

        if not self.history:
            self.empty_lbl.configure(text=t("stats_empty"))
        else:
            self.empty_lbl.configure(text="")

    def _export_csv(self):
        if not self.history:
            messagebox.showinfo(t("stats_title"), t("stats_empty"))
            return
        p = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile="samurai_history.csv",
        )
        if not p:
            return
        try:
            import csv
            with open(p, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["time", "action", "freed_bytes", "files"])
                for h in self.history:
                    w.writerow([h.get("time", 0), h.get("action", ""),
                                h.get("freed", 0), h.get("files", 0)])
            self.app.post("log", f"CSV export: {p}")
        except Exception as e:
            messagebox.showerror(t("error"), str(e))