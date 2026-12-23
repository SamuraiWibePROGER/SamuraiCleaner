"""
Reusable UI widgets.
"""
from __future__ import annotations

import math
import tkinter as tk
from collections import deque

import customtkinter as ctk

from ui.theme import Theme
from utils.helpers import format_size


class SectionCard(ctk.CTkFrame):
    def __init__(self, parent, theme: Theme, **kwargs):
        super().__init__(
            parent,
            corner_radius=18,
            fg_color=theme.bg_panel,
            border_width=1,
            border_color=theme.border,
            **kwargs,
        )


class Badge(ctk.CTkLabel):
    def __init__(self, parent, text, bg, fg="#ffffff", **kwargs):
        super().__init__(
            parent,
            text=text,
            fg_color=bg,
            text_color=fg,
            corner_radius=999,
            padx=10,
            pady=4,
            font=ctk.CTkFont(size=10, weight="bold"),
            **kwargs,
        )


class ActionButton(ctk.CTkButton):
    def __init__(
        self,
        parent,
        text,
        command=None,
        theme: Theme | None = None,
        kind: str = "primary",
        **kwargs,
    ):
        theme = theme or Theme(
            "tmp", "tmp", "dark", "#000", "#000", "#000", "#000", "#000", "#000", "#fff", "#fff", "#fff", "#fff", "#fff", "#fff", "#fff", "#fff", "#fff", "#000", "#000", "#000"
        )
        fg = theme.accent
        hover = theme.accent_2
        txt = "#071019" if theme.appearance == "light" else "#071019"
        if kind == "ghost":
            fg = theme.bg_card
            hover = theme.border
            txt = theme.text
        elif kind == "danger":
            fg = theme.danger
            hover = theme.warning
        elif kind == "success":
            fg = theme.success
            hover = theme.accent
        kwargs.setdefault("height", 38)
        kwargs.setdefault("corner_radius", 12)
        kwargs.setdefault("font", ctk.CTkFont(size=12, weight="bold"))
        super().__init__(
            parent,
            text=text,
            command=command,
            fg_color=fg,
            hover_color=hover,
            text_color=txt,
            **kwargs,
        )


class Sparkline(tk.Canvas):
    def __init__(self, parent, theme: Theme, width=320, height=96, **kwargs):
        kwargs.setdefault("bg", theme.bg_card)
        kwargs.setdefault("highlightthickness", 0)
        kwargs.setdefault("bd", 0)
        super().__init__(
            parent,
            width=width,
            height=height,
            **kwargs,
        )
        self.theme = theme
        self._width = width
        self._height = height
        self._values = deque(maxlen=60)
        self.bind("<Configure>", self._on_configure)
        self._redraw()

    def set_theme(self, theme: Theme):
        self.theme = theme
        self.configure(bg=theme.bg_card)
        self._redraw()

    def set_values(self, values):
        self._values.clear()
        for v in values:
            try:
                self._values.append(float(v))
            except Exception:
                self._values.append(0.0)
        self._redraw()

    def push(self, value):
        try:
            self._values.append(float(value))
        except Exception:
            self._values.append(0.0)
        self._redraw()

    def _on_configure(self, _event):
        self._width = max(2, self.winfo_width())
        self._height = max(2, self.winfo_height())
        self._redraw()

    def _redraw(self):
        if not self.winfo_exists():
            return
        self.delete("all")

        w = max(2, self._width)
        h = max(2, self._height)

        self.create_rectangle(1, 1, w - 1, h - 1, outline=self.theme.border, width=1, fill=self.theme.bg_card)

        if len(self._values) < 2:
            self.create_text(w / 2, h / 2, text="—", fill=self.theme.text_muted, font=("Segoe UI", 10, "bold"))
            return

        values = list(self._values)
        vmin = min(values)
        vmax = max(values)
        if abs(vmax - vmin) < 1e-6:
            vmax = vmin + 1.0

        pad_x = 10
        pad_y = 10
        chart_w = w - pad_x * 2
        chart_h = h - pad_y * 2

        pts = []
        for i, val in enumerate(values):
            x = pad_x + (chart_w * i) / (len(values) - 1)
            y = pad_y + chart_h - ((val - vmin) / (vmax - vmin)) * chart_h
            pts.extend([x, y])

        area = [pad_x, h - pad_y] + pts + [pad_x + chart_w, h - pad_y]
        self.create_polygon(area, fill=self.theme.glow, outline="")
        self.create_line(*pts, fill=self.theme.chart, width=2.5, smooth=True, splinesteps=36)
        self.create_oval(pts[-2] - 3, pts[-1] - 3, pts[-2] + 3, pts[-1] + 3, fill=self.theme.chart, outline="")
        self.create_oval(pts[0] - 3, pts[1] - 3, pts[0] + 3, pts[1] + 3, fill=self.theme.chart, outline="")


