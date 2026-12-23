from __future__ import annotations

import shutil
from pathlib import Path

import customtkinter as ctk
from tkinter import filedialog, messagebox

from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, SectionCard
from utils.i18n import t
from utils.paths import THEMES_USER_DIR, WALLPAPERS_USER_DIR, THEMES_DIR, WALLPAPERS_DIR
from ui.theme import list_themes, theme_label_key


class ThemesPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._build()

    def _build(self):
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(1, weight=1)

        top = SectionCard(self, self.app.theme)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(12, 6))
        self.title_lbl = ctk.CTkLabel(top, text=t("themes_title"), text_color=self.app.theme.text, font=ctk.CTkFont(size=16, weight="bold"))
        self.title_lbl.pack(side="left", padx=14, pady=10)
        ActionButton(top, t("themes_open_folder"), self._open_theme_folder, self.app.theme, kind="ghost", width=180).pack(side="right", padx=6, pady=6)
        ActionButton(top, t("themes_import"), self._import_theme, self.app.theme, width=150).pack(side="right", padx=4, pady=6)

        self.left = ctk.CTkScrollableFrame(self, fg_color=self.app.theme.bg_card, corner_radius=12)
        self.left.grid(row=1, column=0, sticky="nsew", padx=(12, 6), pady=6)
        self.right = ctk.CTkScrollableFrame(self, fg_color=self.app.theme.bg_card, corner_radius=12)
        self.right.grid(row=1, column=1, sticky="nsew", padx=(6, 12), pady=6)

        self._build_left()
        self._build_right()

    def _build_left(self):
        self.left_title = ctk.CTkLabel(self.left, text=t("themes_builtin"), text_color=self.app.theme.text, font=ctk.CTkFont(size=14, weight="bold"))
        self.left_title.pack(anchor="w", padx=12, pady=(12, 8))
        for th in list_themes():
            card = SectionCard(self.left, self.app.theme)
            card.pack(fill="x", padx=8, pady=5)
            ctk.CTkLabel(card, text=t(theme_label_key(th.id)), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=12, pady=(10, 2))
            ctk.CTkLabel(card, text=th.id, text_color=self.app.theme.text_dim, font=ctk.CTkFont(size=10)).pack(anchor="w", padx=12, pady=(0, 8))
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=(0, 10))
            ActionButton(row, t("themes_apply"), lambda tid=th.id: self.app.apply_theme(tid), self.app.theme, width=120).pack(side="left")
            wp = WALLPAPERS_DIR / f"{th.id}.png"
            if wp.exists():
                ActionButton(row, t("wallpaper_apply"), lambda p=str(wp): self.app.set_wallpaper(p), self.app.theme, kind="ghost").pack(side="left", padx=8)

    def _build_right(self):
        self.right_title = ctk.CTkLabel(self.right, text=t("themes_custom"), text_color=self.app.theme.text, font=ctk.CTkFont(size=14, weight="bold"))
        self.right_title.pack(anchor="w", padx=12, pady=(12, 8))
        ctk.CTkLabel(self.right, text=t("themes_install_hint"), text_color=self.app.theme.text_dim, wraplength=430, justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        ActionButton(self.right, t("wallpaper_open_folder"), self._open_wallpaper_folder, self.app.theme, kind="ghost").pack(anchor="w", padx=12, pady=(0, 12))
        ActionButton(self.right, t("wallpaper_apply"), self._pick_wallpaper, self.app.theme, width=180).pack(anchor="w", padx=12, pady=(0, 12))

        ctk.CTkLabel(self.right, text=t("themes_copy_spec"), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=12, pady=(8, 4))
        spec = (
            "theme.json\n"
            "preview.png\n"
            "wallpaper.png\n"
            "icons/\n"
            "fonts/\n"
            "\n"
            "Preview: 1280x720\n"
            "Wallpaper: 3840x2160\n"
            "Icons: 64x64 or SVG"
        )
        self.spec_lbl = ctk.CTkTextbox(self.right, height=220, fg_color=self.app.theme.bg_input, border_width=1, border_color=self.app.theme.border, text_color=self.app.theme.text, font=ctk.CTkFont(size=11))
        self.spec_lbl.pack(fill="x", padx=12, pady=(0, 12))
        self.spec_lbl.insert("1.0", spec)
        self.spec_lbl.configure(state="disabled")

        self.wall_title = ctk.CTkLabel(self.right, text=t("themes_wallpapers"), text_color=self.app.theme.text, font=ctk.CTkFont(size=12, weight="bold"))
        self.wall_title.pack(anchor="w", padx=12, pady=(8, 4))
        self.wall_list = ctk.CTkScrollableFrame(self.right, fg_color=self.app.theme.bg_panel, height=260)
        self.wall_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.refresh_wallpapers()

    def refresh_wallpapers(self):
        for w in self.wall_list.winfo_children():
            w.destroy()
        paths = []
        for d in [WALLPAPERS_DIR, WALLPAPERS_USER_DIR]:
            if d.exists():
                paths.extend([p for p in d.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".bmp", ".webp")])
        if not paths:
            ctk.CTkLabel(self.wall_list, text="No wallpapers yet", text_color=self.app.theme.text_dim).pack(anchor="w", padx=10, pady=10)
            return
        for p in paths:
            row = SectionCard(self.wall_list, self.app.theme)
            row.pack(fill="x", padx=6, pady=4)
            ctk.CTkLabel(row, text=p.name, text_color=self.app.theme.text, font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=12, pady=(10, 2))
            ctk.CTkLabel(row, text=str(p), text_color=self.app.theme.text_dim, font=ctk.CTkFont(size=9), wraplength=420, justify="left").pack(anchor="w", padx=12, pady=(0, 8))
            rowb = ctk.CTkFrame(row, fg_color="transparent")
            rowb.pack(anchor="w", padx=12, pady=(0, 10))
            ActionButton(rowb, t("wallpaper_apply_button"), lambda fp=str(p): self.app.set_wallpaper(fp), self.app.theme, width=160).pack(side="left")

    def _open_theme_folder(self):
        THEMES_USER_DIR.mkdir(parents=True, exist_ok=True)
        self.app.open_folder(str(THEMES_USER_DIR))

    def _open_wallpaper_folder(self):
        WALLPAPERS_USER_DIR.mkdir(parents=True, exist_ok=True)
        self.app.open_folder(str(WALLPAPERS_USER_DIR))

    def _pick_wallpaper(self):
        p = filedialog.askopenfilename(title="Choose wallpaper", filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.webp")])
        if p:
            if self.app.set_wallpaper(p):
                messagebox.showinfo(t("done"), t("wallpaper_apply"))
            else:
                messagebox.showerror(t("error"), "Unable to apply wallpaper")

    def _import_theme(self):
        src = filedialog.askdirectory(title="Select theme folder")
        if not src:
            return
        srcp = Path(src)
        name = srcp.name
        dst = THEMES_USER_DIR / name
        try:
            if dst.exists():
                shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(srcp, dst)
            messagebox.showinfo(t("done"), f"Theme imported: {name}")
            self.app.refresh_theme_list()
        except Exception as e:
            messagebox.showerror(t("error"), str(e))

    def refresh_texts(self):
        self.title_lbl.configure(text=t("themes_title"))
        self.left_title.configure(text=t("themes_builtin"))
        self.right_title.configure(text=t("themes_custom"))
        self.wall_title.configure(text=t("themes_wallpapers"))
        self.spec_lbl.configure(state="normal")
        self.spec_lbl.delete("1.0", "end")
        self.spec_lbl.insert("1.0", "theme.json\npreview.png\nwallpaper.png\nicons/\nfonts/\n\nPreview: 1280x720\nWallpaper: 3840x2160\nIcons: 64x64 or SVG")
        self.spec_lbl.configure(state="disabled")
