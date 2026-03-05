#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import subprocess
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


class ADBClientError(RuntimeError):
    """Raised when adb command execution fails."""


@dataclass(frozen=True)
class ScreenSize:
    width: int
    height: int


class ADBClient:
    def __init__(self, adb_path: str = "adb", serial: Optional[str] = None, timeout_sec: int = 20):
        self.adb_path = adb_path
        self.serial = serial
        self.timeout_sec = timeout_sec

    def _base_cmd(self) -> list[str]:
        cmd = [self.adb_path]
        if self.serial:
            cmd.extend(["-s", self.serial])
        return cmd

    def _run(self, args: list[str], capture_output: bool = True) -> subprocess.CompletedProcess[bytes]:
        cmd = self._base_cmd() + args
        try:
            result = subprocess.run(
                cmd,
                check=False,
                capture_output=capture_output,
                timeout=self.timeout_sec,
            )
        except FileNotFoundError as exc:
            raise ADBClientError(f"未找到 adb 命令：{self.adb_path}") from exc
        except subprocess.TimeoutExpired as exc:
            raise ADBClientError(f"adb 执行超时: {' '.join(cmd)}") from exc

        if result.returncode != 0:
            stderr = result.stderr.decode("utf-8", errors="ignore").strip()
            raise ADBClientError(f"adb 执行失败: {' '.join(cmd)}; {stderr}")
        return result

    def ensure_device_ready(self) -> ScreenSize:
        state = self._run(["get-state"]).stdout.decode("utf-8", errors="ignore").strip()
        if state != "device":
            raise ADBClientError(f"设备状态异常: {state or 'unknown'}")
        return self.get_screen_size()

    def get_screen_size(self) -> ScreenSize:
        output = self._run(["shell", "wm", "size"]).stdout.decode("utf-8", errors="ignore")
        match = re.search(r"(\d+)\s*x\s*(\d+)", output)
        if not match:
            raise ADBClientError(f"无法解析屏幕尺寸: {output.strip()}")
        return ScreenSize(width=int(match.group(1)), height=int(match.group(2)))

    def capture_screen(self) -> np.ndarray:
        raw = self._run(["exec-out", "screencap", "-p"]).stdout
        image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise ADBClientError("ADB 截图解码失败")
        return image

    def tap(self, x: int, y: int) -> None:
        self._run(["shell", "input", "tap", str(int(x)), str(int(y))])

    def back(self) -> None:
        self._run(["shell", "input", "keyevent", "4"])

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 500) -> None:
        self._run(
            [
                "shell",
                "input",
                "swipe",
                str(int(x1)),
                str(int(y1)),
                str(int(x2)),
                str(int(y2)),
                str(int(duration_ms)),
            ]
        )

