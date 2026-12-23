from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.i18n import t


class GameModePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.enabled = False
        self._build()

    def _build(self):
        card = SectionCard(self, self.app.theme)
        card.pack(fill="both", expand=True, padx=12, pady=12)
        self.title_lbl = ctk.CTkLabel(card, text=t("gaming_mode_title"), text_color=self.app.theme.text, font=ctk.CTkFont(size=20, weight="bold"))
        self.title_lbl.pack(anchor="w", padx=16, pady=(16, 8))
        self.desc_lbl = ctk.CTkLabel(card, text=t("gaming_mode_desc"), text_color=self.app.theme.text_dim, wraplength=900, justify="left")
        self.desc_lbl.pack(anchor="w", padx=16, pady=(0, 18))
        self.state_lbl = ctk.CTkLabel(card, text="OFF", text_color=self.app.theme.danger, font=ctk.CTkFont(size=42, weight="bold"))
        self.state_lbl.pack(anchor="center", pady=(20, 20))
        self.btn = ActionButton(card, t("gaming_mode_on"), self.toggle, self.app.theme, width=220)
        self.btn.pack(anchor="center", pady=6)

    def toggle(self):
        self.enabled = not self.enabled
        if self.enabled:
            self.state_lbl.configure(text="ON", text_color=self.app.theme.success)
            self.btn.configure(text=t("gaming_mode_off"))
            self.app.ui_post("log", "Gaming mode enabled")
        else:
            self.state_lbl.configure(text="OFF", text_color=self.app.theme.danger)
            self.btn.configure(text=t("gaming_mode_on"))
            self.app.ui_post("log", "Gaming mode disabled")
        messagebox.showinfo(t("gaming_mode_title"), t("ready"))

    def refresh_texts(self):
        self.title_lbl.configure(text=t("gaming_mode_title"))
        self.desc_lbl.configure(text=t("gaming_mode_desc"))
        self.btn.configure(text=t("gaming_mode_off" if self.enabled else "gaming_mode_on"))
