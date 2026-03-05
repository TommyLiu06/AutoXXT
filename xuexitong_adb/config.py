#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets" / "templates"
LOG_FILE = BASE_DIR / "xuexitong_watcher.log"
CAPTURE_DIR = BASE_DIR / "captures"

DEFAULT_VIDEO_WAIT_TIME_MIN = 15
SAVE_CAPTURES_DEFAULT = False
CLICK_DELAY_SEC = 0.5
PAGE_LOAD_DELAY_SEC = 2
COURSE_ENTRY_DELAY_SEC = 3
VIDEO_PLAY_CHECK_INTERVAL_SEC = 5
SCROLL_DELAY_SEC = 2

COURSE_DUPLICATE_THRESHOLD_PX = 30
COURSE_POINT_DEDUPE_PX = 30

ORANGE_TEMPLATE = "orange_button.png"
PLAY_TEMPLATE = "play_button.png"
PLAY_TEMPLATE_2 = "play_button_2.png"
RETRY_TEMPLATE = "retry.png"
PDF_TEMPLATE = "pdf.png"

ORANGE_THRESHOLD = 0.80
PLAY_THRESHOLD = 0.90
PLAY_THRESHOLD_2 = 0.85
RETRY_THRESHOLD = 0.99
PDF_THRESHOLD = 0.85

ADB_PATH = os.getenv("ADB_PATH", "adb")
ADB_SERIAL = os.getenv("ADB_SERIAL", "").strip() or None
