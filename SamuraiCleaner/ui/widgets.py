"""
UI-компоненты: карточки, кнопки, бейджи, загрузочный оверлей.
"""
import math
import tkinter as tk
import customtkinter as ctk
from ui.theme import (
    ACCENT, ACCENT_HOVER, BG_CARD, BG_INPUT, BG_PANEL, BG_ROOT,
    BORDER, INFOGRAPHIC_PALETTE, RED, TEXT, TEXT_DIM, TEXT_MUTED,
)


def card(parent, **kw):
    return ctk.CTkFrame(
        parent, corner_radius=16, fg_color=BG_PANEL,
        border_width=1, border_color=BORDER, **kw
    )


def accent_btn(parent, text, command=None, **kw):
    kw.setdefault("height", 38)
    kw.setdefault("corner_radius", 10)
    kw.setdefault("font", ctk.CTkFont(size=12, weight="bold"))
    return ctk.CTkButton(
        parent, text=text, command=command, fg_color=ACCENT,
        hover_color=ACCENT_HOVER, text_color="#ffffff", **kw
    )


def ghost_btn(parent, text, command=None, **kw):
    kw.setdefault("height", 34)
    kw.setdefault("corner_radius", 8)
    return ctk.CTkButton(
        parent, text=text, command=command, fg_color=BG_CARD,
        hover_color="#30363d", text_color=TEXT,
        border_width=1, border_color=BORDER, **kw
    )


def danger_btn(parent, text, command=None, **kw):
    kw.setdefault("height", 38)
    kw.setdefault("corner_radius", 10)
    kw.setdefault("font", ctk.CTkFont(size=12, weight="bold"))
    return ctk.CTkButton(
        parent, text=text, command=command, fg_color="#3b0a18",
        hover_color="#5c1024", text_color="#ff8fa3",
        border_width=1, border_color=RED, **kw
    )


def badge(parent, text, color, text_color=None):
    return ctk.CTkLabel(
        parent, text=text, fg_color=color,
        text_color=text_color or "#ffffff",
        corner_radius=6, padx=8, pady=2,
        font=ctk.CTkFont(size=10, weight="bold")
    )


