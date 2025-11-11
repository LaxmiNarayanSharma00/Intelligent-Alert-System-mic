# File: src/intelligent_alert_system/monitoring/logging_config.py

import sys
import logging
from logging.config import dictConfig

# (Req 6: System Monitoring)
# This configuration defines a structured JSON logger.
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "class": "pythonjsonlogger.jsonlogger.JsonFormatter",
            "format": "%(asctime)s %(process)s %(levelname)s %(name)s %(message)s"
        },
        "default": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        },
    },
    "handlers": {
        "json_console": {
            "class": "logging.StreamHandler",
            "stream": sys.stdout,
            "formatter": "json",
        },
        "default_console": {
            "class": "logging.StreamHandler",
            "stream": sys.stdout,
            "formatter": "default",
        },
    },
    "root": {
        # Use 'json_console' in production.
        # Use 'default_console' for cleaner local development.
        "handlers": ["default_console"],
        "level": "INFO",
    },
    "loggers": {
        "uvicorn": {
            "handlers": ["default_console"],
            "level": "INFO",
            "propagate": False,
        },
        "sqlalchemy": {
            "handlers": ["default_console"],
            "level": "WARNING",  # Set to INFO to see SQL, WARNING to hide
            "propagate": False,
        },
        "celery": {
            "handlers": ["default_console"],
            "level": "INFO",
            "propagate": False,
        },
        "intelligent_alert_system": {
            "handlers": ["default_console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

def setup_logging():
    """Applies the logging configuration."""
    # First, install the required logger:
    # pip install python-json-logger
    try:
        import pythonjsonlogger
        # If in a production-like env, switch to JSON
        # if os.getenv("ENV") == "prod":
        #    LOGGING_CONFIG["root"]["handlers"] = ["json_console"]
        #    ... (update other loggers)
        pass
    except ImportError:
        print("python-json-logger not found. Using default logging.")
        
    dictConfig(LOGGING_CONFIG)
    
    # After setup, you can get the logger in any file:
    # import logging
    # logger = logging.getLogger(__name__)
    # logger.info("This is a test log.")