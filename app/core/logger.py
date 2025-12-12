"""Logging configuration for FinDocExtract."""

import structlog
import logging
import sys
from app.core.config import settings


def configure_logging():
    """Configure structured logging with structlog."""
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
    )
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.dev.set_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer() if settings.debug else structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, settings.log_level.upper(), logging.INFO)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = __name__):
    """Get a configured logger instance."""
    return structlog.get_logger(name)


# Initialize logging on module import
configure_logging()

# Convenience functions
logger = get_logger()


def log_info(message: str, **kwargs):
    """Log info level message with context."""
    logger.info(message, **kwargs)


def log_error(message: str, **kwargs):
    """Log error level message with context."""
    logger.error(message, **kwargs)


def log_warning(message: str, **kwargs):
    """Log warning level message with context."""
    logger.warning(message, **kwargs)


def log_debug(message: str, **kwargs):
    """Log debug level message with context."""
    logger.debug(message, **kwargs)
