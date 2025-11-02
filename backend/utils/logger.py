"""
Logging utility
Structured logging for observability - following Architecture Thinking principles
"""

import logging
import sys
from typing import Any, Dict
import json
from datetime import datetime


class StructuredLogger:
    """Structured logger for better observability"""

    def __init__(self, name: str, level: int = logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)

        # Console handler with structured format
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)

        # Structured formatter
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)

        self.logger.addHandler(handler)

    def _format_extra(self, extra: Dict[str, Any]) -> str:
        """Format extra data as JSON string"""
        if extra:
            return f" | {json.dumps(extra)}"
        return ""

    def info(self, message: str, extra: Dict[str, Any] = None):
        """Log info message"""
        self.logger.info(f"{message}{self._format_extra(extra)}")

    def error(self, message: str, extra: Dict[str, Any] = None):
        """Log error message"""
        self.logger.error(f"{message}{self._format_extra(extra)}")

    def warning(self, message: str, extra: Dict[str, Any] = None):
        """Log warning message"""
        self.logger.warning(f"{message}{self._format_extra(extra)}")

    def debug(self, message: str, extra: Dict[str, Any] = None):
        """Log debug message"""
        self.logger.debug(f"{message}{self._format_extra(extra)}")


# Global logger instance
logger = StructuredLogger("sql-query-generator")
