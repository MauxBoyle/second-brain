# Usage

## Installation

Clone the repository and install dependencies:

```bash
uv sync
```

## Capturing a thought

Use the primary `second_brain` command with the required thought text:

```bash
uv run second_brain new "My brilliant idea about caching"
```

On success, the command prints the absolute path of the new Markdown file:

```text
Created /home/me/second_brain/26-07-12_My brilliant idea.md
```

The original entry point remains available as a compatibility alias:

```bash
uv run secondbrain new "My brilliant idea about caching"
```

The package can also be run as a Python module:

```bash
uv run python -m secondbrain new "My brilliant idea about caching"
```

## Environment Variables

| Variable                   | Default          | Description                        |
|----------------------------|------------------|------------------------------------|
| `SECOND_BRAIN_STORAGE_DIR` | `~/second_brain` | Directory for Markdown thoughts    |
| `LOG_LEVEL`                | `INFO`           | Console log level (DEBUG, INFO, …) |
| `LOG_FILE`                 | `app.log`        | Path to the log file               |

The `new` command loads only `.env` in the current working directory. Values
already present in the process environment are not overwritten. For example:

```dotenv
SECOND_BRAIN_STORAGE_DIR=~/notes/thoughts
```

The destination directory and missing parent directories are created
automatically. If no storage directory is configured, thoughts are written to
`~/second_brain`.

## File format and naming

The thought text is written exactly as supplied followed by one newline. Files
are named with the local date in `YY-MM-DD` format and a readable text prefix:

```text
26-07-12_My brilliant idea.md
```

The prefix is the shortest leading portion of the thought containing 15 Unicode
letters; spaces and punctuation do not count toward that limit, although spaces
are retained. Filename sanitization keeps letters, digits, spaces, underscores,
and hyphens. Other characters are replaced with underscores, repeated
underscores are collapsed, and `thought` is used when nothing usable remains.

If a filename already exists, the new thought receives `_1`, then `_2`, and so
on. Existing files are never overwritten.

Copy `.env.example` to `.env` to start from the provided settings.

## Logging

Both console and file logs use timestamps precise to the second, abbreviated level
names, and a pipe after the source line number:

```text
2026-07-11 14:03:09 | INF | app.py:56 | Example message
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
