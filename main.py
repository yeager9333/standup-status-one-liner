#!/usr/bin/env python3
"""Standup Status one-liner entry.

Reads the single-line status update from ``entry.txt`` next to this
script and drops an exact copy into ``$MAKEFUN_OUTPUT_DIR/entry.txt``.

Pure standard library, no network, no side effects beyond the copy.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

SOURCE_NAME = "entry.txt"
DEST_NAME = "entry.txt"
MAX_BYTES = 1_048_576  # 1 MiB ceiling from the competition gate


def die(message: str) -> "NoReturn":
    """Print an error to stderr and exit non-zero, loudly."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def looks_like_text(blob: bytes) -> bool:
    """Reject binary payloads: no NUL bytes, decodes as UTF-8."""
    if b"\x00" in blob:
        return False
    try:
        blob.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")

    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    if not source.is_file():
        die(f"missing source file: {source}")

    blob = source.read_bytes()
    if len(blob) > MAX_BYTES:
        die(f"{SOURCE_NAME} is {len(blob)} bytes, over the 1 MiB limit")
    if not looks_like_text(blob):
        die(f"{SOURCE_NAME} is not plain UTF-8 text")

    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / DEST_NAME
    target.write_bytes(blob)

    copied = target.read_bytes()
    if copied != blob:
        die("verification failed: copied file differs from source")

    print(f"wrote {target} ({len(blob)} bytes, byte-identical)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
