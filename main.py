#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys

try:
    from xuexitong_adb.gui import AutoWatcherGUI
except ModuleNotFoundError as exc:
    if exc.name == "tkinter":
        print("缺少 tkinter，请先安装系统包 python3-tk 后再运行。", file=sys.stderr)
        raise SystemExit(1) from exc
    raise


if __name__ == "__main__":
    AutoWatcherGUI().run()