class HealthRing(tk.Canvas):
    def __init__(self, parent, theme: Theme, size=240, **kwargs):
        kwargs.setdefault("bg", theme.bg_panel)
        kwargs.setdefault("highlightthickness", 0)
        kwargs.setdefault("bd", 0)
        super().__init__(
            parent,
            width=size,
            height=size,
            **kwargs,
        )
        self.theme = theme
        self._size = size
        self._value = 100.0
        self._target = 100.0
        self._subtitle = "SYSTEM HEALTH"
        self._anim_job = None
        self.bind("<Configure>", self._on_configure)
        self._redraw()

    def set_theme(self, theme: Theme):
        self.theme = theme
        self.configure(bg=theme.bg_panel)
        self._redraw()

    def set_value(self, value, subtitle=None):
        self._target = max(0.0, min(100.0, float(value)))
        if subtitle is not None:
            self._subtitle = subtitle
        self._animate()

    def _animate(self):
        diff = self._target - self._value
        if abs(diff) < 0.2:
            self._value = self._target
            self._redraw()
            return
        self._value += diff * 0.18
        self._redraw()
        self._anim_job = self.after(16, self._animate)

    def _on_configure(self, _event):
        self._size = min(self.winfo_width(), self.winfo_height())
        self._redraw()

    def _ring_color(self, v):
        if v >= 85:
            return self.theme.success
        if v >= 65:
            return self.theme.accent
        if v >= 40:
            return self.theme.warning
        return self.theme.danger

    def _redraw(self):
        if not self.winfo_exists():
            return

        self.delete("all")
        s = max(120, self._size)
        pad = 16
        cx = s / 2
        cy = s / 2
        thickness = max(14, int(s * 0.08))

        self.create_arc(
            pad,
            pad,
            s - pad,
            s - pad,
            start=90,
            extent=359.9,
            style="arc",
            outline=self.theme.border,
            width=thickness,
        )

        extent = -359.9 * (self._value / 100.0)
        self.create_arc(
            pad,
            pad,
            s - pad,
            s - pad,
            start=90,
            extent=extent,
            style="arc",
            outline=self._ring_color(self._value),
            width=thickness,
        )

        inner_pad = pad + thickness * 0.78
        self.create_oval(
            inner_pad,
            inner_pad,
            s - inner_pad,
            s - inner_pad,
            fill=self.theme.bg_panel,
            outline=self.theme.border,
            width=1,
        )

        score = f"{int(round(self._value))}"
        self.create_text(
            cx,
            cy - 14,
            text=score,
            fill=self.theme.text,
            font=("Segoe UI", max(24, int(s * 0.16)), "bold"),
        )
        self.create_text(
            cx,
            cy + 16,
            text="%  •  " + self._subtitle,
            fill=self.theme.text_dim,
            font=("Segoe UI", max(9, int(s * 0.05))),
        )


class MetricCard(ctk.CTkFrame):
    def __init__(self, parent, theme: Theme, title, accent=None, **kwargs):
        super().__init__(
            parent,
            corner_radius=16,
            fg_color=theme.bg_panel,
            border_width=1,
            border_color=theme.border,
            **kwargs,
        )
        self.theme = theme
        self.title = title
        self.accent = accent or theme.accent
        self.grid_columnconfigure(0, weight=1)

        self.title_lbl = ctk.CTkLabel(
            self,
            text=title,
            text_color=theme.text_dim,
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.title_lbl.grid(row=0, column=0, sticky="w", padx=12, pady=(10, 0))

        self.value_lbl = ctk.CTkLabel(
            self,
            text="—",
            text_color=theme.text,
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        self.value_lbl.grid(row=1, column=0, sticky="w", padx=12, pady=(2, 0))

        self.sub_lbl = ctk.CTkLabel(
            self,
            text="",
            text_color=theme.text_muted,
            font=ctk.CTkFont(size=10),
        )
        self.sub_lbl.grid(row=2, column=0, sticky="w", padx=12, pady=(0, 6))

        self.spark = Sparkline(self, theme, width=280, height=88)
        self.spark.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 8))

    def set_theme(self, theme: Theme):
        self.theme = theme
        self.configure(fg_color=theme.bg_panel, border_color=theme.border)
        self.title_lbl.configure(text_color=theme.text_dim)
        self.value_lbl.configure(text_color=theme.text)
        self.sub_lbl.configure(text_color=theme.text_muted)
        self.spark.set_theme(theme)

    def set_data(self, value_text, subtitle="", spark_value=None):
        self.value_lbl.configure(text=value_text)
        self.sub_lbl.configure(text=subtitle)
        if spark_value is not None:
            self.spark.push(spark_value)


