"""Structured logging configuration"""

import json
import logging
from src.config import get_settings

try:
    import structlog
except ModuleNotFoundError:  # pragma: no cover - exercised when optional dep is absent
    structlog = None


class _StandardLoggerAdapter:
    """Small adapter matching the structlog call style used in this project."""

    def __init__(self, name: str):
        self._logger = logging.getLogger(name)

    def _format(self, event: str, **kwargs) -> str:
        if not kwargs:
            return event
        return f"{event} {json.dumps(kwargs, default=str, sort_keys=True)}"

    def info(self, event: str, **kwargs):
        self._logger.info(self._format(event, **kwargs))

    def error(self, event: str, **kwargs):
        self._logger.error(self._format(event, **kwargs))

    def warning(self, event: str, **kwargs):
        self._logger.warning(self._format(event, **kwargs))

    def debug(self, event: str, **kwargs):
        self._logger.debug(self._format(event, **kwargs))


def setup_logging():
    """Initialize structured logging"""
    settings = get_settings()
    logging.basicConfig(level=settings.pipeline.log_level)

    if structlog is None:
        return
    
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str):
    """Get structured logger instance"""
    if structlog is None:
        return _StandardLoggerAdapter(name)
    return structlog.get_logger(name)
