# secondbrain

Capture quick thoughts as local Markdown files from the command line.

## Installation

Clone the repository, then install the project and its dependencies:

```bash
uv sync
```

## Usage

Capture a thought with the primary command:

```bash
uv run second_brain new "My brilliant idea about caching"
```

The original `secondbrain` command remains available as a compatibility alias:

```bash
uv run secondbrain new "My brilliant idea about caching"
```

You can also run the package as a Python module:

```bash
uv run python -m secondbrain new "My brilliant idea about caching"
```

The command prints the absolute path of the created file. The thought is stored
verbatim with one trailing newline.

## Environment Variables

By default, thoughts are stored in `~/second_brain`. Set
`SECOND_BRAIN_STORAGE_DIR` to use another directory:

```bash
export SECOND_BRAIN_STORAGE_DIR="$HOME/notes/thoughts"
uv run second_brain new "A thought in a custom location"
```

The `new` command automatically loads `.env` from the current working directory.
An already exported environment variable takes precedence over the value in
`.env`. See `.env.example` for a template.

- `SECOND_BRAIN_STORAGE_DIR` defaults to `~/second_brain` and controls where thoughts are written.
- `LOG_LEVEL` defaults to `INFO`. The supplied `.env` sets it to `DEBUG` for verbose console output.
- `LOG_FILE` defaults to `app.log` and controls where file logs are written.

## Filenames

Files use the local date and a readable prefix:

```text
26-07-12_My brilliant idea.md
```

The prefix is the shortest leading portion of the thought containing 15 Unicode
letters. Letters, digits, spaces, underscores, and hyphens are retained; other
characters become underscores, and repeated underscores are collapsed. If the
text produces no usable prefix, `thought` is used. Existing files are never
overwritten: duplicates receive `_1`, `_2`, and subsequent numeric suffixes.

## Logging

Console and file logs use a compact format with second-precision timestamps:

```text
2026-07-11 14:03:09 | INF | app.py:56 | Example message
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
