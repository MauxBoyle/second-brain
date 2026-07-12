"""Tests for the quick-thought command-line interface."""

import os
import re
import tomllib
from datetime import datetime
from pathlib import Path

import pytest
from click.testing import CliRunner

import secondbrain.app as app


class FixedDatetime(datetime):
    """Return a stable local date for filename assertions."""

    @classmethod
    def now(cls, tz=None):
        return cls(2026, 7, 12, 23, 59, 59, tzinfo=tz)


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture(autouse=True)
def _clean_storage_environment(monkeypatch):
    monkeypatch.delenv("SECOND_BRAIN_STORAGE_DIR", raising=False)
    yield
    os.environ.pop("SECOND_BRAIN_STORAGE_DIR", None)


@pytest.fixture(autouse=True)
def _fixed_local_date(monkeypatch):
    monkeypatch.setattr(app, "datetime", FixedDatetime, raising=False)


def invoke_new(runner, thought, storage_dir):
    return runner.invoke(
        app.main,
        ["new", thought],
        env={"SECOND_BRAIN_STORAGE_DIR": str(storage_dir)},
    )


def created_path(result):
    assert result.output.startswith("Created ")
    return Path(result.output.removeprefix("Created ").strip())


def test_new_writes_exact_markdown_and_reports_absolute_path(runner, tmp_path):
    storage_dir = tmp_path / "nested" / "thoughts"

    result = invoke_new(runner, "My brilliant idea about caching", storage_dir)

    assert result.exit_code == 0
    path = created_path(result)
    assert path.is_absolute()
    assert path.parent == storage_dir
    assert path.read_text(encoding="utf-8") == "My brilliant idea about caching\n"


def test_new_uses_process_environment_and_creates_directory(runner, tmp_path):
    storage_dir = tmp_path / "does" / "not" / "exist"

    result = invoke_new(runner, "environment configured thought", storage_dir)

    assert result.exit_code == 0
    assert storage_dir.is_dir()
    assert created_path(result).parent == storage_dir


def test_new_loads_dotenv_from_current_working_directory(runner, tmp_path):
    storage_dir = tmp_path / "from dotenv"
    work_dir = tmp_path / "project"
    work_dir.mkdir()

    with runner.isolated_filesystem(temp_dir=work_dir):
        Path(".env").write_text(
            f"SECOND_BRAIN_STORAGE_DIR={storage_dir}\n", encoding="utf-8"
        )
        result = runner.invoke(app.main, ["new", "loaded automatically"])

    assert result.exit_code == 0
    assert created_path(result).parent == storage_dir


def test_exported_environment_overrides_dotenv(runner, tmp_path):
    dotenv_dir = tmp_path / "dotenv"
    exported_dir = tmp_path / "exported"
    work_dir = tmp_path / "project"
    work_dir.mkdir()

    with runner.isolated_filesystem(temp_dir=work_dir):
        Path(".env").write_text(
            f"SECOND_BRAIN_STORAGE_DIR={dotenv_dir}\n", encoding="utf-8"
        )
        result = runner.invoke(
            app.main,
            ["new", "export wins"],
            env={"SECOND_BRAIN_STORAGE_DIR": str(exported_dir)},
        )

    assert result.exit_code == 0
    assert created_path(result).parent == exported_dir
    assert not dotenv_dir.exists()


def test_new_defaults_to_second_brain_under_home(runner, tmp_path):
    home = tmp_path / "isolated-home"
    home.mkdir()

    result = runner.invoke(
        app.main,
        ["new", "default location"],
        env={"HOME": str(home)},
    )

    assert result.exit_code == 0
    assert created_path(result).parent == home / "second_brain"


def test_filename_uses_local_date_and_shortest_prefix_with_15_unicode_letters(
    runner, tmp_path
):
    thought = "123 Café crème — déjà vu! letters after the limit"

    result = invoke_new(runner, thought, tmp_path)

    assert result.exit_code == 0
    assert created_path(result).name == "26-07-12_123 Café crème _ déjà vu.md"


@pytest.mark.parametrize(
    ("thought", "expected_prefix"),
    [
        ("Keep: letters/digits 42, under_score-and-dash", "Keep_ letters_digi"),
        ("Hi!!!...there???friend", "Hi_there_friend"),
        ("!!! 💡 ???", "thought"),
    ],
)
def test_filename_prefix_is_sanitized(runner, tmp_path, thought, expected_prefix):
    result = invoke_new(runner, thought, tmp_path)

    assert result.exit_code == 0
    filename = created_path(result).name
    assert filename == f"26-07-12_{expected_prefix}.md"
    assert re.fullmatch(r"26-07-12_[\w\- ]+\.md", filename, re.UNICODE)


def test_duplicate_names_get_incrementing_suffixes_without_overwriting(
    runner, tmp_path
):
    thought = "A repeatable thought"

    results = [invoke_new(runner, thought, tmp_path) for _ in range(3)]

    assert [result.exit_code for result in results] == [0, 0, 0]
    assert [created_path(result).name for result in results] == [
        "26-07-12_A repeatable thou.md",
        "26-07-12_A repeatable thou_1.md",
        "26-07-12_A repeatable thou_2.md",
    ]
    assert [
        path.read_text(encoding="utf-8") for path in sorted(tmp_path.iterdir())
    ] == [
        f"{thought}\n",
        f"{thought}\n",
        f"{thought}\n",
    ]


def test_write_failure_is_a_concise_click_error(runner, tmp_path):
    storage_path = tmp_path / "not-a-directory"
    storage_path.write_text("occupied", encoding="utf-8")

    result = invoke_new(runner, "cannot be written", storage_path)

    assert result.exit_code == 1
    assert "Error: Could not create thought:" in result.output
    assert "Traceback" not in result.output
    assert storage_path.read_text(encoding="utf-8") == "occupied"


def test_cli_help_lists_new_command(runner):
    result = runner.invoke(app.main, ["--help"])

    assert result.exit_code == 0
    assert "Usage:" in result.output
    assert "new" in result.output


def test_both_console_entry_points_are_exposed():
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]

    assert project["scripts"] == {
        "second_brain": "secondbrain.app:main",
        "secondbrain": "secondbrain.app:main",
    }
