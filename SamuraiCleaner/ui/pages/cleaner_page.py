"""
Страница очистки мусора (без антивируса, с предпросмотром и локализацией).
"""
import threading
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox

from core.cleaner_engine import delete_category
from core.scanner_engine import build_categories, scan_category
from ui.theme import ACCENT, ACCENT_HOVER, AMBER, BG_CARD, BG_PANEL, BORDER, GREEN, RED, TEXT, TEXT_DIM
from ui.widgets import accent_btn, card, danger_btn, ghost_btn
from utils.helpers import format_size
from utils.i18n import t
from utils.storage import load_history, save_history
from version import WATERMARK


class CleanerPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.cats = build_categories()
        self.vars = {}
        self.size_lbls = {}
        self.results = {}
        self.busy = False
        self._build()
        app.queue.register("cleaner_row", self._on_row)
        app.queue.register("cleaner_done", self._on_done)
        app.queue.register("cleaner_clean_done", self._on_clean_done)
        app.queue.register("cleaner_prog", self._on_prog)

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        top = card(self)
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        self.total_lbl = ctk.CTkLabel(
            top, text=f"{t('cleaner_found')}: {t('cleaner_not_scanned')}",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT
        )
        self.total_lbl.pack(side="left", padx=14, pady=10)
        ghost_btn(top, f"☑ {t('cleaner_select_safe')}", self._select_safe).pack(side="right", padx=4, pady=6)
        ghost_btn(top, f"☐ {t('cleaner_clear_all')}", self._clear_sel).pack(side="right", padx=4)
        ghost_btn(top, "⏹", lambda: self.app.stop_event.set(), width=40).pack(side="right", padx=4)
        accent_btn(top, f"🔍 {t('scan')}", self.scan, width=140).pack(side="right", padx=6, pady=6)

        ctk.CTkLabel(
            self, text=f"{WATERMARK} // {t('cleaner_preview')}",
            text_color=TEXT_DIM, font=ctk.CTkFont(size=11)
        ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 4))

        self.scroll = ctk.CTkScrollableFrame(self, corner_radius=12, fg_color=BG_CARD)
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=12, pady=6)

        bot = card(self)
        bot.grid(row=3, column=0, sticky="ew", padx=12, pady=(6, 12))
        self.sel_lbl = ctk.CTkLabel(
            bot, text=f"{t('cleaner_selected')}: 0 B",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=ACCENT
        )
        self.sel_lbl.pack(side="left", padx=14, pady=10)
        danger_btn(bot, f"🗑 {t('cleaner_clean_selected')}", self.clean, width=220).pack(side="right", padx=10, pady=8)

        for cat in self.cats:
            self._add_row(cat)
        self._update_sel()

    def _add_row(self, cat):
        row = ctk.CTkFrame(self.scroll, corner_radius=10, fg_color=BG_PANEL,
                           border_width=1, border_color=BORDER)
        row.pack(fill="x", padx=6, pady=4)
        var = tk.BooleanVar(value=cat["enabled"])
        self.vars[cat["id"]] = var
        ctk.CTkCheckBox(
            row, text=t(cat["name_key"]), variable=var, text_color=TEXT,
            fg_color=ACCENT, hover_color=ACCENT_HOVER, checkmark_color="#ffffff",
            border_color=BORDER, font=ctk.CTkFont(size=12, weight="bold"),
            command=self._update_sel
        ).pack(anchor="w", padx=10, pady=(8, 2))
        ctk.CTkLabel(
            row, text=t(cat["desc_key"]), text_color=TEXT_DIM,
            font=ctk.CTkFont(size=11), wraplength=780, justify="left"
        ).pack(anchor="w", padx=34)
        meta = ctk.CTkFrame(row, fg_color="transparent")
        meta.pack(fill="x", padx=34, pady=(2, 8))
        ctk.CTkLabel(
            meta, text=t(f"risk_{cat['risk']}"), fg_color=cat["color"], text_color="#04090e",
            corner_radius=6, padx=8, pady=2,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(side="left")
        sl = ctk.CTkLabel(meta, text=f"{t('size')}: —", text_color=ACCENT,
                          font=ctk.CTkFont(size=11))
        sl.pack(side="right")
        self.size_lbls[cat["id"]] = sl

    def _select_safe(self):
        for c in self.cats:
            self.vars[c["id"]].set(c["risk"] == "safe")
        self._update_sel()

    def _clear_sel(self):
        for v in self.vars.values():
            v.set(False)
        self._update_sel()

    def _update_sel(self):
        total = sum(self.results.get(c["id"], 0)
                    for c in self.cats if self.vars[c["id"]].get())
        self.sel_lbl.configure(text=f"{t('cleaner_selected')}: {format_size(total)}")

    def scan(self):
        if self.busy:
            return
        self.busy = True
        self.total_lbl.configure(text=f"{t('scan')}...")
        self.results = {}
        for sl in self.size_lbls.values():
            sl.configure(text=f"{t('size')}: ...")
        self.app.loading_start(t("loading"), t("cleaner_title"), progress=0.0)
        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self):
        ex = self.app.cfg.get("exclusions", [])
        age = int(self.app.cfg.get("min_age_days", 0))
        total = 0
        n = len(self.cats)
        for i, cat in enumerate(self.cats):
            if self.app.stop_event.is_set():
                break
            self.app.post("cleaner_prog", i, n, t(cat["name_key"]))
            try:
                s, f = scan_category(cat, ex, age, self.app.stop_event)
            except Exception:
                s, f = 0, 0
            self.results[cat["id"]] = s
            total += s
            self.app.post("cleaner_row", cat["id"], s)
        self.app.post("cleaner_done", total)

    def _on_prog(self, i, n, name):
        prog = i / n if n else 0
        self.app.loading_update(title=t("loading"), sub=f"{t('scan')}: {name}", progress=prog)

    def _on_row(self, cid, size=None):
        if size is not None:
            self.results[cid] = size
        if cid in self.size_lbls:
            self.size_lbls[cid].configure(text=f"{t('size')}: {format_size(self.results.get(cid, 0))}")
        self._update_sel()

    def _on_done(self, total):
        self.busy = False
        self.app.loading_stop()
        self.total_lbl.configure(text=f"{t('cleaner_found')}: {format_size(total)}")
        self.app.post("log", f"{t('cleaner_title')}: {format_size(total)}")

    def clean(self):
        if self.busy:
            return
        sel = [c for c in self.cats if self.vars[c["id"]].get()]
        if not sel:
            messagebox.showinfo(t("done"), t("cleaner_clear_all"))
            return
        total = sum(self.results.get(c["id"], 0) for c in sel)
        dry = self.app.cfg.get("dry_run", False)
        if self.app.cfg.get("confirm_delete", True) and not dry:
            if not messagebox.askyesno(t("clean"), f"{t('cleaner_confirm')} ({format_size(total)})"):
                return
        self.busy = True
        self.app.loading_start(t("loading"), t("cleaner_title"), progress=0.0)
        threading.Thread(target=self._clean_worker, args=(sel, dry), daemon=True).start()

    def _clean_worker(self, sel, dry):
        ex = self.app.cfg.get("exclusions", [])
        age = int(self.app.cfg.get("min_age_days", 0))
        use_bin = self.app.cfg.get("use_recycle_bin", False)
        files = freed = errs = 0
        n = len(sel)
        for i, c in enumerate(sel):
            if self.app.stop_event.is_set():
                break
            self.app.post("cleaner_prog", i, n, t(c["name_key"]))
            try:
                d, f, e = delete_category(c, ex, age, dry, use_bin, self.app.stop_event)
                files += d
                freed += f
                errs += e
            except Exception:
                errs += 1
        self.app.post("cleaner_clean_done", files, freed, errs, dry)

    def _on_clean_done(self, files, freed, errs, dry):
        self.busy = False
        self.app.loading_stop()
        mode = t("cleaner_preview") if dry else t("cleaner_done")
        hist = load_history()
        hist.append({"time": __import__("time").time(), "action": mode, "freed": freed, "files": files})
        save_history(hist)
        self.app.post("log", f"{mode}: {files} / {format_size(freed)}")
        messagebox.showinfo(t("done"), f"{mode}\n{files} | {format_size(freed)}\n{errs}")
        self.scan()