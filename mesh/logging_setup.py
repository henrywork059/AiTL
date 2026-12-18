"""Central logging and error handling for M.E.S.H. Core."""

from __future__ import annotations

import logging
from typing import Any


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging(level: str = "INFO") -> logging.Logger:
    """Configure application logging idempotently."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(level=numeric_level, format=LOG_FORMAT)
    else:
        root_logger.setLevel(numeric_level)

    logger = logging.getLogger("mesh")
    logger.setLevel(numeric_level)
    return logger


def install_error_handlers(app_instance: Any, logger: logging.Logger) -> None:
    """Register global NiceGUI exception handler."""

    def _on_exception(exc: Exception) -> None:
        logger.exception("Unhandled application exception: %s", exc)

    app_instance.on_exception(_on_exception)
