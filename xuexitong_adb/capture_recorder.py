#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
from typing import Optional

import cv2
import numpy as np


@dataclass
class CaptureFrame:
    frame_id: int
    label: str
    raw_path: Path
    annotated_path: Path
    image: np.ndarray


class CaptureRecorder:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.raw_dir = self.base_dir / "raw"
        self.annotated_dir = self.base_dir / "annotated"
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.annotated_dir.mkdir(parents=True, exist_ok=True)
        self._index = 0

    def _safe_label(self, label: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_\-]+", "_", label).strip("_") or "screen"

    def record(self, screenshot: np.ndarray, label: str = "screen") -> CaptureFrame:
        self._index += 1
        ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        safe_label = self._safe_label(label)
        filename = f"{ts}_{safe_label}.png"

        raw_path = self.raw_dir / filename
        annotated_path = self.annotated_dir / filename
        duplicate_idx = 1
        while raw_path.exists() or annotated_path.exists():
            filename = f"{ts}_{safe_label}_{duplicate_idx:02d}.png"
            raw_path = self.raw_dir / filename
            annotated_path = self.annotated_dir / filename
            duplicate_idx += 1

        cv2.imwrite(str(raw_path), screenshot)
        annotated_img = screenshot.copy()
        cv2.imwrite(str(annotated_path), annotated_img)

        return CaptureFrame(
            frame_id=self._index,
            label=safe_label,
            raw_path=raw_path,
            annotated_path=annotated_path,
            image=annotated_img,
        )

    def annotate_box(
        self,
        frame: Optional[CaptureFrame],
        top_left: tuple[int, int],
        bottom_right: tuple[int, int],
        label: str,
        score: Optional[float] = None,
        color: tuple[int, int, int] = (0, 255, 0),
    ) -> None:
        if frame is None:
            return

        x1, y1 = top_left
        x2, y2 = bottom_right
        cv2.rectangle(frame.image, (x1, y1), (x2, y2), color, 2)

        text = label if score is None else f"{label} {score:.3f}"
        text_pos_y = y1 - 8 if y1 > 20 else y1 + 20
        cv2.putText(
            frame.image,
            text,
            (x1, text_pos_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2,
            cv2.LINE_AA,
        )
        cv2.imwrite(str(frame.annotated_path), frame.image)
