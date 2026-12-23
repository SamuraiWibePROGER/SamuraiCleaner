from __future__ import annotations

import customtkinter as ctk

from core.monitoring import snapshot
from ui.pages.base_page import BasePage
from ui.widgets import MetricCard, SectionCard
from utils.i18n import t


class MonitoringPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._build()
        self._tick()

    def _build(self):
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(1, weight=1)
        top = SectionCard(self, self.app.theme)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(12, 6))
        self.title_lbl = ctk.CTkLabel(top, text=t("monitoring_title"), text_color=self.app.theme.text, font=ctk.CTkFont(size=16, weight="bold"))
        self.title_lbl.pack(side="left", padx=14, pady=10)
        self.live_lbl = ctk.CTkLabel(top, text=t("monitoring_live"), text_color=self.app.theme.text_dim)
        self.live_lbl.pack(side="right", padx=14, pady=10)

        self.cpu = MetricCard(self, self.app.theme, "CPU", self.app.theme.chart)
        self.cpu.grid(row=1, column=0, sticky="nsew", padx=(12, 6), pady=6)
        self.gpu = MetricCard(self, self.app.theme, "GPU", self.app.theme.accent)
        self.gpu.grid(row=1, column=1, sticky="nsew", padx=(6, 12), pady=6)
        self.ram = MetricCard(self, self.app.theme, "RAM", self.app.theme.success)
        self.ram.grid(row=2, column=0, sticky="nsew", padx=(12, 6), pady=6)
        self.disk = MetricCard(self, self.app.theme, "DISK", self.app.theme.warning)
        self.disk.grid(row=2, column=1, sticky="nsew", padx=(6, 12), pady=6)

    def _tick(self):
        try:
            snap = snapshot()
            self.cpu.set_data(f"{snap['cpu']['usage']:.0f}%", f"{snap['cpu']['freq_mhz'] or '—'} MHz • {snap['cpu'].get('temp') or '—'}°C", snap['cpu']['usage'])
            gpu = snap['gpu']
            if gpu.get("available"):
                name = gpu.get('name') or 'GPU'
                usage = gpu.get("usage")
                temp = gpu.get("temp")
                vram = gpu.get("vram_total_mb")
                if usage is not None:
                    self.gpu.set_data(f"{float(usage):.0f}%", f"{temp or '—'}°C • {name}", float(usage))
                else:
                    subtitle = f"{int(vram)} MB VRAM" if vram else t("gpu_unavailable")
                    self.gpu.set_data(name, subtitle, 0)
            else:
                self.gpu.set_data("—", t("gpu_unavailable"), 0)
            self.ram.set_data(f"{snap['ram']['used_gb']:.1f} GB", f"{snap['ram']['percent']:.0f}% • {snap['ram']['available_gb']:.1f} GB free", snap['ram']['percent'])
            self.disk.set_data(f"{snap['disk']['percent']:.0f}%", f"{snap['disk']['free_gb']:.1f} GB free", snap['disk']['percent'])
        except Exception:
            pass
        self.after(max(500, int(self.app.cfg.get("monitor_interval_ms", 1500))), self._tick)

    def refresh_texts(self):
        self.title_lbl.configure(text=t("monitoring_title"))
        self.live_lbl.configure(text=t("monitoring_live"))
