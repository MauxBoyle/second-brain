# secondbrain

## Installation

Clone the repository, then install the project and its dependencies:

```bash
uv sync
```

## Usage

Run via the CLI entrypoint:

```bash
uv run secondbrain
```

Run with the development environment:

```bash
uv run --env-file .env secondbrain
```

Or run it as a Python module:

```bash
uv run python -m secondbrain
```

## Environment Variables

`.env.example` is the environment template. Copy it to `.env` for development.

- `LOG_LEVEL` defaults to `INFO`. The supplied `.env` sets it to `DEBUG` for verbose console output.
- `LOG_FILE` defaults to `app.log` and controls where file logs are written.

`uv run --env-file .env` loads the development environment explicitly; environment files are not loaded automatically.

Console and file logs use a compact format with second-precision timestamps:

```text
2026-07-11 14:03:09 | INF | app.py:56 | Hello from secondbrain!
```

Standard levels are abbreviated as `TRC`, `DBG`, `INF`, `SUC`, `WRN`, `ERR`,
and `CRT`. The console uses `LOG_LEVEL`; the file keeps all messages at `DEBUG`
or above and rotates at 50 KB while retaining one rotated file.

## Testing

Run tests:

```bash
uv run pytest
```

Run tests with coverage:

```bash
uv run pytest --cov
```

## Documentation

Preview documentation locally:

```bash
uv run python scripts/serve_docs.py
```

Build static documentation:

```bash
uv run mkdocs build
```
