#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"
LOG_FILE = BASE_DIR / "xuexitong_watcher.log"
CAPTURE_DIR = BASE_DIR / "captures"

DEFAULT_VIDEO_WAIT_TIME_MIN = 15
SAVE_CAPTURES_DEFAULT = False
UNIFIED_DELAY_SEC = 3
DELAY_RANDOM_RANGE_SEC = 0.5
VIDEO_PLAY_CHECK_INTERVAL_SEC = 5

COURSE_DUPLICATE_THRESHOLD_PX = 30
COURSE_POINT_DEDUPE_PX = 30

ORANGE_TEMPLATE = "orange_button"
PLAY_TEMPLATE = "play_button"
RETRY_TEMPLATE = "retry"
PDF_TEMPLATE = "pdf"

ORANGE_THRESHOLD = 0.80
PLAY_THRESHOLD = 0.90
PLAY_THRESHOLD_2 = 0.85
RETRY_THRESHOLD = 0.99
PDF_THRESHOLD = 0.85

PLAY_TEMPLATE_THRESHOLDS = {
    "play_button_2.png": PLAY_THRESHOLD_2,
}

ADB_PATH = os.getenv("ADB_PATH", "adb")
ADB_SERIAL = os.getenv("ADB_SERIAL", "").strip() or None
