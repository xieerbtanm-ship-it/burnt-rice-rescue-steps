#!/usr/bin/env python3
"""Save the Burnt Rice: A Three-Step Kitchen Rescue.

Writes the exact entry text to /output/entry.txt (UTF-8, single
trailing newline, mode 0644), creating /output if needed.
Standard library only.
"""

import os
import re
import sys
from pathlib import Path

ENTRY = (
    "1) Off heat, lift the unburned top rice into a clean bowl with a "
    "spatula; leave the crust behind. 2) Lay a damp clean towel over the "
    "bowl for 3 minutes to absorb burnt aroma; remove it. 3) Fluff with "
    "a fork and discard any dark grains."
)

OUTPUT_PATH = Path("/output/entry.txt")


def validate(entry: str) -> None:
    """Gate: 1-280 characters and exactly three numbered steps."""
    if not 1 <= len(entry) <= 280:
        raise ValueError(
            f"entry must be 1-280 characters, got {len(entry)}"
        )
    steps = re.findall(r"(?:^|\s)([123])\)\s", entry)
    if steps != ["1", "2", "3"]:
        raise ValueError(
            f"entry must contain exactly three steps 1) 2) 3), got {steps}"
        )
    if entry != entry.strip() or "\n" in entry:
        raise ValueError("entry must be a single line without outer whitespace")


def main() -> int:
    validate(ENTRY)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    data = (ENTRY + "\n").encode("utf-8")
    # Write atomically-ish via a temp file in the same directory, then
    # replace, so a partial write never leaves a truncated entry.
    tmp_path = OUTPUT_PATH.with_suffix(".txt.tmp")
    fd = os.open(tmp_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        # os.write may accept only part of the buffer; loop until all
        # bytes are out, then flush to disk before the rename.
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            if written <= 0:
                raise OSError("short write while writing entry")
            view = view[written:]
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PATH)
    os.chmod(OUTPUT_PATH, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