class RadialChart(tk.Canvas):
    def __init__(self, parent, theme: Theme, on_click=None, **kwargs):
        kwargs.setdefault("bg", theme.bg_panel)
        kwargs.setdefault("highlightthickness", 0)
        kwargs.setdefault("bd", 0)
        super().__init__(
            parent,
            **kwargs,
        )
        self.theme = theme
        self.on_click = on_click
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

    def set_theme(self, theme: Theme):
        self.theme = theme
        self.configure(bg=theme.bg_panel)
        self._redraw()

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
            main.append({"name": f"Other ({other_cnt})", "size": other_sz, "path": "", "dir": False, "other": True})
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

        self.create_text(14, 14, anchor="w", text=f"{self.center_title}: {self.center_size}",
                         fill=self.theme.text, font=("Consolas", 12, "bold"))
        if self.center_sub:
            p = self.center_sub
            if len(p) > 34:
                p = p[:14] + "…" + p[-18:]
            self.create_text(w - 14, 14, anchor="e", text=p, fill=self.theme.text_dim, font=("Consolas", 9))

        if not self.items:
            self.create_text(cx, cy, text="No data", fill=self.theme.text_dim, font=("Consolas", 11))
            return

        sweep = getattr(self, "_current_sweep", 1.0)
        cum = 0.0
        start_base = 90.0
        self.slices = []
        n = len(self.items)
        gap = 1.8 if n > 1 else 0.0

        from ui.theme import THEMES  # local import to avoid cycles
        palette = [self.theme.chart, self.theme.accent, self.theme.success, self.theme.warning,
                   self.theme.danger, self.theme.accent_2, "#bc8cff", "#56d364", "#e3b341", "#ff7b72"]

        for i, it in enumerate(self.items):
            frac = it["size"] / total
            full_ext = frac * 360.0
            ext = full_ext * sweep
            color = palette[i % len(palette)]
            if it.get("other"):
                color = "#4b5563"
            g = min(gap, ext * 0.25) if ext > 2 else 0
            s_deg = start_base - cum - ext + g / 2
            draw_ext = max(0.5, ext - g)
            is_hover = (i == self.hover_idx)
            is_sel = (i == self.selected_idx)
            r_use = R + (6 if is_hover else (3 if is_sel else 0))

            self.create_arc(cx - r_use - 1, cy - r_use - 1, cx + r_use + 1, cy + r_use + 1,
                            start=s_deg, extent=draw_ext, style="pieslice",
                            fill=self.theme.bg_root, outline="")
            self.create_arc(cx - r_use, cy - r_use, cx + r_use, cy + r_use,
                            start=s_deg, extent=draw_ext, style="pieslice",
                            fill=color, outline="#ffffff" if is_hover else self.theme.bg_panel, width=2)

            self.slices.append({
                "idx": i, "start": s_deg, "extent": draw_ext, "item": it, "color": color
            })

            mid_ang = math.radians(s_deg + draw_ext / 2)
            if draw_ext >= 10 and R > 55:
                nr = r_use * 0.86
                nx = cx + nr * math.cos(mid_ang)
                ny = cy - nr * math.sin(mid_ang)
                self.create_text(nx, ny, text=f"{i + 1:02d}", fill=self._contrast(color),
                                 font=("Consolas", 10, "bold"))

            if draw_ext >= 24 and R >= 75:
                tr = r_use * 0.54
                tx = cx + tr * math.cos(mid_ang)
                ty = cy - tr * math.sin(mid_ang)
                nm = it["name"]
                if len(nm) > 13:
                    nm = nm[:12] + "…"
                txt = f"{nm}\n{self._fmt(it['size'])}"
                self.create_text(tx, ty, text=txt, fill=self._contrast(color),
                                 font=("Segoe UI", 8, "bold"), width=max(40, tr * 0.95), justify="center")

            cum += ext

        hole = R * 0.12
        self.create_oval(cx - hole, cy - hole, cx + hole, cy + hole, fill=self.theme.bg_panel, outline=self.theme.border, width=1)

        if 0 <= self.hover_idx < len(self.items):
            it = self.items[self.hover_idx]
            pct = it["size"] / total * 100
            self.create_text(cx, top_hud + 12,
                             text=f"{it['name']} — {self._fmt(it['size'])} ({pct:.1f}%)",
                             fill=self.theme.text, font=("Segoe UI", 10, "bold"))

        if self.items and legend_h > 0:
            cols = 3
            cell_w = (w - 28) / cols
            y0 = h - legend_h + 6
            for i, it in enumerate(self.items[:9]):
                col_i = i % cols
                row_i = i // cols
                lx = 14 + col_i * cell_w
                ly = y0 + row_i * 16
                c = palette[i % len(palette)]
                if it.get("other"):
                    c = "#4b5563"
                self.create_rectangle(lx, ly + 3, lx + 9, ly + 12, fill=c, outline="")
                pct = it["size"] / total * 100
                nm = it["name"]
                if len(nm) > 14:
                    nm = nm[:13] + "…"
                self.create_text(lx + 14, ly + 2, anchor="nw",
                                 text=f"{i+1:02d} {nm} {pct:.0f}%",
                                 fill=self.theme.text_dim, font=("Segoe UI", 8))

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



