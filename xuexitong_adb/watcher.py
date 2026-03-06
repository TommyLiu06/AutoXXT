#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import random
import time
from typing import Optional

import numpy as np

from xuexitong_adb.adb_client import ADBClient, ADBClientError, ScreenSize
from xuexitong_adb.capture_recorder import CaptureFrame, CaptureRecorder
from xuexitong_adb.config import (
    ADB_PATH,
    ADB_SERIAL,
    ASSETS_DIR,
    CAPTURE_DIR,
    DELAY_RANDOM_RANGE_SEC,
    COURSE_DUPLICATE_THRESHOLD_PX,
    COURSE_POINT_DEDUPE_PX,
    DEFAULT_VIDEO_WAIT_TIME_MIN,
    LOG_FILE,
    ORANGE_TEMPLATE,
    ORANGE_THRESHOLD,
    PDF_TEMPLATE,
    PDF_THRESHOLD,
    PLAY_TEMPLATE,
    PLAY_TEMPLATE_2,
    PLAY_THRESHOLD,
    PLAY_THRESHOLD_2,
    RETRY_TEMPLATE,
    RETRY_THRESHOLD,
    SAVE_CAPTURES_DEFAULT,
    UNIFIED_DELAY_SEC,
    VIDEO_PLAY_CHECK_INTERVAL_SEC,
)
from xuexitong_adb.logging_utils import setup_logging
from xuexitong_adb.template_matcher import TemplateMatch, TemplateMatcher


