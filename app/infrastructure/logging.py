from loguru import logger
import sys
from pathlib import Path
import logging
import warnings

# Remove default handlers
logger.remove()

# Add stdout handler with custom format
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
    "<level>{message}</level>",
    level="INFO",
    enqueue=True,  # Thread-safe logging
)

# Add file handler for errors
logger.add(
    Path("logs/errors.log"),
    format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
    level="ERROR",
    rotation="10 MB",
    retention="10 days",
    compression="zip",
    enqueue=True,
)

# Add file handler for all logs
logger.add(
    Path("logs/app.log"),
    format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG",
    rotation="50 MB",
    retention="30 days",
    compression="zip",
    enqueue=True,
)


def get_logger(name: str = None):
    """Get a logger instance with optional name specification."""
    return logger


class InterceptHandler(logging.Handler):
    def emit(self, record):
        # Get corresponding Loguru level if it exists
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Find caller from where originated the logged message
        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


# Configure standard logging to use Loguru
logging.basicConfig(handlers=[InterceptHandler()], level=0)

# Also intercept warnings
warnings.simplefilter("always", DeprecationWarning)
warnings.formatwarning = lambda msg, *args, **kwargs: f"WARNING: {msg}"

__all__ = ["logger", "get_logger"]
