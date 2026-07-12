import os
import re
import sys
from datetime import datetime
from pathlib import Path

import click
from dotenv import load_dotenv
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


def _thought_prefix(thought):
    """Build a readable, filename-safe prefix from a thought."""
    letter_count = 0
    leading_text = thought
    for index, character in enumerate(thought):
        if character.isalpha():
            letter_count += 1
        if letter_count == 15:
            leading_text = thought[: index + 1]
            break

    sanitized = "".join(
        character
        if character.isalpha() or character.isdigit() or character in {" ", "_", "-"}
        else "_"
        for character in leading_text
    )
    sanitized = re.sub(r"_+", "_", sanitized)
    if not any(character.isalpha() or character.isdigit() for character in sanitized):
        return "thought"
    return sanitized


def _write_thought(storage_dir, thought):
    """Create a uniquely named thought file and return its path."""
    storage_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{datetime.now():%y-%m-%d}_{_thought_prefix(thought)}"
    suffix = 0

    while True:
        numbered_suffix = "" if suffix == 0 else f"_{suffix}"
        path = storage_dir / f"{stem}{numbered_suffix}.md"
        try:
            with path.open("x", encoding="utf-8") as thought_file:
                thought_file.write(f"{thought}\n")
        except FileExistsError:
            suffix += 1
            continue
        return path.resolve()


@click.group()
def main():
    """Capture and manage thoughts in your second brain."""


@main.command()
@click.argument("text")
def new(text):
    """Save TEXT as a new Markdown thought."""
    load_dotenv(dotenv_path=Path.cwd() / ".env", override=False)
    configured_dir = os.environ.get("SECOND_BRAIN_STORAGE_DIR")
    storage_dir = (
        Path(configured_dir).expanduser()
        if configured_dir
        else Path.home() / "second_brain"
    )

    try:
        path = _write_thought(storage_dir, text)
    except OSError as error:
        raise click.ClickException(f"Could not create thought: {error}") from error

    click.echo(f"Created {path}")
