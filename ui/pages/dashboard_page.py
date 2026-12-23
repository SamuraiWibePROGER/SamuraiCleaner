from __future__ import annotations

import customtkinter as ctk
from tkinter import ttk

from core.monitoring import snapshot
from ui.pages.base_page import BasePage
from ui.widgets import ActionButton, Badge, HealthRing, MetricCard, SectionCard, Sparkline
from utils.helpers import format_size
from utils.i18n import t


class DashboardPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        try:
            self._snap = snapshot()
        except Exception:
            self._snap = {
                'cpu': {'usage': 0.0, 'freq_mhz': None, 'temp': None},
                'ram': {'percent': 0.0, 'used_gb': 0.0, 'available_gb': 0.0},
                'disk': {'percent': 0.0, 'free_gb': 0.0},
                'gpu': {'usage': None, 'available': False},
                'net': {'send_mb_s': 0.0, 'recv_mb_s': 0.0},
                'uptime_text': '—',
                'system': '—',
                'top_processes': [],
                'history': {'cpu': [], 'ram': [], 'disk': [], 'gpu': [], 'net_tx': [], 'net_rx': []},
            }
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.hero = SectionCard(self, self.app.theme)
        self.hero.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
        self.hero.grid_columnconfigure(0, weight=3)
        self.hero.grid_columnconfigure(1, weight=2)

        left = ctk.CTkFrame(self.hero, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
        left.grid_columnconfigure(0, weight=1)

        self.chip = Badge(left, t("system_online"), self.app.theme.success, fg="#081018")
        self.chip.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.hero_title = ctk.CTkLabel(
            left,
            text=t("dashboard_title"),
            text_color=self.app.theme.text,
            font=ctk.CTkFont(size=30, weight="bold"),
        )
        self.hero_title.grid(row=1, column=0, sticky="w")

        self.hero_sub = ctk.CTkLabel(
            left,
            text=t("dashboard_subtitle"),
            text_color=self.app.theme.text_dim,
            font=ctk.CTkFont(size=14),
        )
        self.hero_sub.grid(row=2, column=0, sticky="w", pady=(2, 8))

        self.hero_info = ctk.CTkLabel(
            left,
            text=t("dashboard_info"),
            text_color=self.app.theme.text_muted,
            font=ctk.CTkFont(size=11),
        )
        self.hero_info.grid(row=3, column=0, sticky="w", pady=(0, 10))

        quick_row = ctk.CTkFrame(left, fg_color="transparent")
        quick_row.grid(row=4, column=0, sticky="w", pady=(4, 0))
        ActionButton(quick_row, t("menu_cleaner"), command=lambda: self.app.show_page("cleaner"), theme=self.app.theme, width=120).pack(side="left", padx=(0, 8))
        ActionButton(quick_row, t("menu_monitoring"), command=lambda: self.app.show_page("monitoring"), theme=self.app.theme, kind="ghost", width=120).pack(side="left", padx=8)
        ActionButton(quick_row, t("menu_themes"), command=lambda: self.app.show_page("themes"), theme=self.app.theme, kind="ghost", width=120).pack(side="left", padx=8)

        right = SectionCard(self.hero, self.app.theme)
        right.grid(row=0, column=1, sticky="nsew", padx=14, pady=14)
        right.grid_columnconfigure(0, weight=1)

        self.ring = HealthRing(right, self.app.theme, size=228)
        self.ring.grid(row=0, column=0, sticky="n", pady=(10, 4))
        self.health_lbl = ctk.CTkLabel(right, text="100 / 100", text_color=self.app.theme.text, font=ctk.CTkFont(size=22, weight="bold"))
        self.health_lbl.grid(row=1, column=0, sticky="n", pady=(2, 0))
        self.health_sub = ctk.CTkLabel(right, text=t("health_good"), text_color=self.app.theme.text_dim, font=ctk.CTkFont(size=11))
        self.health_sub.grid(row=2, column=0, sticky="n", pady=(0, 12))

        info_row = ctk.CTkFrame(right, fg_color="transparent")
        info_row.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 12))
        info_row.grid_columnconfigure((0, 1), weight=1)

        self.uptime_box = ctk.CTkLabel(
            info_row, text=f"{t('uptime')}\n—", justify="center",
            fg_color=self.app.theme.bg_input, corner_radius=12,
            border_width=1, border_color=self.app.theme.border,
            text_color=self.app.theme.text, font=ctk.CTkFont(size=11, weight="bold"),
            padx=12, pady=8,
        )
        self.uptime_box.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.sys_box = ctk.CTkLabel(
            info_row, text=f"{t('system')}\n—", justify="center",
            fg_color=self.app.theme.bg_input, corner_radius=12,
            border_width=1, border_color=self.app.theme.border,
            text_color=self.app.theme.text, font=ctk.CTkFont(size=11, weight="bold"),
            padx=12, pady=8,
        )
        self.sys_box.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        metrics = ctk.CTkFrame(self, fg_color="transparent")
        metrics.grid(row=1, column=0, sticky="ew", padx=12, pady=6)
        for i in range(5):
            metrics.grid_columnconfigure(i, weight=1)

        self.cpu_card = MetricCard(metrics, self.app.theme, "CPU", self.app.theme.chart)
        self.cpu_card.grid(row=0, column=0, sticky="ew", padx=6)
        self.gpu_card = MetricCard(metrics, self.app.theme, "GPU", self.app.theme.accent)
        self.gpu_card.grid(row=0, column=1, sticky="ew", padx=6)
        self.ram_card = MetricCard(metrics, self.app.theme, "RAM", self.app.theme.success)
        self.ram_card.grid(row=0, column=2, sticky="ew", padx=6)
        self.disk_card = MetricCard(metrics, self.app.theme, "DISK", self.app.theme.warning)
        self.disk_card.grid(row=0, column=3, sticky="ew", padx=6)
        self.net_card = MetricCard(metrics, self.app.theme, "NET", self.app.theme.danger)
        self.net_card.grid(row=0, column=4, sticky="ew", padx=6)

        lower = ctk.CTkFrame(self, fg_color="transparent")
        lower.grid(row=2, column=0, sticky="nsew", padx=12, pady=(6, 12))
        lower.grid_columnconfigure(0, weight=1)
        lower.grid_columnconfigure(1, weight=1)
        lower.grid_rowconfigure(0, weight=1)

        left_lower = SectionCard(lower, self.app.theme)
        left_lower.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        left_lower.grid_columnconfigure(0, weight=1)

        self.recommend_title = ctk.CTkLabel(left_lower, text=t("recommendations"), text_color=self.app.theme.text, font=ctk.CTkFont(size=15, weight="bold"))
        self.recommend_title.grid(row=0, column=0, sticky="w", padx=14, pady=(12, 8))

        self.recommend_text = ctk.CTkLabel(left_lower, text=t("rec_ok"), text_color=self.app.theme.text_dim, justify="left", wraplength=480)
        self.recommend_text.grid(row=1, column=0, sticky="w", padx=14, pady=(0, 10))

        quick = ctk.CTkFrame(left_lower, fg_color="transparent")
        quick.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        quick.grid_columnconfigure((0, 1), weight=1)

        ActionButton(quick, t("menu_cleaner"), command=lambda: self.app.show_page("cleaner"), theme=self.app.theme).grid(row=0, column=0, sticky="ew", padx=4, pady=4)
        ActionButton(quick, t("menu_optimization"), command=lambda: self.app.show_page("optimization"), theme=self.app.theme, kind="ghost").grid(row=0, column=1, sticky="ew", padx=4, pady=4)
        ActionButton(quick, t("tools_flush_dns"), command=self.app.flush_dns, theme=self.app.theme, kind="ghost").grid(row=1, column=0, sticky="ew", padx=4, pady=4)
        ActionButton(quick, t("gaming_mode_on"), command=lambda: self.app.show_page("gaming"), theme=self.app.theme, kind="ghost").grid(row=1, column=1, sticky="ew", padx=4, pady=4)

        self.pro_banner = ctk.CTkFrame(left_lower, fg_color=self.app.theme.bg_input, corner_radius=14, border_width=1, border_color=self.app.theme.border)
        self.pro_banner.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.pro_banner.grid_columnconfigure(0, weight=1)

        self.pro_title = ctk.CTkLabel(self.pro_banner, text=t("pro_title"), text_color=self.app.theme.accent_2, font=ctk.CTkFont(size=13, weight="bold"))
        self.pro_title.grid(row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        self.pro_text = ctk.CTkLabel(self.pro_banner, text=t("pro_text"), text_color=self.app.theme.text_dim, wraplength=460, justify="left")
        self.pro_text.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 8))

        ActionButton(self.pro_banner, "PRO", command=lambda: self.app.show_page("info"), theme=self.app.theme, kind="ghost", width=120).grid(row=2, column=0, sticky="w", padx=12, pady=(0, 12))

        right_lower = SectionCard(lower, self.app.theme)
        right_lower.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        right_lower.grid_columnconfigure(0, weight=1)

        self.live_title = ctk.CTkLabel(right_lower, text=t("system_load"), text_color=self.app.theme.text, font=ctk.CTkFont(size=15, weight="bold"))
        self.live_title.grid(row=0, column=0, sticky="w", padx=14, pady=(12, 8))

        self.live_chart = Sparkline(right_lower, self.app.theme, width=440, height=180)
        self.live_chart.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))

        self.status_strip = ctk.CTkFrame(right_lower, fg_color=self.app.theme.bg_input, corner_radius=12, border_width=1, border_color=self.app.theme.border)
        self.status_strip.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.status_strip.grid_columnconfigure((0, 1, 2), weight=1)

        self.s1 = ctk.CTkLabel(self.status_strip, text="CPU 0%", text_color=self.app.theme.text, font=ctk.CTkFont(size=11, weight="bold"))
        self.s1.grid(row=0, column=0, sticky="w", padx=12, pady=10)
        self.s2 = ctk.CTkLabel(self.status_strip, text="RAM 0%", text_color=self.app.theme.text, font=ctk.CTkFont(size=11, weight="bold"))
        self.s2.grid(row=0, column=1, sticky="w", padx=12, pady=10)
        self.s3 = ctk.CTkLabel(self.status_strip, text="DISK 0%", text_color=self.app.theme.text, font=ctk.CTkFont(size=11, weight="bold"))
        self.s3.grid(row=0, column=2, sticky="w", padx=12, pady=10)

        self.top_proc_card = SectionCard(right_lower, self.app.theme)
        self.top_proc_card.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.top_proc_card.grid_columnconfigure(0, weight=1)
        self.top_proc_title = ctk.CTkLabel(self.top_proc_card, text="Top processes", text_color=self.app.theme.text, font=ctk.CTkFont(size=13, weight="bold"))
        self.top_proc_title.grid(row=0, column=0, sticky="w", padx=12, pady=(10, 4))
        self.top_proc_text = ctk.CTkLabel(self.top_proc_card, text="", text_color=self.app.theme.text_dim, justify="left", anchor="w")
        self.top_proc_text.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 12))

    def refresh_theme(self):
        theme = self.app.theme
        self.hero.configure(fg_color=theme.bg_panel, border_color=theme.border)
        self.ring.set_theme(theme)
        for card in [self.cpu_card, self.gpu_card, self.ram_card, self.disk_card, self.net_card]:
            card.set_theme(theme)
        for widget in [self.hero_title, self.hero_sub, self.hero_info, self.health_lbl, self.health_sub,
                       self.uptime_box, self.sys_box, self.recommend_title, self.recommend_text,
                       self.pro_title, self.pro_text, self.live_title, self.s1, self.s2, self.s3,
                       self.top_proc_title, self.top_proc_text, self.chip]:
            try:
                widget.configure(text_color=theme.text)
            except Exception:
                pass
        self.live_chart.set_theme(theme)

    def refresh_texts(self):
        self.chip.configure(text=t("system_online"))
        self.hero_title.configure(text=t("dashboard_title"))
        self.hero_sub.configure(text=t("dashboard_subtitle"))
        self.hero_info.configure(text=t("dashboard_info"))
        self.health_sub.configure(text=t("health_good"))
        self.uptime_box.configure(text=f"{t('uptime')}\n—")
        self.sys_box.configure(text=f"{t('system')}\n—")
        self.recommend_title.configure(text=t("recommendations"))
        self.live_title.configure(text=t("system_load"))
        self.pro_title.configure(text=t("pro_title"))
        self.pro_text.configure(text=t("pro_text"))
        self.top_proc_title.configure(text="Top processes")

    def on_show(self):
        self._update(self._snap)

    def _health_score(self, snap: dict) -> int:
        cpu = float(snap.get("cpu", {}).get("usage", 0.0) or 0.0)
        ram = float(snap.get("ram", {}).get("percent", 0.0) or 0.0)
        disk = float(snap.get("disk", {}).get("percent", 0.0) or 0.0)
        gpu = snap.get("gpu", {}).get("usage")
        score = 100.0 - cpu * 0.35 - ram * 0.30 - max(0.0, disk - 75.0) * 1.2
        if gpu is not None:
            score -= max(0.0, float(gpu) - 70.0) * 0.2
        return max(25, min(100, int(round(score))))

    def _recommendation_text(self, snap: dict) -> str:
        items = []
        cpu = float(snap.get("cpu", {}).get("usage", 0.0) or 0.0)
        ram = float(snap.get("ram", {}).get("percent", 0.0) or 0.0)
        disk = float(snap.get("disk", {}).get("percent", 0.0) or 0.0)
        free = float(snap.get("disk", {}).get("free_gb", 0.0) or 0.0)
        gpu = snap.get("gpu", {}).get("usage")
        if cpu > 85:
            items.append(t("rec_cpu"))
        if ram > 80:
            items.append(t("rec_ram"))
        if disk > 85 or free < 20:
            items.append(t("rec_disk"))
        if gpu is not None and float(gpu) > 85:
            items.append(t("rec_gpu"))
        if not items:
            items.append(t("rec_ok"))
        return "\n".join(f"• {x}" for x in items[:4])

    def _update(self, snap: dict):
        cpu = snap.get("cpu", {})
        ram = snap.get("ram", {})
        disk = snap.get("disk", {})
        gpu = snap.get("gpu", {})
        uptime = snap.get("uptime_text", "—")
        system = snap.get("system", "—")

        health = self._health_score(snap)

        self.ring.set_value(health, t("health_label"))
        self.health_lbl.configure(text=f"{health} / 100")
        self.health_sub.configure(text=t("health_good") if health >= 80 else t("health_check"))
        self.uptime_box.configure(text=f"{t('uptime')}\n{uptime}")
        self.sys_box.configure(text=f"{t('system')}\n{system.split(' ')[0]}")

        cpu_usage = float(cpu.get("usage", 0.0) or 0.0)
        cpu_freq = cpu.get("freq_mhz")
        cpu_temp = cpu.get("temp")
        ram_percent = float(ram.get("percent", 0.0) or 0.0)
        ram_used = float(ram.get("used_gb", 0.0) or 0.0)
        ram_total = float(ram.get("total_gb", 0.0) or 0.0)
        disk_percent = float(disk.get("percent", 0.0) or 0.0)
        disk_used = float(disk.get("used_gb", 0.0) or 0.0)
        disk_total = float(disk.get("total_gb", 0.0) or 0.0)
        disk_free = float(disk.get("free_gb", 0.0) or 0.0)
        gpu_available = bool(gpu.get("available", False))
        gpu_usage = gpu.get("usage")
        gpu_temp = gpu.get("temp")
        net_total = float(snap["net"]["send_mb_s"] + snap["net"]["recv_mb_s"])

        self.cpu_card.set_data(
            f"{cpu_usage:.0f}%",
            f"{cpu.get('cores') or '—'} cores • {cpu_freq or '—'} MHz • {cpu_temp or '—'}°C",
            cpu_usage,
        )
        if gpu_available and gpu_usage is not None:
            gpu_value = f"{float(gpu_usage):.0f}%"
            gpu_sub = f"{gpu_temp or '—'}°C • {gpu.get('name') or 'GPU'}"
            gpu_spark = float(gpu_usage)
        else:
            gpu_value = "—"
            gpu_sub = t("gpu_unavailable")
            gpu_spark = 0.0
        self.gpu_card.set_data(gpu_value, gpu_sub, gpu_spark)
        self.ram_card.set_data(f"{ram_used:.1f} GB", f"{ram_percent:.0f}% • {ram_total:.1f} GB", ram_percent)
        self.disk_card.set_data(f"{disk_percent:.0f}%", f"{disk_free:.1f} GB free • {disk_used:.1f}/{disk_total:.1f} GB", disk_percent)
        self.net_card.set_data(f"{net_total:.1f} MB/s", f"↑ {snap['net']['send_mb_s']:.1f}  ↓ {snap['net']['recv_mb_s']:.1f}", net_total)

        self.s1.configure(text=f"CPU {cpu_usage:.0f}%")
        self.s2.configure(text=f"RAM {ram_percent:.0f}%")
        self.s3.configure(text=f"DISK {disk_percent:.0f}%")
        self.recommend_text.configure(text=self._recommendation_text(snap))
        self.top_proc_text.configure(text="\n".join(
            f"{p['name']}  ·  CPU {p['cpu']:.0f}%  ·  {p['mem_mb']:.0f} MB"
            for p in snap.get("top_processes", [])
        ) or "—")
        self.live_chart.set_values(snap.get("history", {}).get("cpu", []))
        self._snap = snap
