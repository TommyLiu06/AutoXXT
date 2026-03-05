#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from dataclasses import dataclass
import logging
from pathlib import Path
from typing import Optional

import cv2
import numpy as np


@dataclass(frozen=True)
class TemplateMatch:
    center: tuple[int, int]
    top_left: tuple[int, int]
    bottom_right: tuple[int, int]
    score: float


class TemplateMatcher:
    def __init__(self, template_dir: Path):
        self.template_dir = template_dir
        self._cache: dict[str, np.ndarray] = {}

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

    def find_all_matches(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        dedupe_px: int = 30,
    ) -> list[TemplateMatch]:
        template = self._load_template(template_name)
        if template is None:
            return []

        th, tw = template.shape[:2]
        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        ys, xs = np.where(result >= threshold)

        matches: list[TemplateMatch] = []
        for x, y in zip(xs, ys):
            x_i = int(x)
            y_i = int(y)
            matches.append(
                TemplateMatch(
                    center=(x_i + tw // 2, y_i + th // 2),
                    top_left=(x_i, y_i),
                    bottom_right=(x_i + tw, y_i + th),
                    score=float(result[y_i, x_i]),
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
        return unique

    def find_all(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        dedupe_px: int = 30,
    ) -> list[tuple[int, int]]:
        matches = self.find_all_matches(screenshot, template_name, threshold, dedupe_px)
        return [match.center for match in matches]

    def find_best_match(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        log_name: str,
        log_score: bool = True,
    ) -> Optional[TemplateMatch]:
        template = self._load_template(template_name)
        if template is None:
            return None

        h, w = template.shape[:2]
        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        if log_score:
            logging.info("%s匹配度：%.3f", log_name, max_val)
        if max_val < threshold:
            return None
        x, y = int(max_loc[0]), int(max_loc[1])
        return TemplateMatch(
            center=(x + w // 2, y + h // 2),
            top_left=(x, y),
            bottom_right=(x + w, y + h),
            score=float(max_val),
        )

    def find_best(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float,
        log_name: str,
        log_score: bool = True,
    ) -> Optional[tuple[int, int]]:
        match = self.find_best_match(screenshot, template_name, threshold, log_name, log_score=log_score)
        if match is None:
            return None
        return match.center
