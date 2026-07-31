from __future__ import annotations

import csv
import logging
import logging.handlers
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path("logs")
DATA_DIR = Path("data")


def setup_logger(name: str = "igbot", level: int = logging.INFO) -> logging.Logger:
    """Configura logging para console e arquivo rotativo (logs/bot.log)."""

    LOG_DIR.mkdir(exist_ok=True)

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", "%Y-%m-%d %H:%M:%S"
    )

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    file_handler = logging.handlers.RotatingFileHandler(
        LOG_DIR / "bot.log", maxBytes=2_000_000, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


class ActionLogger:
    """Registra cada ação executada em CSV, permitindo acompanhar o crescimento do perfil."""

    FIELDNAMES = ("timestamp", "action", "target", "status", "detail")

    def __init__(self, path: str | Path = DATA_DIR / "actions.csv") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            with self.path.open("w", newline="", encoding="utf-8") as fh:
                csv.DictWriter(fh, fieldnames=self.FIELDNAMES).writeheader()

    def record(self, action: str, target: str, status: str, detail: str = "") -> None:
        with self.path.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=self.FIELDNAMES)
            writer.writerow(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "action": action,
                    "target": target,
                    "status": status,
                    "detail": detail,
                }
            )
