"""
Страница Info: описание программы, гайд, предупреждение и ссылки.
Прямо зафиксировано, что SamuraiCleaner — НЕ антивирус.
"""
import webbrowser
import customtkinter as ctk

from ui.theme import (
    ACCENT,
    BG_CARD,
    BORDER,
    RED,
    TEXT,
    TEXT_DIM,
)
from ui.widgets import accent_btn, card, ghost_btn
from utils.i18n import t
from version import GITHUB_LABEL, GITHUB_URL, VERSION, WATERMARK


class InfoPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._build()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color=BG_CARD, corner_radius=12)
        sc.pack(fill="both", expand=True, padx=10, pady=10)

        # Водяной знак (постоянный элемент)
        wm = card(sc)
        wm.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(
            wm, text=f"⚔ {WATERMARK}",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=ACCENT,
        ).pack(anchor="w", padx=14, pady=(10, 2))
        ctk.CTkLabel(
            wm, text=f"{GITHUB_LABEL}  |  v{VERSION}",
            text_color=TEXT_DIM, font=ctk.CTkFont(size=11),
        ).pack(anchor="w", padx=14, pady=(0, 10))

        # Что такое SamuraiCleaner
        c1 = card(sc)
        c1.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(
            c1, text=t("info_what"),
            font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT,
        ).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(
            c1, text=t("info_what_text"),
            text_color=TEXT_DIM, justify="left", wraplength=900,
        ).pack(anchor="w", padx=14, pady=(0, 12))

        # Как пользоваться
        c2 = card(sc)
        c2.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(
            c2, text=t("info_how"),
            font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT,
        ).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(
            c2, text=t("info_how_text"),
            text_color=TEXT_DIM, justify="left", wraplength=900,
        ).pack(anchor="w", padx=14, pady=(0, 12))

        # Предупреждение
        c3 = ctk.CTkFrame(
            sc, corner_radius=12, fg_color="#2a0d17",
            border_width=2, border_color=RED,
        )
        c3.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(
            c3, text=f"⚠ {t('info_warning_title')}",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=RED,
        ).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(
            c3, text=t("info_warning_text"),
            text_color=TEXT, justify="left", wraplength=900,
        ).pack(anchor="w", padx=14, pady=(0, 12))

        # Кнопки GitHub
        c4 = card(sc)
        c4.pack(fill="x", padx=6, pady=6)
        accent_btn(
            c4, f"🔗 {t('info_github')}",
            lambda: webbrowser.open(GITHUB_URL), width=220,
        ).pack(side="left", padx=14, pady=12)
        ghost_btn(
            c4, GITHUB_LABEL,
            lambda: webbrowser.open(GITHUB_URL), width=260,
        ).pack(side="left", padx=6, pady=12)