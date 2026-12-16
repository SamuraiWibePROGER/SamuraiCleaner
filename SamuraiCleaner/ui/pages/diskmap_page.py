"""
Страница карты диска (RadialChart + список + переход по папкам).
"""
import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import customtkinter as ctk

from ui.theme import ACCENT, BG_CARD, BG_INPUT, BG_PANEL, BORDER, TEXT, TEXT_DIM
from ui.widgets import RadialChart, accent_btn, card, danger_btn, ghost_btn
from utils.helpers import format_size
from utils.i18n import t
from utils.system import is_protected_path, open_folder, scan_folder


class DiskMapPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.items = []
        self.path = "C:\\"
        self.tree_map = {}
        self.busy = False
        self._build()
        app.queue.register("map_done", self._on_done)
        app.queue.register("map_err", self._on_err)
        app.queue.register("map_status", self._on_status)

    def _build(self):
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        top = card(self)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 6))
        ctk.CTkLabel(top, text="Path:", text_color=ACCENT).pack(side="left", padx=(10, 4))
        self.path_var = tk.StringVar(value="C:\\")
        ctk.CTkEntry(top, textvariable=self.path_var, width=300,
                     fg_color=BG_INPUT, border_color=BORDER,
                     text_color=TEXT).pack(side="left", padx=4)
        accent_btn(top, t("nav_diskmap"), lambda: self.navigate(self.path_var.get()),
                   width=80).pack(side="left", padx=4)
        ghost_btn(top, "⬆", self.go_up, width=40).pack(side="left", padx=4)
        ghost_btn(top, "🔄", lambda: self.navigate(self.path), width=40).pack(side="left", padx=4)

        chart_wrap = card(self)
        chart_wrap.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=6)
        chart_wrap.grid_rowconfigure(0, weight=1)
        chart_wrap.grid_columnconfigure(0, weight=1)
        self.chart = RadialChart(chart_wrap, on_click=self._on_chart_click, bg=BG_PANEL)
        self.chart.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)

        right = card(self)
        right.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=6)
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(right, columns=("n", "s", "t"), show="headings",
                                 style="T.Treeview", selectmode="browse")
        for c, tx, w in [("n", "NAME", 190), ("s", "SIZE", 90), ("t", "TYPE", 60)]:
            self.tree.heading(c, text=tx)
            self.tree.column(c, width=w, anchor="e" if c == "s" else "w")
        self.tree.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        vs = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        vs.grid(row=0, column=1, sticky="ns")

        bf = ctk.CTkFrame(right, fg_color=BG_PANEL, border_width=1, border_color=BORDER, corner_radius=10)
        bf.grid(row=1, column=0, sticky="ew", padx=6, pady=(0, 6))
        ghost_btn(bf, "📂", self._open_sel, width=100).pack(side="left", padx=4, pady=6)
        danger_btn(bf, "🗑", self._del_sel, width=130).pack(side="left", padx=4)

        self.lbl = ctk.CTkLabel(self, text="Ready", text_color=TEXT_DIM)
        self.lbl.grid(row=2, column=0, columnspan=2, sticky="w", padx=14, pady=(0, 8))

    def refresh(self):
        if not self.items:
            self.navigate(self.path)

    def go_up(self):
        cur = self.path.rstrip("\\")
        parent = os.path.dirname(cur)
        if parent and parent != cur:
            self.navigate(parent if parent.endswith("\\") else parent + "\\")

    def navigate(self, path):
        if self.busy or not path or not os.path.exists(path):
            return
        self.busy = True
        self.path = os.path.abspath(path)
        self.path_var.set(self.path)
        self.items = []
        self.tree_map.clear()
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        self.chart.set_data([], 0, self.path, animate=False)
        self.lbl.configure(text=t("loading"))
        self.app.loading_start(t("loading"), self.path, progress=0.0)
        threading.Thread(target=self._worker, args=(self.path,), daemon=True).start()

    def _worker(self, path):
        min_sz = int(self.app.cfg.get("map_min_mb", 30)) * 1048576
        try:
            entries = list(os.scandir(path))
        except Exception as e:
            self.app.post("map_err", str(e))
            return

        items = []
        for e in entries:
            if self.app.stop_event.is_set():
                break
            try:
                if e.is_file(follow_symlinks=False):
                    st = e.stat(follow_symlinks=False)
                    if st.st_size >= min_sz:
                        items.append({"name": e.name, "path": e.path,
                                      "size": st.st_size, "dir": False})
                elif e.is_dir(follow_symlinks=False):
                    sz, _ = scan_folder(e.path, self.app.cfg.get("exclusions", []), 0, self.app.stop_event)
                    if sz >= min_sz:
                        items.append({"name": e.name, "path": e.path,
                                      "size": sz, "dir": True})
            except Exception:
                pass
        items.sort(key=lambda x: x["size"], reverse=True)
        self.app.post("map_done", items[:120], path)

    def _on_status(self, text, prog):
        self.lbl.configure(text=text)
        self.app.loading_update(title=t("loading"), sub=text, progress=prog)

    def _on_done(self, items, path):
        self.busy = False
        self.app.loading_stop()
        self.items = items
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        self.tree_map.clear()
        for i, it in enumerate(items):
            self.tree_map[str(i)] = it
            self.tree.insert("", "end", iid=str(i),
                             values=(it["name"], format_size(it["size"]),
                                     "DIR" if it["dir"] else "FILE"))
        self.chart.set_data(self.items, sum(x["size"] for x in self.items),
                            self.path, animate=True)
        total = sum(x["size"] for x in self.items)
        self.lbl.configure(text=f"{path}  |  {len(self.items)}  |  {format_size(total)}")

    def _on_err(self, msg):
        self.busy = False
        self.app.loading_stop()
        self.lbl.configure(text=f"{t('error')}: {msg}")

    def _on_chart_click(self, item):
        if item.get("dir"):
            self.navigate(item["path"])
        elif item.get("path"):
            open_folder(item["path"])

    def _open_sel(self):
        s = self.tree.selection()
        if not s:
            return
        it = self.tree_map.get(s[0])
        if it:
            if it["dir"]:
                self.navigate(it["path"])
            else:
                open_folder(it["path"])

    def _del_sel(self):
        s = self.tree.selection()
        if not s:
            return
        it = self.tree_map.get(s[0])
        if not it or it["dir"]:
            return
        if is_protected_path(it["path"]):
            messagebox.showwarning(t("error"), "Protected path")
            return
        if not messagebox.askyesno(t("clean"), f"{it['path']}"):
            return
        try:
            import stat as _stat
            os.chmod(it["path"], _stat.S_IWRITE)
            os.remove(it["path"])
            self.navigate(self.path)
        except Exception as e:
            messagebox.showerror(t("error"), str(e))