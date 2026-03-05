#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import logging
import sys

from xuexitong_adb.adb_client import ADBClient
from xuexitong_adb.config import ADB_PATH, ADB_SERIAL, DEFAULT_VIDEO_WAIT_TIME_MIN, SAVE_CAPTURES_DEFAULT
from xuexitong_adb.watcher import XuexitongAutoWatcher


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="学习通自动观看器（ADB版）")
    parser.add_argument("--headless", action="store_true", help="无窗口模式运行")
    parser.add_argument(
        "--wait-minutes",
        type=int,
        default=DEFAULT_VIDEO_WAIT_TIME_MIN,
        help="视频最长等待时间（分钟）",
    )
    parser.add_argument(
        "--serial",
        default=ADB_SERIAL,
        help="ADB 设备序列号（多设备时建议指定）",
    )
    parser.add_argument(
        "--adb-path",
        default=ADB_PATH,
        help="adb 可执行文件路径",
    )
    parser.add_argument(
        "--save-captures",
        action="store_true",
        default=SAVE_CAPTURES_DEFAULT,
        help="保存原始截图和标注截图（默认关闭）",
    )
    return parser.parse_args()


def run_headless(args: argparse.Namespace) -> int:
    watcher = XuexitongAutoWatcher(
        video_wait_time_min=max(args.wait_minutes, 1),
        save_captures=args.save_captures,
        adb_client=ADBClient(adb_path=args.adb_path, serial=args.serial),
    )
    try:
        watcher.run()
    except KeyboardInterrupt:
        watcher.running = False
        logging.info("收到中断信号，已停止运行")
    return 0


def run_gui(args: argparse.Namespace) -> int:
    try:
        from xuexitong_adb.gui import AutoWatcherGUI
    except ModuleNotFoundError as exc:
        if exc.name == "tkinter":
            print("缺少 tkinter，请安装 python3-tk，或使用 --headless 无窗口模式。", file=sys.stderr)
            return 1
        raise

    AutoWatcherGUI(
        initial_wait_time=max(args.wait_minutes, 1),
        initial_serial=args.serial or "",
        initial_save_captures=args.save_captures,
    ).run()
    return 0


def main() -> int:
    args = parse_args()
    if args.headless:
        return run_headless(args)
    return run_gui(args)


if __name__ == "__main__":
    raise SystemExit(main())
