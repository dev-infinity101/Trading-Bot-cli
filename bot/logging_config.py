"""Central logging configuration for the trading bot."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

_LOG_INITIALIZED = False
_LOG_FILE_PATH = Path("logs") / "bot.log"
_LOG_FILE_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_LOG_STREAM_FORMAT = "%(levelname)s | %(name)s | %(message)s"
_LOGGER_NAMESPACE = "trading_bot"


def _configure_logging() -> None:
    """Configure one rotating file handler and one stdout stream handler."""
    global _LOG_INITIALIZED

    if _LOG_INITIALIZED:
        return

    root_logger = logging.getLogger(_LOGGER_NAMESPACE)
    root_logger.setLevel(logging.DEBUG)
    root_logger.propagate = False

    if root_logger.handlers:
        _LOG_INITIALIZED = True
        return

    _LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    file_handler = RotatingFileHandler(
        _LOG_FILE_PATH,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(_LOG_FILE_FORMAT))

    stream_handler = logging.StreamHandler(stream=sys.stdout)
    stream_handler.setLevel(logging.WARNING)
    stream_handler.setFormatter(logging.Formatter(_LOG_STREAM_FORMAT))

    root_logger.addHandler(file_handler)
    root_logger.addHandler(stream_handler)

    _LOG_INITIALIZED = True


def get_logger(name: str) -> logging.Logger:
    """Return a logger from the trading-bot namespace."""
    _configure_logging()

    if name.startswith(_LOGGER_NAMESPACE):
        logger_name = name
    else:
        logger_name = f"{_LOGGER_NAMESPACE}.{name}"

    return logging.getLogger(logger_name)