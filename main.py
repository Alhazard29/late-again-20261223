#!/usr/bin/env python3
"""Write one funny one-line excuse for being late to /output/entry.txt.

The excuse is assembled from its three beats (apology, scene, closing
flip) and validated against the contest limits before anything is
written, so a future edit that breaks the one-line / 160-character
rules fails loudly instead of producing an invalid entry.
"""

import os
import tempfile
from pathlib import Path

MAX_CHARS = 160
OUTPUT_PATH = Path("/output/entry.txt")

# Beat 1: the apology a boss actually hears.
# Beat 2: the scene -- a neighbor, a precise time, a lie exposed.
# Beat 3: the short closing flip that raises the stakes.
BEATS = (
    "Sorry I'm late.",
    "At 7:12 my neighbor returned my umbrella and asked why I was "
    "dressed for the job I told her I'd quit.",
    "She's telling my mother.",
)


def build_entry() -> bytes:
    """Join the beats into one line and return the exact file bytes."""
    line = " ".join(BEATS)
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, limit is {MAX_CHARS}")
    return (line + "\n").encode("utf-8")


def write_atomically(path: Path, payload: bytes) -> None:
    """Write payload to path via a temp file in the same directory.

    The temp file is created next to the destination so os.replace is
    an atomic rename on one filesystem; its mode is set to 0644 before
    the rename so the visible file never exists with other permissions.
    The output directory itself is only created if missing -- its mode
    and ownership are never touched.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(payload)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    write_atomically(OUTPUT_PATH, build_entry())


if __name__ == "__main__":
    main()
