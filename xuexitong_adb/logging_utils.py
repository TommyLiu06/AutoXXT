#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
from datetime import datetime
from pathlib import Path


def _timestamped_log_file(log_dir: Path, prefix: str) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"{prefix}_{timestamp}.log"
    index = 1
    while log_file.exists():
        log_file = log_dir / f"{prefix}_{timestamp}_{index}.log"
        index += 1
    return log_file


def setup_logging(log_dir: Path, prefix: str = "autoxxt") -> Path:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = _timestamped_log_file(log_dir, prefix)

    logger = logging.getLogger()
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    return log_file
