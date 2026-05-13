#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent  # 项目根目录
TEMPLATES_DIR = BASE_DIR / "templates"  # 模板图片存放目录
LOG_DIR = BASE_DIR / "logs"  # 日志文件存放目录
LOG_FILE_PREFIX = "autoxxt"  # 日志文件名前缀
CAPTURE_DIR = BASE_DIR / "captures"  # 截图/录屏存放目录

DEFAULT_VIDEO_WAIT_TIME_MIN = 15  # 等待视频加载的最大时间（分钟）
SAVE_CAPTURES_DEFAULT = False  # 是否默认保存截图
UNIFIED_DELAY_SEC = 3  # 统一操作间隔延迟（秒）
DELAY_RANDOM_RANGE_SEC = 0.5  # 操作间隔的随机浮动范围（秒）
VIDEO_PLAY_CHECK_INTERVAL_SEC = 5  # 检查视频是否播放中的轮询间隔（秒）

COURSE_DUPLICATE_THRESHOLD_PX = 30  # 课程点位去重的像素距离阈值
COURSE_POINT_DEDUPE_PX = 30  # 课程坐标点去重的像素容差

ORANGE_TEMPLATE = "orange_button"  # 橙色按钮模板图片名称
PLAY_TEMPLATE = "play_button"  # 播放按钮模板图片名称
RETRY_TEMPLATE = "retry"  # 重试按钮模板图片名称
PDF_TEMPLATE = "pdf"  # PDF标识模板图片名称

ORANGE_THRESHOLD = 0.80  # 橙色按钮模板匹配的置信度阈值
PLAY_THRESHOLD = 0.85  # 播放按钮模板匹配的置信度阈值
RETRY_THRESHOLD = 0.99  # 重试按钮模板匹配的置信度阈值
PDF_THRESHOLD = 0.85  # PDF标识模板匹配的置信度阈值

ADB_PATH = os.getenv("ADB_PATH", "adb")  # ADB可执行文件路径（可通过环境变量覆盖）
ADB_SERIAL = os.getenv("ADB_SERIAL", "").strip() or None  # ADB设备序列号（为空则自动选择设备）
