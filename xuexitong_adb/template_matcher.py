#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from dataclasses import dataclass
import logging
from pathlib import Path
import re
from typing import Optional

import cv2
import numpy as np


@dataclass(frozen=True)
class TemplateMatch:
    center: tuple[int, int]
    top_left: tuple[int, int]
    bottom_right: tuple[int, int]
    score: float
    template_name: str = ""


class TemplateMatcher:
    TEMPLATE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}

    def __init__(self, template_dir: Path):
        self.template_dir = template_dir
        self._cache: dict[str, np.ndarray] = {}
        self._template_groups: dict[str, tuple[str, ...]] = {}

    def _template_group_name(self, name: str) -> str:
        return Path(name).stem

    def _template_sort_key(self, path: Path, group_name: str) -> tuple[int, int, str]:
        suffix = path.stem.removeprefix(f"{group_name}_")
        return (int(suffix), path.name.lower())

    def _resolve_template_names(self, template_group: str) -> list[str]:
        group_name = self._template_group_name(template_group)
        previous = self._template_groups.get(group_name)

        if not self.template_dir.exists():
            if previous is None:
                logging.error("模板目录不存在: %s", self.template_dir)
            self._template_groups[group_name] = ()
            return []

        group_pattern = re.compile(rf"^{re.escape(group_name)}_(\d+)$")
        template_paths = [
            path
            for path in self.template_dir.iterdir()
            if path.is_file()
            and path.suffix.lower() in self.TEMPLATE_EXTENSIONS
            and group_pattern.fullmatch(path.stem)
        ]
        template_paths.sort(key=lambda path: self._template_sort_key(path, group_name))
        template_names = tuple(path.name for path in template_paths)

        if previous != template_names:
            if template_names:
                logging.info("模板组 %s 已发现: %s", group_name, ", ".join(template_names))
            else:
                logging.error("未找到模板组 %s，请放置 %s_1.png、%s_2.png 等文件", group_name, group_name, group_name)
            self._template_groups[group_name] = template_names

        return list(template_names)

    def find_template_names(self, template_group: str) -> list[str]:
        return self._resolve_template_names(template_group)

    def _load_template(self, name: str) -> Optional[np.ndarray]:
        if name not in self._cache:
            path = self.template_dir / name
            if not path.exists():
                logging.error("未找到模板文件: %s", path)
                return None
            template = cv2.imread(str(path), cv2.IMREAD_COLOR)
            if template is None:
                logging.error("模板读取失败: %s", path)
                return None
            self._cache[name] = template
        return self._cache[name]

    def _match_template(self, screenshot: np.ndarray, template_name: str) -> Optional[tuple[np.ndarray, int, int]]:
        template = self._load_template(template_name)
        if template is None:
            return None

        th, tw = template.shape[:2]
        sh, sw = screenshot.shape[:2]
        if th > sh or tw > sw:
            logging.warning("模板尺寸大于截图，已跳过: %s", template_name)
            return None

        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        return result, tw, th

    def _threshold_for(
        self,
        template_name: str,
        default_threshold: float,
        template_thresholds: Optional[dict[str, float]] = None,
    ) -> float:
        if not template_thresholds:
            return default_threshold
        lower_name = template_name.lower()
        for key in (template_name, lower_name, Path(template_name).stem, Path(lower_name).stem):
            if key in template_thresholds:
                return template_thresholds[key]
        return default_threshold

    def find_all_matches(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        dedupe_px: int = 30,
        template_thresholds: Optional[dict[str, float]] = None,
    ) -> list[TemplateMatch]:
        matches: list[TemplateMatch] = []
        for actual_template_name in self._resolve_template_names(template_name):
            match_data = self._match_template(screenshot, actual_template_name)
            if match_data is None:
                continue

            result, tw, th = match_data
            effective_threshold = self._threshold_for(actual_template_name, threshold, template_thresholds)
            ys, xs = np.where(result >= effective_threshold)

            for x, y in zip(xs, ys):
                x_i = int(x)
                y_i = int(y)
                matches.append(
                    TemplateMatch(
                        center=(x_i + tw // 2, y_i + th // 2),
                        top_left=(x_i, y_i),
                        bottom_right=(x_i + tw, y_i + th),
                        score=float(result[y_i, x_i]),
                        template_name=actual_template_name,
                    )
                )

        unique: list[TemplateMatch] = []
        for match in sorted(matches, key=lambda item: item.score, reverse=True):
            if all(
                abs(match.center[0] - picked.center[0]) > dedupe_px
                or abs(match.center[1] - picked.center[1]) > dedupe_px
                for picked in unique
            ):
                unique.append(match)
        unique.sort(key=lambda m: m.center[1])
        return unique

    def find_all(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        dedupe_px: int = 30,
        template_thresholds: Optional[dict[str, float]] = None,
    ) -> list[tuple[int, int]]:
        matches = self.find_all_matches(screenshot, template_name, threshold, dedupe_px, template_thresholds)
        return [match.center for match in matches]

    def find_best_match(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        log_name: str,
        log_score: bool = True,
        template_thresholds: Optional[dict[str, float]] = None,
    ) -> Optional[TemplateMatch]:
        best_match: Optional[TemplateMatch] = None
        best_template_name = ""
        best_score = -1.0

        for actual_template_name in self._resolve_template_names(template_name):
            match_data = self._match_template(screenshot, actual_template_name)
            if match_data is None:
                continue

            result, w, h = match_data
            _, max_val, _, max_loc = cv2.minMaxLoc(result)
            max_score = float(max_val)
            if max_score > best_score:
                best_score = max_score
                best_template_name = actual_template_name

            effective_threshold = self._threshold_for(actual_template_name, threshold, template_thresholds)
            if max_score < effective_threshold:
                continue

            x, y = int(max_loc[0]), int(max_loc[1])
            match = TemplateMatch(
                center=(x + w // 2, y + h // 2),
                top_left=(x, y),
                bottom_right=(x + w, y + h),
                score=max_score,
                template_name=actual_template_name,
            )
            if best_match is None or match.score > best_match.score:
                best_match = match

        if log_score:
            if best_score < 0:
                logging.info("%s匹配度：无可用模板", log_name)
            else:
                logging.info("%s最高匹配度：%.3f (%s)", log_name, best_score, best_template_name)
        return best_match

    def find_best(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        log_name: str,
        log_score: bool = True,
        template_thresholds: Optional[dict[str, float]] = None,
    ) -> Optional[tuple[int, int]]:
        match = self.find_best_match(
            screenshot,
            template_name,
            threshold,
            log_name,
            log_score=log_score,
            template_thresholds=template_thresholds,
        )
        if match is None:
            return None
        return match.center
