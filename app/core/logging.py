"""Logging configuration"""
import logging
import sys
from app.core.config import settings

# Configure logging format
logging_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Remove default handlers
logging.root.handlers = []

# Create logger
logger = logging.getLogger()
logger.setLevel(settings.log_level)

# Stream handler
log_handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(logging_format)
log_handler.setFormatter(formatter)
logger.addHandler(log_handler)

# Configure uvicorn logging
logging.getLogger("uvicorn").setLevel(settings.log_level)
logging.getLogger("uvicorn.access").setLevel(settings.log_level)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)
