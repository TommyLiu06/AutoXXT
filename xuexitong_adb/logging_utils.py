#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
from pathlib import Path


def setup_logging(log_file: Path) -> None:
    if logging.getLogger().handlers:
        return
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
