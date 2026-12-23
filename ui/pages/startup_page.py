from __future__ import annotations

import threading
import customtkinter as ctk
from tkinter import messagebox

from core.startup_engine import get_services, get_startup_entries, get_tasks, toggle_entry
from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.i18n import t


class StartupPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.busy = False
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        root = SectionCard(self, self.app.theme)
        root.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        root.grid_columnconfigure(0, weight=1)
        root.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(root, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 8))
        head.grid_columnconfigure(0, weight=1)
        self.title_lbl = ctk.CTkLabel(head, text=t("startup_title"), font=ctk.CTkFont(size=18, weight="bold"), text_color=self.app.theme.text)
        self.title_lbl.grid(row=0, column=0, sticky="w")
        ActionButton(head, t("refresh"), self.refresh, self.app.theme, width=120).grid(row=0, column=1, sticky="e")

        self.tabs = ctk.CTkTabview(
            root,
            fg_color=self.app.theme.bg_panel,
            segmented_button_selected_color=self.app.theme.accent,
            segmented_button_selected_hover_color=self.app.theme.accent_2,
            segmented_button_unselected_color=self.app.theme.bg_card,
            text_color=self.app.theme.text,
        )
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.apps_tab = self.tabs.add(t("startup_tab_apps"))
        self.services_tab = self.tabs.add(t("startup_tab_services"))
        self.tasks_tab = self.tabs.add(t("startup_tab_tasks"))

        self.apps_scroll = self._make_scroll(self.apps_tab)
        self.services_scroll = self._make_scroll(self.services_tab)
        self.tasks_scroll = self._make_scroll(self.tasks_tab)

        self.refresh()

    def _make_scroll(self, parent):
        frame = ctk.CTkScrollableFrame(parent, fg_color=self.app.theme.bg_card, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        return frame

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
        self.app.ui_post("startup_done", (st, sv, tk))

    def _clear(self, container):
        for w in list(container.winfo_children()):
            try:
                w.destroy()
            except Exception:
                pass

    def _card(self, container, title, subtitle="", value="", enabled=None, button_text=None, command=None):
        card = SectionCard(container, self.app.theme)
        card.pack(fill="x", padx=4, pady=4)
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 4))
        top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(top, text=title, text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w")
        if enabled is not None:
            badge_color = self.app.theme.success if enabled else self.app.theme.danger
            ctk.CTkLabel(
                top,
                text=t("startup_enabled") if enabled else t("startup_disabled"),
                fg_color=badge_color,
                text_color="#081018",
                corner_radius=999,
                padx=8,
                pady=3,
                font=ctk.CTkFont(size=10, weight="bold"),
            ).grid(row=0, column=1, sticky="e")
        if subtitle:
            ctk.CTkLabel(card, text=subtitle, text_color=self.app.theme.text_dim, wraplength=900, justify="left").pack(anchor="w", padx=12, pady=(0, 4))
        if value:
            ctk.CTkLabel(card, text=value, text_color=self.app.theme.text_muted, wraplength=900, justify="left").pack(anchor="w", padx=12, pady=(0, 6))
        if button_text and command:
            ActionButton(card, button_text, command, self.app.theme, kind="ghost", width=120).pack(anchor="e", padx=12, pady=(0, 10))
        return card

    def ui_startup_done(self, data):
        self.busy = False
        self.app.loading_stop()
        st, sv, tk = data

        self._clear(self.apps_scroll)
        self._clear(self.services_scroll)
        self._clear(self.tasks_scroll)

        for e in st:
            title = f"{e['name']}  ·  {e['label']}"
            value = e.get("value", "")[:120] + ("…" if len(e.get('value', '')) > 120 else "")
            self._card(
                self.apps_scroll,
                title,
                subtitle=t("startup_tab_apps"),
                value=value,
                enabled=e["enabled"],
                button_text=t("startup_toggle"),
                command=lambda ent=e: self._toggle(ent),
            )

        if not sv:
            self._card(self.services_scroll, t("startup_tab_services"), subtitle=t("stats_empty"))
        else:
            for s in sv:
                state = str(s.get("State", "")).strip() or "—"
                mode = str(s.get("StartMode", "")).strip() or "—"
                title = f"{s.get('Name','')}  ·  {state}"
                subtitle = s.get("DisplayName") or ""
                value = f"{mode}  |  {s.get('PathName','')}"
                self._card(self.services_scroll, title, subtitle=subtitle, value=value, enabled=state.lower() == "running")

        if not tk:
            self._card(self.tasks_scroll, t("startup_tab_tasks"), subtitle=t("stats_empty"))
        else:
            for task in tk:
                title = str(task.get("Name", "")).strip() or "Task"
                subtitle = str(task.get("Path", "")).strip()
                value = str(task.get("Actions", "")).strip()
                self._card(self.tasks_scroll, title, subtitle=subtitle, value=value, enabled=True)

    def _toggle(self, entry):
        if toggle_entry(entry):
            self.app.ui_post("log", f"{t('startup_title')}: {entry['name']}")
            self.refresh()
        else:
            messagebox.showerror(t("error"), t("startup_title"))

    def refresh_texts(self):
        for child in list(self.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass
        self._build()