class TopMostWidget(ctk.CTkToplevel):
    def __init__(self, app, theme: Theme, metrics=("cpu", "gpu", "ram", "disk", "net", "temp")):
        super().__init__(app)
        self.app = app
        self.theme = theme
        self.metrics = list(metrics)
        self.alpha = float(app.cfg.get("widget_alpha", 0.88))
        self.compact = bool(app.cfg.get("widget_compact", True))
        self.attributes("-topmost", True)
        self.attributes("-alpha", max(0.28, min(1.0, self.alpha)))
        self.title("Samurai Widget")
        self.geometry("420x150" if self.compact else "320x250")
        self.resizable(False, False)
        self.overrideredirect(True)
        self.configure(fg_color=theme.bg_root)
        self._drag_offset = (0, 0)
        self._metric_labels = {}
        self._metric_title_labels = {}
        self._build()

    def _build(self):
        self.panel = ctk.CTkFrame(
            self,
            fg_color=self.theme.bg_panel,
            corner_radius=18,
            border_width=1,
            border_color=self.theme.border,
        )
        self.panel.pack(fill="both", expand=True, padx=8, pady=8)
        self.panel.grid_columnconfigure(0, weight=1)
        self.panel.grid_columnconfigure(1, weight=1)

        self.header = ctk.CTkFrame(self.panel, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(8, 4))
        self.header.grid_columnconfigure(1, weight=1)

        self.title_lbl = ctk.CTkLabel(
            self.header,
            text="SAMURAI PC GUARDIAN",
            text_color=self.theme.text,
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.title_lbl.grid(row=0, column=0, sticky="w")

        self.close_btn = ctk.CTkButton(
            self.header,
            text="×",
            width=22,
            height=22,
            corner_radius=999,
            fg_color=self.theme.bg_card,
            hover_color=self.theme.danger,
            text_color=self.theme.text,
            command=self.destroy,
        )
        self.close_btn.grid(row=0, column=2, sticky="e")

        self.sub_lbl = ctk.CTkLabel(
            self.panel,
            text="LIVE MONITORING",
            text_color=self.theme.text_dim,
            font=ctk.CTkFont(size=9, weight="bold"),
        )
        self.sub_lbl.grid(row=1, column=0, columnspan=2, sticky="w", padx=12, pady=(0, 8))

        self.body = ctk.CTkFrame(self.panel, fg_color="transparent")
        self.body.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=(0, 10))
        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_columnconfigure(1, weight=1)
        self.body.grid_columnconfigure(2, weight=1)

        self._build_metric_cards()

        self.bind("<ButtonPress-1>", self._start_move)
        self.bind("<B1-Motion>", self._move)
        for w in (self.panel, self.header, self.sub_lbl, self.title_lbl, self.body):
            w.bind("<ButtonPress-1>", self._start_move, add="+")
            w.bind("<B1-Motion>", self._move, add="+")

    def _build_metric_cards(self):
        for child in list(self.body.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass
        self._metric_labels.clear()
        self._metric_title_labels.clear()

        # Compact bar: 2 rows x 3 columns; if less metrics, the cards simply fill available cells.
        layout = list(self.metrics)[:6]
        while len(layout) < 6:
            layout.append(None)

        for idx, metric in enumerate(layout):
            if metric is None:
                continue
            row = idx // 3
            col = idx % 3
            card = ctk.CTkFrame(
                self.body,
                fg_color=self.theme.bg_card,
                corner_radius=14,
                border_width=1,
                border_color=self.theme.border,
            )
            card.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
            card.grid_columnconfigure(0, weight=1)

            title = ctk.CTkLabel(
                card,
                text=self._metric_title(metric),
                text_color=self.theme.text_dim,
                font=ctk.CTkFont(size=9, weight="bold"),
            )
            title.pack(anchor="w", padx=10, pady=(8, 0))

            value = ctk.CTkLabel(
                card,
                text="—",
                text_color=self.theme.text,
                font=ctk.CTkFont(size=14, weight="bold"),
            )
            value.pack(anchor="w", padx=10, pady=(1, 6))
            self._metric_title_labels[metric] = title
            self._metric_labels[metric] = value

    def _metric_title(self, metric):
        return {
            "cpu": "CPU",
            "gpu": "GPU",
            "ram": "RAM",
            "disk": "DISK",
            "net": "NET",
            "temp": "TEMP",
        }.get(metric, metric.upper())

    def set_theme(self, theme: Theme):
        self.theme = theme
        self.configure(fg_color=theme.bg_root)
        self.panel.configure(fg_color=theme.bg_panel, border_color=theme.border)
        self.header.configure(fg_color="transparent")
        self.title_lbl.configure(text_color=theme.text)
        self.sub_lbl.configure(text_color=theme.text_dim)
        self.close_btn.configure(fg_color=theme.bg_card, hover_color=theme.danger, text_color=theme.text)
        for metric, lbl in self._metric_title_labels.items():
            try:
                lbl.configure(text_color=theme.text_dim)
            except Exception:
                pass
        for metric, lbl in self._metric_labels.items():
            try:
                lbl.configure(text_color=theme.text)
            except Exception:
                pass
        for child in self.body.winfo_children():
            try:
                child.configure(fg_color=theme.bg_card, border_color=theme.border)
            except Exception:
                pass

    def _start_move(self, event):
        try:
            self._drag_offset = (event.x_root - self.winfo_x(), event.y_root - self.winfo_y())
        except Exception:
            self._drag_offset = (0, 0)

    def _move(self, event):
        try:
            x = event.x_root - self._drag_offset[0]
            y = event.y_root - self._drag_offset[1]
            self.geometry(f"+{x}+{y}")
        except Exception:
            pass

    def update_metrics(self, snap: dict, formatter=None):
        formatter = formatter or (lambda x: str(x))
        cpu = snap["cpu"]["usage"]
        gpu = snap["gpu"].get("usage")
        gpu_name = snap["gpu"].get("name") or "GPU"
        gpu_vram = snap["gpu"].get("vram_total_mb")
        gpu_vram_used = snap["gpu"].get("vram_used_mb")
        ram = snap["ram"]["percent"]
        disk = snap["disk"]["percent"]
        net = snap["net"]["recv_mb_s"] + snap["net"]["send_mb_s"]
        temp = snap["cpu"].get("temp")

        mapping = {
            "cpu": f"{cpu:.0f}% {('• '+str(temp)+'°C') if temp else ''}",
            "gpu": (
                f"{float(gpu):.0f}%"
                + (f" • {gpu_vram_used:.0f}/{gpu_vram:.0f} MB" if gpu is not None and gpu_vram and gpu_vram_used is not None else "")
                if gpu is not None
                else (gpu_name if gpu_name else "—")
            ),
            "ram": f"{ram:.0f}%",
            "disk": f"{disk:.0f}%",
            "net": f"{net:.1f} MB/s",
            "temp": f"{('—' if temp is None else str(temp)+'°C')}",
        }
        for key, lbl in self._metric_labels.items():
            lbl.configure(text=mapping.get(key, f"{key.upper()}: —"))
