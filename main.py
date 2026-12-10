#!/usr/bin/env python3
"""Write Mom's most repeated line to ``/output/entry.txt``.

The gate is 1-200 characters of UTF-8 text, one line only.  The line
is kept in one named constant and validated before anything touches
disk, so an edit that breaks the gate fails loudly here instead of
silently producing an entry the grader would reject.

The write is atomic (temporary file in the destination directory,
then ``os.replace``), so a reader never observes a half-written file,
and the bytes are fixed: UTF-8, LF line ending, exactly one trailing
newline.  Standard library only, no network, no randomness, no clock
-- both grading runs produce identical output.
"""

import os
import tempfile
from pathlib import Path

# The entry: one line, 48 characters (gate: 1-200).  Quoted exactly
# as she says it, count and all -- she never actually reaches three,
# because the router threat always works at two.
LINE = "“手机先放下，饭都凉了！我数到三——一、二……你再不动，我就拔路由器，咱俩一起吃这顿没网的饭！”"

MIN_LENGTH = 1
MAX_LENGTH = 200
OUTPUT_PATH = Path("/output/entry.txt")


def validate_line(line: str) -> str:
    """Return ``line`` unchanged, or raise if it breaks the gate.

    Checks, in order: it is text, it is non-empty after stripping,
    it fits the 1-200 character limit, and it is a single line with
    no surrounding space.
    """
    if not isinstance(line, str):
        raise TypeError(f"line must be str, got {type(line).__name__}")
    if not MIN_LENGTH <= len(line) <= MAX_LENGTH:
        raise ValueError(
            f"line is {len(line)} characters; "
            f"the gate allows {MIN_LENGTH}-{MAX_LENGTH}"
        )
    if line != line.strip() or "\n" in line or "\r" in line:
        raise ValueError("line must be one line with no surrounding space")
    return line


def write_entry(path: Path = OUTPUT_PATH) -> Path:
    """Validate the line and atomically write it to ``path``.

    The parent directory is created if needed.  Writing via a
    temporary file in the same directory keeps ``os.replace`` on one
    filesystem, so the destination is swapped in whole rather than
    truncated and refilled.
    """
    text = validate_line(LINE) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=path.parent, prefix=path.name + ".", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
        # mkstemp creates the temp file 0600 and os.replace preserves
        # that mode; the grader runs as a different user, so make the
        # published file world-readable before exiting.
        os.chmod(path, 0o644)
    except BaseException:
        # Never leave a stray temporary file behind on failure.
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    return path


def main() -> int:
    """Entry point: write the entry file and report success."""
    write_entry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