class SegmentedProgressBar(tk.Canvas):
    def __init__(self, parent, blocks=14, width=420, height=26, bg=BG_PANEL):
        super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0)
        self.blocks = blocks
        self.width = width
        self.height = height
        self.bg = bg
        self.progress = None
        self.head = 0
        self._pulse = 0
        self._draw()
        self._tick()

    def set_progress(self, value):
        self.progress = value
        self._draw()

    def _draw(self):
        self.delete("all")
        pad = 3
        gap = 3
        bw = (self.width - pad * 2 - gap * (self.blocks - 1)) / self.blocks
        bh = self.height - pad * 2
        self.create_rectangle(1, 1, self.width - 1, self.height - 1,
                              outline=BORDER, width=2, fill=BG_INPUT)
        if self.progress is None:
            filled = self.head
            active = self.head
        else:
            p = max(0.0, min(1.0, float(self.progress)))
            filled = int(p * self.blocks)
            active = filled if filled < self.blocks else -1
        for i in range(self.blocks):
            x0 = pad + i * (bw + gap)
            y0 = pad
            x1 = x0 + bw
            y1 = y0 + bh
            if self.progress is None:
                dist = (i - self.head) % self.blocks
                if dist == 0:
                    col = ACCENT_HOVER
                elif dist in (1, 2):
                    col = ACCENT
                else:
                    col = "#1e293b"
            else:
                if i < filled:
                    col = ACCENT
                elif i == active:
                    col = ACCENT_HOVER if (self._pulse // 2) % 2 == 0 else ACCENT
                else:
                    col = "#1e293b"
            self.create_rectangle(x0, y0, x1, y1, fill=col, outline="")

    def _tick(self):
        if not self.winfo_exists():
            return
        self._pulse += 1
        if self.progress is None:
            self.head = (self.head + 1) % self.blocks
            self._draw()
        elif self.progress < 1.0:
            self._draw()
        else:
            return
        self.after(110, self._tick)


class LoadingOverlay(ctk.CTkFrame):
    def __init__(self, parent, on_cancel=None):
        super().__init__(parent, fg_color=BG_ROOT, corner_radius=0)
        self.on_cancel = on_cancel
        self._visible = False
        self._build()

    def _build(self):
        self.box = ctk.CTkFrame(self, width=540, height=280, fg_color=BG_PANEL,
                                corner_radius=12, border_width=2, border_color=ACCENT)
        self.box.place(relx=0.5, rely=0.5, anchor="center")
        self.box.pack_propagate(False)
        self.box.grid_propagate(False)

        header = ctk.CTkFrame(self.box, height=36, corner_radius=0, fg_color=BG_CARD)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.hdr_lbl = ctk.CTkLabel(header, text="Loading...",
                                    font=ctk.CTkFont(size=12, weight="bold"),
                                    text_color=TEXT)
        self.hdr_lbl.pack(side="left", padx=14)
        self.close_btn = ctk.CTkButton(header, text="✕", width=32, height=26,
                                       fg_color="transparent", hover_color="#3b0a18",
                                       text_color=TEXT_DIM, command=self._cancel)
        self.close_btn.pack(side="right", padx=6)

        body = ctk.CTkFrame(self.box, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=14)

        self.title_lbl = ctk.CTkLabel(body, text="Loading...",
                                      font=ctk.CTkFont(size=20, weight="bold"),
                                      text_color=TEXT)
        self.title_lbl.pack(pady=(4, 4))

        self.sub_lbl = ctk.CTkLabel(body, text="", font=ctk.CTkFont(size=11),
                                    text_color=TEXT_DIM)
        self.sub_lbl.pack(pady=(0, 12))

        self.bar = SegmentedProgressBar(body, blocks=14, width=460, height=28, bg=BG_PANEL)
        self.bar.pack(pady=(0, 16))

        btns = ctk.CTkFrame(body, fg_color="transparent")
        btns.pack(fill="x", pady=(4, 0))

        self.cancel_btn = ctk.CTkButton(btns, text="Cancel", width=150, height=36,
                                        fg_color=BG_CARD, hover_color="#3b0a18",
                                        text_color=TEXT, border_width=1, border_color=RED,
                                        font=ctk.CTkFont(size=12, weight="bold"),
                                        command=self._cancel)
        self.cancel_btn.pack(side="right", expand=True, padx=6)

    def start(self, title="Loading...", sub="", progress=None):
        self.hdr_lbl.configure(text=title[:40])
        self.title_lbl.configure(text=title)
        self.sub_lbl.configure(text=sub)
        self.bar.set_progress(progress)
        self.cancel_btn.configure(state="normal", text="Cancel")
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lift()
        self._visible = True

    def update(self, title=None, sub=None, progress="keep"):
        if title is not None:
            self.hdr_lbl.configure(text=title[:40])
            self.title_lbl.configure(text=title)
        if sub is not None:
            self.sub_lbl.configure(text=sub)
        if progress != "keep":
            self.bar.set_progress(progress)

    def stop(self):
        self._visible = False
        self.place_forget()

    def _cancel(self):
        self.sub_lbl.configure(text="Cancel...")
        self.cancel_btn.configure(state="disabled", text="Cancelling...")
        if self.on_cancel:
            self.on_cancel()

class RadialChart(tk.Canvas):
    def __init__(self, parent, on_click=None, bg=BG_PANEL):
        super().__init__(parent, bg=bg, highlightthickness=0)
        self.on_click = on_click
        self.bg = bg
        self.items = []
        self.slices = []
        self.hover_idx = -1
        self.selected_idx = -1
        self.anim_t = 1.0
        self.anim_job = None
        self.center_title = "Total"
        self.center_size = "0 B"
        self.center_sub = ""
        self._last_path = None
        self._current_sweep = 1.0
        self.bind("<Configure>", lambda e: self._redraw())
        self.bind("<Motion>", self._on_motion)
        self.bind("<Button-1>", self._on_click_ev)

    def _fmt(self, n):
        n = float(n or 0)
        for u in ("B", "KB", "MB", "GB", "TB"):
            if n < 1024 or u == "TB":
                return f"{n:.1f} {u}"
            n /= 1024.0
        return f"{n:.0f} B"

    def _contrast(self, hex_color):
        try:
            h = hex_color.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
            return "#04090e" if lum > 0.62 else "#ffffff"
        except Exception:
            return "#ffffff"

    def set_data(self, items, total_size=0, path="", animate=False):
        raw = sorted(items, key=lambda x: x["size"], reverse=True)
        total = sum(x["size"] for x in raw) or 1
        main = []
        other_sz = 0
        other_cnt = 0
        for it in raw:
            if len(main) < 8 and (it["size"] / total) >= 0.025:
                main.append(dict(it))
            else:
                other_sz += it["size"]
                other_cnt += 1
        if other_sz > 0:
            main.append({"name": f"Other ({other_cnt})", "size": other_sz,
                         "path": "", "dir": False, "other": True})
        self.items = main
        tot = sum(x["size"] for x in main) or total_size
        self.center_title = "Total"
        self.center_size = self._fmt(tot)
        self.center_sub = path
        self.hover_idx = -1
        self.selected_idx = -1
        if animate or path != self._last_path:
            self._last_path = path
            self.anim_t = 0.0
            self._start_anim()
        else:
            self.anim_t = 1.0
            self._current_sweep = 1.0
            self._redraw()

    def _start_anim(self):
        if self.anim_job:
            try:
                self.after_cancel(self.anim_job)
            except Exception:
                pass
        self.anim_t = 0.0
        self._anim_step()

    def _anim_step(self):
        if not self.winfo_exists():
            return
        self.anim_t = min(1.0, self.anim_t + 0.10)
        self._current_sweep = 1 - (1 - self.anim_t) ** 3
        self._redraw()
        if self.anim_t < 1.0:
            self.anim_job = self.after(16, self._anim_step)
        else:
            self.anim_job = None

    def _redraw(self):
        self.delete("all")
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        if w < 80 or h < 80:
            self.after(60, self._redraw)
            return
        top_hud = 28
        legend_h = 54 if self.items else 0
        cx = w / 2
        cy = top_hud + (h - top_hud - legend_h) / 2
        R = min(w * 0.36, (h - top_hud - legend_h) * 0.44)
        if R < 30:
            return
        total = sum(x["size"] for x in self.items) or 1

        self.create_text(14, 14, anchor="w",
                         text=f"{self.center_title}: {self.center_size}",
                         fill=TEXT, font=("Consolas", 12, "bold"))
        if self.center_sub:
            p = self.center_sub
            if len(p) > 34:
                p = p[:14] + "…" + p[-18:]
            self.create_text(w - 14, 14, anchor="e", text=p,
                             fill=TEXT_DIM, font=("Consolas", 9))

        if not self.items:
            self.create_text(cx, cy, text="No data", fill=TEXT_DIM,
                             font=("Consolas", 11))
            return

        sweep = getattr(self, "_current_sweep", 1.0)
        cum = 0.0
        start_base = 90.0
        self.slices = []
        n = len(self.items)
        gap = 1.8 if n > 1 else 0.0

        for i, it in enumerate(self.items):
            frac = it["size"] / total
            full_ext = frac * 360.0
            ext = full_ext * sweep
            color = INFOGRAPHIC_PALETTE[i % len(INFOGRAPHIC_PALETTE)]
            if it.get("other"):
                color = "#4b5563"
            g = min(gap, ext * 0.25) if ext > 2 else 0
            s_deg = start_base - cum - ext + g / 2
            draw_ext = max(0.5, ext - g)
            is_hover = (i == self.hover_idx)
            is_sel = (i == self.selected_idx)
            r_use = R + (6 if is_hover else (3 if is_sel else 0))

            self.create_arc(cx - r_use - 1, cy - r_use - 1,
                            cx + r_use + 1, cy + r_use + 1,
                            start=s_deg, extent=draw_ext, style="pieslice",
                            fill="#060a0f", outline="")
            self.create_arc(cx - r_use, cy - r_use, cx + r_use, cy + r_use,
                            start=s_deg, extent=draw_ext, style="pieslice",
                            fill=color,
                            outline="#ffffff" if is_hover else self.bg,
                            width=2)

            self.slices.append({
                "idx": i, "start": s_deg, "extent": draw_ext,
                "item": it, "color": color
            })

            mid_ang = math.radians(s_deg + draw_ext / 2)
            if draw_ext >= 10 and R > 55:
                nr = r_use * 0.86
                nx = cx + nr * math.cos(mid_ang)
                ny = cy - nr * math.sin(mid_ang)
                self.create_text(nx, ny, text=f"{i + 1:02d}",
                                 fill=self._contrast(color),
                                 font=("Consolas", 10, "bold"))

            if draw_ext >= 24 and R >= 75:
                tr = r_use * 0.54
                tx = cx + tr * math.cos(mid_ang)
                ty = cy - tr * math.sin(mid_ang)
                nm = it["name"]
                if len(nm) > 13:
                    nm = nm[:12] + "…"
                txt = f"{nm}\n{self._fmt(it['size'])}"
                self.create_text(tx, ty, text=txt,
                                 fill=self._contrast(color),
                                 font=("Segoe UI", 8, "bold"),
                                 width=max(40, tr * 0.95), justify="center")

            cum += ext

        hole = R * 0.12
        self.create_oval(cx - hole, cy - hole, cx + hole, cy + hole,
                         fill=BG_PANEL, outline=BORDER, width=1)

        if 0 <= self.hover_idx < len(self.items):
            it = self.items[self.hover_idx]
            pct = it["size"] / total * 100
            self.create_text(cx, top_hud + 12,
                             text=f"{it['name']} — {self._fmt(it['size'])} ({pct:.1f}%)",
                             fill="#ffffff", font=("Segoe UI", 10, "bold"))

        if self.items and legend_h > 0:
            cols = 3
            cell_w = (w - 28) / cols
            y0 = h - legend_h + 6
            for i, it in enumerate(self.items[:9]):
                col_i = i % cols
                row_i = i // cols
                lx = 14 + col_i * cell_w
                ly = y0 + row_i * 16
                c = INFOGRAPHIC_PALETTE[i % len(INFOGRAPHIC_PALETTE)]
                if it.get("other"):
                    c = "#4b5563"
                self.create_rectangle(lx, ly + 3, lx + 9, ly + 12, fill=c, outline="")
                pct = it["size"] / total * 100
                nm = it["name"]
                if len(nm) > 14:
                    nm = nm[:13] + "…"
                self.create_text(lx + 14, ly + 2, anchor="nw",
                                 text=f"{i+1:02d} {nm} {pct:.0f}%",
                                 fill=TEXT_DIM, font=("Segoe UI", 8))

    def _hit_test(self, x, y):
        w, h = self.winfo_width(), self.winfo_height()
        top_hud = 28
        legend_h = 54 if self.items else 0
        cx = w / 2
        cy = top_hud + (h - top_hud - legend_h) / 2
        R = min(w * 0.36, (h - top_hud - legend_h) * 0.44)
        dx, dy = x - cx, cy - y
        dist = math.hypot(dx, dy)
        if dist > R + 8 or dist < R * 0.10:
            return -1
        ang = math.degrees(math.atan2(dy, dx)) % 360
        for s in self.slices:
            rel = (ang - s["start"]) % 360
            if rel <= s["extent"]:
                return s["idx"]
        return -1

    def _on_motion(self, ev):
        idx = self._hit_test(ev.x, ev.y)
        if idx != self.hover_idx:
            self.hover_idx = idx
            self._redraw()

    def _on_click_ev(self, ev):
        idx = self._hit_test(ev.x, ev.y)
        if idx < 0 or idx >= len(self.items):
            return
        self.selected_idx = idx
        self._redraw()
        if self.on_click:
            self.on_click(self.items[idx])