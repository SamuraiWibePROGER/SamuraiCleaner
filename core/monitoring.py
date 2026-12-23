"""
Monitoring snapshot for dashboard and widgets.
"""
from __future__ import annotations

import os
import time
from collections import deque

import psutil

from utils.helpers import format_size
from utils.system import get_gpu_snapshot

_prev_net = psutil.net_io_counters()
_prev_ts = time.time()
_cpu_history = deque(maxlen=240)
_ram_history = deque(maxlen=240)
_disk_history = deque(maxlen=240)
_gpu_history = deque(maxlen=240)
_net_tx_history = deque(maxlen=240)
_net_rx_history = deque(maxlen=240)


def _net_delta():
    global _prev_net, _prev_ts
    now = time.time()
    try:
        cur = psutil.net_io_counters()
        dt = max(0.001, now - _prev_ts)
        sent = max(0, cur.bytes_sent - _prev_net.bytes_sent) / dt
        recv = max(0, cur.bytes_recv - _prev_net.bytes_recv) / dt
        _prev_net = cur
        _prev_ts = now
        return sent, recv
    except Exception:
        return 0.0, 0.0


def _cpu_temp():
    try:
        temps = psutil.sensors_temperatures(fahrenheit=False)
        if not temps:
            return None
        for items in temps.values():
            if items:
                vals = [t.current for t in items if getattr(t, "current", None) is not None]
                if vals:
                    return round(sum(vals) / len(vals), 1)
    except Exception:
        pass
    return None


def snapshot() -> dict:
    cpu = psutil.cpu_percent(interval=None)
    try:
        cpu_freq = psutil.cpu_freq()
        cpu_mhz = round(cpu_freq.current) if cpu_freq and cpu_freq.current else None
    except Exception:
        cpu_mhz = None

    vm = psutil.virtual_memory()
    du = psutil.disk_usage("C:\\" if os.name == "nt" else "/")
    boot = psutil.boot_time()
    up = max(0, int(time.time() - boot))

    net_sent, net_recv = _net_delta()
    gpu = get_gpu_snapshot() or {
        "available": False,
        "name": "",
        "usage": None,
        "temp": None,
        "vram_used_mb": None,
        "vram_total_mb": None,
        "fan": None,
    }
    temp = _cpu_temp()

    snap = {
        "timestamp": time.time(),
        "cpu": {
            "usage": float(cpu),
            "freq_mhz": cpu_mhz,
            "cores": psutil.cpu_count(logical=False) or psutil.cpu_count(logical=True) or 0,
            "temp": temp,
            "per_core": psutil.cpu_percent(interval=None, percpu=True) if hasattr(psutil, "cpu_percent") else [],
        },
        "ram": {
            "percent": float(vm.percent),
            "used_gb": vm.used / (1024 ** 3),
            "total_gb": vm.total / (1024 ** 3),
            "available_gb": vm.available / (1024 ** 3),
        },
        "disk": {
            "percent": float(du.percent),
            "used_gb": du.used / (1024 ** 3),
            "total_gb": du.total / (1024 ** 3),
            "free_gb": du.free / (1024 ** 3),
        },
        "gpu": gpu,
        "net": {
            "send_bps": float(net_sent),
            "recv_bps": float(net_recv),
            "send_mb_s": net_sent / (1024 ** 2),
            "recv_mb_s": net_recv / (1024 ** 2),
        },
        "uptime_seconds": up,
        "uptime_text": _format_uptime(up),
        "battery": _battery_snapshot(),
        "top_processes": top_processes(5),
    }

    _cpu_history.append(snap["cpu"]["usage"])
    _ram_history.append(snap["ram"]["percent"])
    _disk_history.append(snap["disk"]["percent"])
    _gpu_history.append((snap.get("gpu") or {}).get("usage") or 0)
    _net_tx_history.append(snap["net"]["send_mb_s"])
    _net_rx_history.append(snap["net"]["recv_mb_s"])

    snap["history"] = {
        "cpu": list(_cpu_history),
        "ram": list(_ram_history),
        "disk": list(_disk_history),
        "gpu": list(_gpu_history),
        "net_tx": list(_net_tx_history),
        "net_rx": list(_net_rx_history),
    }
    return snap


def _format_uptime(seconds: int) -> str:
    minutes, sec = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    if days:
        return f"{days}d {hours}h {minutes}m"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m {sec}s"


def _battery_snapshot():
    try:
        batt = psutil.sensors_battery()
        if not batt:
            return {"present": False}
        return {
            "present": True,
            "percent": batt.percent,
            "plugged": batt.power_plugged,
            "secsleft": batt.secsleft,
        }
    except Exception:
        return {"present": False}


def top_processes(limit=5):
    rows = []
    try:
        for p in psutil.process_iter(["pid", "name", "memory_info", "cpu_percent"]):
            try:
                info = p.info
                mem = info.get("memory_info")
                rss = getattr(mem, "rss", 0) if mem else 0
                rows.append({
                    "pid": info.get("pid", 0),
                    "name": info.get("name") or "Unknown",
                    "cpu": float(info.get("cpu_percent") or 0.0),
                    "mem_mb": rss / (1024 ** 2),
                })
            except Exception:
                continue
    except Exception:
        return []
    rows.sort(key=lambda x: (x["cpu"], x["mem_mb"]), reverse=True)
    return rows[:limit]
