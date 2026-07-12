import os
import re

from loguru import logger

from secondbrain.app import configure_logging, main

LOG_LINE = re.compile(
    r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}"
    r" \| (?P<level>[A-Z]{3}) \| [^:]+:\d+ \| (?P<message>.*)"
)


def test_main_logs_compact_greeting_to_console_and_file(capfd):
    main()

    console_line = capfd.readouterr().err.strip()
    file_line = open(os.environ["LOG_FILE"], encoding="utf-8").read().strip()

    for line in (console_line, file_line):
        match = LOG_LINE.fullmatch(line)
        assert match is not None
        assert match["level"] == "INF"
        assert match["message"] == "Hello from secondbrain!"


def test_standard_levels_are_abbreviated_for_console_and_file(capfd, monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "TRACE")
    configure_logging()

    levels = {
        "TRACE": "TRC",
        "DEBUG": "DBG",
        "INFO": "INF",
        "SUCCESS": "SUC",
        "WARNING": "WRN",
        "ERROR": "ERR",
        "CRITICAL": "CRT",
    }
    for level in levels:
        logger.log(level, f"message at {level}")

    console = capfd.readouterr().err
    file_output = open(os.environ["LOG_FILE"], encoding="utf-8").read()
    for level, abbreviation in levels.items():
        expected = f"| {abbreviation} | test_app.py:"
        assert expected in console
        assert f"message at {level}" in console
        if level == "TRACE":
            assert expected not in file_output
            assert f"message at {level}" not in file_output
        else:
            assert expected in file_output
            assert f"message at {level}" in file_output


def test_configured_console_level_and_debug_file_level_are_preserved(
    capfd, monkeypatch
):
    monkeypatch.setenv("LOG_LEVEL", "ERROR")
    configure_logging()

    logger.debug("file only")
    logger.error("console and file")

    console = capfd.readouterr().err
    file_output = open(os.environ["LOG_FILE"], encoding="utf-8").read()
    assert "file only" not in console
    assert "console and file" in console
    assert "file only" in file_output
    assert "console and file" in file_output
