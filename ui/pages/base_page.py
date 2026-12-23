from __future__ import annotations

import customtkinter as ctk


class BasePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app

    def refresh_theme(self):
        pass

    def refresh_texts(self):
        pass

    def on_show(self):
        pass
