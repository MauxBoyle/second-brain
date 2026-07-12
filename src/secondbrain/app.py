import sys

from loguru import logger

_LEVEL_ABBREVIATIONS = {
    "TRACE": "TRC",
    "DEBUG": "DBG",
    "INFO": "INF",
    "SUCCESS": "SUC",
    "WARNING": "WRN",
    "ERROR": "ERR",
    "CRITICAL": "CRT",
}

_LOG_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss}</green>"
    " | <level>{extra[level_abbreviation]: <3}</level>"
    " | <cyan>{file.name}</cyan>:<cyan>{line}</cyan>"
    " | <level>{message}</level>"
)


def _add_level_abbreviation(record):
    """Add a compact level name to a Loguru record."""
    level_name = record["level"].name
    record["extra"]["level_abbreviation"] = _LEVEL_ABBREVIATIONS.get(
        level_name, level_name[:3].upper()
    )


def configure_logging():
    """Configure loguru for console and file logging.

    Removes the default handler and sets up:
    - stderr handler at LOG_LEVEL (default: INFO, configurable via env var)
    - File handler at DEBUG level writing to LOG_FILE (default: app.log)
    """
    import os

    log_level = os.environ.get("LOG_LEVEL", "INFO")
    log_file = os.environ.get("LOG_FILE", "app.log")
    logger.remove()
    logger.configure(patcher=_add_level_abbreviation)
    logger.add(sys.stderr, level=log_level, format=_LOG_FORMAT)
    logger.add(
        log_file,
        level="DEBUG",
        format=_LOG_FORMAT,
        rotation="50 KB",
        retention=1,
    )


@logger.catch
def main():
    """Run the application.

    Configures logging and prints a greeting to verify the setup works.
    """
    configure_logging()
    logger.info("Hello from secondbrain!")
