from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from core.cleaner_engine import delete_category
from core.scanner_engine import build_categories, scan_category
from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, Badge, SectionCard
from utils.helpers import format_size
from utils.i18n import t
from utils.storage import load_history, save_history


class CleanerPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.cats = build_categories()
        self.vars = {}
        self.size_lbls = {}
        self.results = {}
        self.busy = False
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        top = SectionCard(self, self.app.theme)
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))

        self.total_lbl = ctk.CTkLabel(top, text=f"{t('cleaner_found')}: ...", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.app.theme.text)
        self.total_lbl.pack(side="left", padx=14, pady=10)

        ActionButton(top, f"☑ {t('cleaner_select_safe')}", command=self._select_safe, theme=self.app.theme, kind="ghost", width=140).pack(side="right", padx=4, pady=6)
        ActionButton(top, f"☐ {t('cleaner_clear_all')}", command=self._clear_sel, theme=self.app.theme, kind="ghost", width=120).pack(side="right", padx=4)
        ActionButton(top, f"⏹ {t('cancel')}", command=lambda: self.app.stop_event.set(), theme=self.app.theme, kind="danger", width=100).pack(side="right", padx=4)
        ActionButton(top, f"🔍 {t('scan')}", command=self.scan, theme=self.app.theme, width=140).pack(side="right", padx=6, pady=6)

        self.preview_lbl = ctk.CTkLabel(self, text=t("cleaner_preview"), text_color=self.app.theme.text_muted, font=ctk.CTkFont(size=11))
        self.preview_lbl.grid(row=1, column=0, sticky="w", padx=16, pady=(0, 4))

        self.scroll = ctk.CTkScrollableFrame(self, corner_radius=12, fg_color=self.app.theme.bg_card)
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=12, pady=6)

        bot = SectionCard(self, self.app.theme)
        bot.grid(row=3, column=0, sticky="ew", padx=12, pady=(6, 12))
        self.sel_lbl = ctk.CTkLabel(bot, text=f"{t('cleaner_selected')}: 0 B", font=ctk.CTkFont(size=13, weight="bold"), text_color=self.app.theme.accent)
        self.sel_lbl.pack(side="left", padx=14, pady=10)
        ActionButton(bot, f"🗑 {t('cleaner_clean_selected')}", command=self.clean, theme=self.app.theme, kind="danger", width=220).pack(side="right", padx=10, pady=8)

        for cat in self.cats:
            self._add_row(cat)
        self._update_sel()

    def _add_row(self, cat):
        row = ctk.CTkFrame(self.scroll, corner_radius=10, fg_color=self.app.theme.bg_panel, border_width=1, border_color=self.app.theme.border)
        row.pack(fill="x", padx=6, pady=4)
        var = tk.BooleanVar(value=cat["enabled"])
        self.vars[cat["id"]] = var
        ctk.CTkCheckBox(
            row, text=t(cat["name_key"]), variable=var, text_color=self.app.theme.text,
            fg_color=self.app.theme.accent, hover_color=self.app.theme.accent_2,
            checkmark_color="#ffffff", border_color=self.app.theme.border,
            font=ctk.CTkFont(size=12, weight="bold"), command=self._update_sel
        ).pack(anchor="w", padx=10, pady=(8, 2))
        ctk.CTkLabel(
            row, text=t(cat["desc_key"]), text_color=self.app.theme.text_dim,
            font=ctk.CTkFont(size=11), wraplength=860, justify="left"
        ).pack(anchor="w", padx=34)
        meta = ctk.CTkFrame(row, fg_color="transparent")
        meta.pack(fill="x", padx=34, pady=(2, 8))
        ctk.CTkLabel(
            meta, text=t(f"risk_{cat['risk']}"), fg_color=cat["color"], text_color="#04090e",
            corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=10, weight="bold")
        ).pack(side="left")
        sl = ctk.CTkLabel(meta, text=f"{t('size')}: —", text_color=self.app.theme.accent, font=ctk.CTkFont(size=11))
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
        total = sum(self.results.get(c["id"], 0) for c in self.cats if self.vars[c["id"]].get())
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
            self.app.loading_update(title=t("loading"), sub=f"{t('scan')}: {t(cat['name_key'])}", progress=i / n if n else 0)
            try:
                s, _ = scan_category(cat, ex, age, self.app.stop_event)
            except Exception:
                s = 0
            self.results[cat["id"]] = s
            total += s
            self.app.ui_post("cleaner_row", cat["id"], s)
        self.app.ui_post("cleaner_done", total)

    def ui_cleaner_row(self, cid, size=None):
        if size is not None:
            self.results[cid] = size
        if cid in self.size_lbls:
            self.size_lbls[cid].configure(text=f"{t('size')}: {format_size(self.results.get(cid, 0))}")
        self._update_sel()

    def ui_cleaner_done(self, total):
        self.busy = False
        self.app.loading_stop()
        self.total_lbl.configure(text=f"{t('cleaner_found')}: {format_size(total)}")
        self.app.ui_post("log", f"{t('cleaner_title')}: {format_size(total)}")
        self._update_sel()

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
            self.app.loading_update(title=t("loading"), sub=f"{t('clean')}: {t(c['name_key'])}", progress=i / n if n else 0)
            try:
                d, f, e = delete_category(c, ex, age, dry, use_bin, self.app.stop_event)
                files += d
                freed += f
                errs += e
            except Exception:
                errs += 1
        self.app.ui_post("cleaner_clean_done", files, freed, errs, dry)

    def ui_cleaner_clean_done(self, files, freed, errs, dry):
        self.busy = False
        self.app.loading_stop()
        mode = t("cleaner_preview") if dry else t("cleaner_done")
        hist = load_history()
        hist.append({"time": time.time(), "action": mode, "freed": freed, "files": files})
        save_history(hist)
        self.app.ui_post("log", f"{mode}: {files} / {format_size(freed)}")
        messagebox.showinfo(t("done"), f"{mode}\n{files} | {format_size(freed)}\n{errs}")
        self.scan()

    def refresh_theme(self):
        self.scroll.configure(fg_color=self.app.theme.bg_card)
        self.total_lbl.configure(text_color=self.app.theme.text)
        self.preview_lbl.configure(text_color=self.app.theme.text_muted)
        self.sel_lbl.configure(text_color=self.app.theme.accent)

    def refresh_texts(self):
        # rebuild text on existing widgets
        self.total_lbl.configure(text=f"{t('cleaner_found')}: ...")
        self.preview_lbl.configure(text=t("cleaner_preview"))
        self.sel_lbl.configure(text=f"{t('cleaner_selected')}: 0 B")
        # Update row texts by rebuilding labels is overkill; the main page text is refreshed in place later.