class XuexitongAutoWatcher:
    def __init__(
        self,
        video_wait_time_min: int = DEFAULT_VIDEO_WAIT_TIME_MIN,
        save_captures: bool = SAVE_CAPTURES_DEFAULT,
        adb_client: Optional[ADBClient] = None,
        matcher: Optional[TemplateMatcher] = None,
    ):
        self.running = False
        self.video_wait_time_sec = max(video_wait_time_min, 1) * 60
        self.save_captures = bool(save_captures)
        self.adb = adb_client or ADBClient(adb_path=ADB_PATH, serial=ADB_SERIAL)
        self.matcher = matcher or TemplateMatcher(ASSETS_DIR)
        self.capture_recorder: Optional[CaptureRecorder] = CaptureRecorder(CAPTURE_DIR) if self.save_captures else None
        self.current_frame: Optional[CaptureFrame] = None
        self.screen_size: Optional[ScreenSize] = None

        self.clicked_courses: list[tuple[int, int]] = []
        self.stats = {
            "total": 0,
            "completed": 0,
            "failed": 0,
        }

        setup_logging(LOG_FILE)

    def _capture_screen(self, label: str = "screen") -> Optional[np.ndarray]:
        try:
            screenshot = self.adb.capture_screen()
            if self.capture_recorder is not None:
                self.current_frame = self.capture_recorder.record(screenshot, label=label)
            else:
                self.current_frame = None
            return screenshot
        except ADBClientError as exc:
            logging.error("截图失败: %s", exc)
            return None

    def _annotate_match(
        self,
        match: Optional[TemplateMatch],
        label: str,
        color: tuple[int, int, int],
    ) -> None:
        if match is None or self.capture_recorder is None:
            return
        self.capture_recorder.annotate_box(
            frame=self.current_frame,
            top_left=match.top_left,
            bottom_right=match.bottom_right,
            label=label,
            score=match.score,
            color=color,
        )

    def _annotate_matches(
        self,
        matches: list[TemplateMatch],
        label: str,
        color: tuple[int, int, int],
    ) -> None:
        for match in matches:
            self._annotate_match(match, label, color)

    def _prepare_device(self) -> bool:
        try:
            self.screen_size = self.adb.ensure_device_ready()
            logging.info("ADB 已连接，设备分辨率：%sx%s", self.screen_size.width, self.screen_size.height)
            return True
        except ADBClientError as exc:
            logging.error("ADB 设备检查失败: %s", exc)
            return False

    def _sleep_unified_delay(self) -> None:
        low = max(0.0, UNIFIED_DELAY_SEC - DELAY_RANDOM_RANGE_SEC)
        high = max(low, UNIFIED_DELAY_SEC + DELAY_RANDOM_RANGE_SEC)
        time.sleep(random.uniform(low, high))

    def is_course_clicked(self, pos: tuple[int, int], threshold: int = COURSE_DUPLICATE_THRESHOLD_PX) -> bool:
        x, y = pos
        for cx, cy in self.clicked_courses:
            if abs(x - cx) <= threshold and abs(y - cy) <= threshold:
                return True
        return False

    def scroll_and_reset(self) -> None:
        if self.screen_size is None:
            return
        width, height = self.screen_size.width, self.screen_size.height
        x = width // 2
        start_y = int(height * 0.75)
        end_y = int(height * 0.35)
        logging.info("尝试滚动页面重新检测课程")
        try:
            self.adb.swipe(x, start_y, x, end_y, duration_ms=500)
            self._sleep_unified_delay()
        except ADBClientError as exc:
            logging.error("滚动失败: %s", exc)

    def _is_valid_point(self, pos: tuple[int, int]) -> bool:
        if self.screen_size is None:
            return False
        x, y = pos
        return 0 <= x <= self.screen_size.width and 0 <= y <= self.screen_size.height

    def click_course_pos(self, pos: tuple[int, int]) -> bool:
        if not self._is_valid_point(pos):
            logging.warning("课程坐标超出屏幕范围: %s", pos)
            return False
        try:
            self.adb.tap(pos[0], pos[1])
            self._sleep_unified_delay()
            return True
        except ADBClientError as exc:
            logging.error("点击课程失败: %s", exc)
            return False

    def _click_point(self, pos: Optional[tuple[int, int]], log_message: str) -> bool:
        if pos is None:
            return False
        if not self._is_valid_point(pos):
            logging.warning("点击坐标超出屏幕范围: %s", pos)
            return False
        try:
            self.adb.tap(pos[0], pos[1])
            logging.info(log_message)
            return True
        except ADBClientError as exc:
            logging.error("点击失败: %s", exc)
            return False

    def wait_video(self) -> bool:
        start = time.time()
        while self.running and time.time() - start < self.video_wait_time_sec:
            time.sleep(VIDEO_PLAY_CHECK_INTERVAL_SEC)
            screen = self._capture_screen("video_poll")
            if screen is None:
                continue

            retry_match = self.matcher.find_best_match(
                screen,
                RETRY_TEMPLATE,
                RETRY_THRESHOLD,
                "重试键轮询",
                log_score=False,
            )
            self._annotate_match(retry_match, "retry_button_poll", (0, 0, 255))
            if retry_match:
                logging.info("轮询检测到重试按钮，立即点击重试并继续等待")
                self._click_point(retry_match.center, "轮询已点击重试按钮")
                start = time.time()
                continue

            play_match = self.matcher.find_best_match(
                screen,
                PLAY_TEMPLATE,
                PLAY_THRESHOLD,
                "播放键轮询",
                log_score=False,
            )
            play_match_2 = self.matcher.find_best_match(
                screen,
                PLAY_TEMPLATE_2,
                PLAY_THRESHOLD_2,
                "播放键轮询2",
                log_score=False,
            )
            self._annotate_match(play_match, "play_button_poll", (0, 255, 0))
            self._annotate_match(play_match_2, "play_button_poll_2", (80, 220, 80))

            if play_match or play_match_2:
                logging.info("轮询检测到播放键，判定当前视频已播放完成")
                return self.running

        if self.running:
            logging.info("未检测到播放键，达到最长等待时间后继续流程")
        return self.running

    def go_back(self) -> None:
        try:
            self.adb.back()
            self._sleep_unified_delay()
        except ADBClientError as exc:
            logging.error("返回失败: %s", exc)

    def run(self) -> None:
        self.running = True
        if not self._prepare_device():
            self.running = False
            return

        while self.running:
            screen = self._capture_screen("course_list")
            if screen is None:
                continue

            course_matches = self.matcher.find_all_matches(
                screen,
                template_name=ORANGE_TEMPLATE,
                threshold=ORANGE_THRESHOLD,
                dedupe_px=COURSE_POINT_DEDUPE_PX,
            )
            self._annotate_matches(course_matches, "orange_course", (0, 165, 255))
            all_courses = [match.center for match in course_matches]
            courses = [pos for pos in all_courses if not self.is_course_clicked(pos)]
            logging.info("橙色课程 %s 个，未点击 %s 个", len(all_courses), len(courses))

            if not courses:
                self.scroll_and_reset()
                screen = self._capture_screen("course_list_after_scroll")
                if screen is None:
                    continue
                course_matches = self.matcher.find_all_matches(
                    screen,
                    template_name=ORANGE_TEMPLATE,
                    threshold=ORANGE_THRESHOLD,
                    dedupe_px=COURSE_POINT_DEDUPE_PX,
                )
                self._annotate_matches(course_matches, "orange_course", (0, 165, 255))
                all_courses = [match.center for match in course_matches]
                courses = [pos for pos in all_courses if not self.is_course_clicked(pos)]

                if not courses:
                    logging.info("所有可点击课程已处理完")
                    break

                logging.info("滚动后发现 %s 个新课程，继续处理", len(courses))
                self.clicked_courses.clear()
                logging.info("已清空已点击课程坐标，准备重新检测")
                continue

            course_pos = courses[0]
            self.stats["total"] += 1
            if not self.click_course_pos(course_pos):
                self.stats["failed"] += 1
                continue

            self.clicked_courses.append(course_pos)
            logging.info("记录已点击课程坐标：%s", course_pos)

            self._sleep_unified_delay()
            screen = self._capture_screen("course_detail")
            if screen is None:
                self.stats["failed"] += 1
                self.go_back()
                continue

            play_match = self.matcher.find_best_match(screen, PLAY_TEMPLATE, PLAY_THRESHOLD, "播放按钮")
            play_match_2 = self.matcher.find_best_match(screen, PLAY_TEMPLATE_2, PLAY_THRESHOLD_2, "播放按钮2")
            self._annotate_match(play_match, "play_button", (0, 255, 0))
            self._annotate_match(play_match_2, "play_button_2", (80, 220, 80))

            if play_match or play_match_2:
                target = (play_match or play_match_2).center
                self._click_point(target, "已点击播放按钮")
                self.wait_video()

                screen = self._capture_screen("course_after_wait")
                if screen is not None:
                    retry_match = self.matcher.find_best_match(screen, RETRY_TEMPLATE, RETRY_THRESHOLD, "重试按钮")
                    self._annotate_match(retry_match, "retry_button", (0, 0, 255))
                    if retry_match:
                        self._click_point(retry_match.center, "发现重试按钮,已点击重试按钮")
                        self.wait_video()

                self.stats["completed"] += 1
                self.go_back()
            else:
                logging.warning("未找到播放按钮，查找 PDF")
                pdf_match = self.matcher.find_best_match(screen, PDF_TEMPLATE, PDF_THRESHOLD, "PDF")
                self._annotate_match(pdf_match, "pdf_button", (255, 0, 0))
                if pdf_match:
                    self._click_point(pdf_match.center, "已点击 PDF 入口")
                    self._sleep_unified_delay()
                    self.stats["completed"] += 1
                    self.go_back()
                else:
                    logging.warning("未找到 PDF 和播放按钮，跳过该课程")

            self.go_back()

        self.running = False
        logging.info("运行结束，统计信息：%s", self.stats)
