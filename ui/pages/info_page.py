from __future__ import annotations

import customtkinter as ctk

from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.i18n import t
from version import GITHUB_LABEL, GITHUB_URL, VERSION, WATERMARK


class InfoPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._build()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color=self.app.theme.bg_card, corner_radius=12)
        sc.pack(fill="both", expand=True, padx=10, pady=10)

        wm = SectionCard(sc, self.app.theme)
        wm.pack(fill="x", padx=6, pady=6)
        self.logo = ctk.CTkLabel(wm, text=f"⚔ {WATERMARK}", font=ctk.CTkFont(size=18, weight="bold"), text_color=self.app.theme.accent)
        self.logo.pack(anchor="w", padx=14, pady=(10, 2))
        self.meta = ctk.CTkLabel(wm, text=f"{GITHUB_LABEL}  |  v{VERSION}", text_color=self.app.theme.text_dim, font=ctk.CTkFont(size=11))
        self.meta.pack(anchor="w", padx=14, pady=(0, 10))

        c1 = SectionCard(sc, self.app.theme)
        c1.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c1, text=t("info_what"), font=ctk.CTkFont(size=14, weight="bold"), text_color=self.app.theme.text).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(c1, text=t("info_what_text"), text_color=self.app.theme.text_dim, justify="left", wraplength=950).pack(anchor="w", padx=14, pady=(0, 12))

        c2 = SectionCard(sc, self.app.theme)
        c2.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c2, text=t("info_how"), font=ctk.CTkFont(size=14, weight="bold"), text_color=self.app.theme.text).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(c2, text=t("info_how_text"), text_color=self.app.theme.text_dim, justify="left", wraplength=950).pack(anchor="w", padx=14, pady=(0, 12))

        c3 = ctk.CTkFrame(sc, corner_radius=12, fg_color=self.app.theme.danger, border_width=2, border_color=self.app.theme.warning)
        c3.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(c3, text=f"⚠ {t('info_warning_title')}", font=ctk.CTkFont(size=14, weight="bold"), text_color="#ffffff").pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(c3, text=t("info_warning_text"), text_color="#ffffff", justify="left", wraplength=950).pack(anchor="w", padx=14, pady=(0, 12))

        c4 = SectionCard(sc, self.app.theme)
        c4.pack(fill="x", padx=6, pady=6)
        ActionButton(c4, f"🔗 {t('info_github')}", lambda: self.app.open_url(GITHUB_URL), self.app.theme, width=220).pack(side="left", padx=14, pady=12)
        ActionButton(c4, GITHUB_LABEL, lambda: self.app.open_url(GITHUB_URL), self.app.theme, kind="ghost", width=260).pack(side="left", padx=6, pady=12)

    def refresh_texts(self):
        self.logo.configure(text=f"⚔ {WATERMARK}")
        self.meta.configure(text=f"{GITHUB_LABEL}  |  v{VERSION}")
