#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import threading
import time
import tkinter as tk
from tkinter import ttk

from xuexitong_adb.adb_client import ADBClient
from xuexitong_adb.config import ADB_PATH, ADB_SERIAL, DEFAULT_VIDEO_WAIT_TIME_MIN, SAVE_CAPTURES_DEFAULT
from xuexitong_adb.watcher import XuexitongAutoWatcher


class AutoWatcherGUI:
    def __init__(
        self,
        initial_wait_time: int | None = None,
        initial_serial: str | None = None,
        initial_save_captures: bool | None = None,
    ):
        self.root = tk.Tk()
        self.root.title("学习通自动观看器（ADB版）")
        self.root.geometry("760x980")
        self.root.resizable(False, False)
        self.root.configure(bg="#F3F4F6")

        self.watcher = None
        self.thread = None
        self.start_time = None

        wait_minutes = initial_wait_time if initial_wait_time is not None else DEFAULT_VIDEO_WAIT_TIME_MIN
        serial = initial_serial if initial_serial is not None else (ADB_SERIAL or "")
        save_captures = initial_save_captures if initial_save_captures is not None else SAVE_CAPTURES_DEFAULT
        self.wait_time = tk.IntVar(value=max(int(wait_minutes), 1))
        self.device_serial = tk.StringVar(value=serial)
        self.save_captures = tk.BooleanVar(value=bool(save_captures))

        self._build()
        self._refresh_runtime()

    def _build(self):
        header = tk.Frame(self.root, bg="#1D4ED8", height=90)
        header.pack(fill="x")

        tk.Label(
            header,
            text="学习通自动观看器",
            bg="#1D4ED8",
            fg="white",
            font=("微软雅黑", 22, "bold"),
        ).pack(pady=(18, 0))

        tk.Label(
            header,
            text="ADB 控制 · 模板匹配稳定版",
            bg="#1D4ED8",
            fg="#BFDBFE",
            font=("微软雅黑", 10),
        ).pack()

        card = tk.Frame(
            self.root,
            bg="white",
            highlightthickness=1,
            highlightbackground="#E5E7EB",
        )
        card.pack(padx=20, pady=20, fill="both", expand=True)

        tk.Label(
            card,
            text="使用说明",
            bg="white",
            fg="#111827",
            font=("微软雅黑", 14, "bold"),
        ).pack(anchor="w", padx=20, pady=(15, 5))

        tips = (
            "1. 先连接安卓设备并执行 adb devices 确认在线\n"
            "2. 打开学习通并停留在【课程列表页面】\n"
            "3. 运行期间不要手动频繁操作手机\n"
            "4. 通过 ADB 截图和点击，不依赖电脑窗口焦点"
        )
        tk.Label(
            card,
            text=tips,
            justify="left",
            bg="#F9FAFB",
            fg="#374151",
            font=("微软雅黑", 10),
            padx=12,
            pady=8,
        ).pack(fill="x", padx=20, pady=8)

        tk.Label(
            card,
            text="参数设置",
            bg="white",
            fg="#111827",
            font=("微软雅黑", 14, "bold"),
        ).pack(anchor="w", padx=20, pady=(15, 5))

        opt = tk.Frame(card, bg="white")
        opt.pack(anchor="w", padx=20, pady=10)

        tk.Label(
            opt,
            text="视频等待时间（分钟）",
            bg="white",
            fg="#374151",
            font=("微软雅黑", 11),
        ).grid(row=0, column=0, sticky="w")

        ttk.Spinbox(
            opt,
            from_=1,
            to=120,
            width=8,
            textvariable=self.wait_time,
        ).grid(row=0, column=1, padx=12, sticky="w")

        tk.Label(
            opt,
            text="设备序列号（可选）",
            bg="white",
            fg="#374151",
            font=("微软雅黑", 11),
        ).grid(row=1, column=0, sticky="w", pady=(10, 0))

        tk.Entry(
            opt,
            textvariable=self.device_serial,
            width=28,
            font=("微软雅黑", 10),
        ).grid(row=1, column=1, padx=12, sticky="w", pady=(10, 0))

        tk.Checkbutton(
            opt,
            text="保存截图与识别标注",
            variable=self.save_captures,
            bg="white",
            fg="#374151",
            font=("微软雅黑", 11),
            activebackground="white",
            selectcolor="white",
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

        btns = tk.Frame(card, bg="white")
        btns.pack(pady=25)

        self.start_btn = tk.Button(
            btns,
            text="开始运行",
            width=15,
            bg="#16A34A",
            fg="white",
            font=("微软雅黑", 11, "bold"),
            relief="flat",
            command=self.start,
        )
        self.stop_btn = tk.Button(
            btns,
            text="停止运行",
            width=15,
            bg="#DC2626",
            fg="white",
            font=("微软雅黑", 11, "bold"),
            relief="flat",
            state=tk.DISABLED,
            command=self.stop,
        )
        self.start_btn.pack(side=tk.LEFT, padx=12, ipady=8)
        self.stop_btn.pack(side=tk.LEFT, padx=12, ipady=8)

        status_frame = tk.Frame(card, bg="#F9FAFB")
        status_frame.pack(fill="x", padx=20, pady=(10, 20))

        self.status = tk.Label(
            status_frame,
            text="状态：就绪",
            bg="#F9FAFB",
            fg="#6B7280",
            font=("微软雅黑", 10, "bold"),
        )
        self.status.pack(anchor="w", pady=4)

        self.time_label = tk.Label(
            status_frame,
            text="运行时间：00:00:00",
            bg="#F9FAFB",
            fg="#9CA3AF",
            font=("微软雅黑", 10),
        )
        self.time_label.pack(anchor="w")

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        serial = self.device_serial.get().strip() or None
        adb_client = ADBClient(adb_path=ADB_PATH, serial=serial)
        self.watcher = XuexitongAutoWatcher(
            self.wait_time.get(),
            save_captures=self.save_captures.get(),
            adb_client=adb_client,
        )
        self.thread = threading.Thread(target=self.watcher.run, daemon=True)
        self.thread.start()
        self.start_time = time.time()

        self.status.config(text="状态：运行中", fg="#16A34A")
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)

    def stop(self):
        if self.watcher:
            self.watcher.running = False
        self.status.config(text="状态：已停止", fg="#DC2626")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def _refresh_runtime(self):
        if self.start_time:
            elapsed = int(time.time() - self.start_time)
            self.time_label.config(text=f"运行时间：{elapsed//3600:02d}:{elapsed%3600//60:02d}:{elapsed%60:02d}")

        if self.thread and not self.thread.is_alive() and self.start_btn["state"] == tk.DISABLED:
            self.status.config(text="状态：已结束", fg="#2563EB")
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)

        self.root.after(1000, self._refresh_runtime)

    def run(self):
        self.root.mainloop()
