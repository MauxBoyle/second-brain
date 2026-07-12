# Usage

## Installation

Clone the repository and install dependencies:

```bash
uv sync
```

## Running

Via the CLI entrypoint:

```bash
uv run secondbrain                          # production defaults
uv run --env-file .env secondbrain          # dev settings
```

Or as a Python module:

```bash
uv run python -m secondbrain
```

## Environment Variables

| Variable    | Default    | Description                          |
|-------------|------------|--------------------------------------|
| `LOG_LEVEL` | `INFO`     | Console log level (DEBUG, INFO, …)   |
| `LOG_FILE`  | `app.log`  | Path to the log file                 |

Copy `.env.example` to `.env` for development defaults, then run with `uv run --env-file .env`.

## Logging

Both console and file logs use timestamps precise to the second, abbreviated level
names, and a pipe after the source line number:

```text
2026-07-11 14:03:09 | INF | app.py:56 | Hello from secondbrain!
```

| Level      | Display |
|------------|---------|
| `TRACE`    | `TRC`   |
| `DEBUG`    | `DBG`   |
| `INFO`     | `INF`   |
| `SUCCESS`  | `SUC`   |
| `WARNING`  | `WRN`   |
| `ERROR`    | `ERR`   |
| `CRITICAL` | `CRT`   |

The console threshold is controlled by `LOG_LEVEL`. File logging remains fixed at
`DEBUG`, rotates at 50 KB, and retains one rotated file.
