#!/usr/bin/env python3
"""Copy the cutest-cat entry image to /output/entry.png and validate it.

Stdlib only, no network. Deterministic: same input produces a
byte-identical output file.
"""

import os
import shutil
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cat.png")
DST_DIR = "/output"
DST = os.path.join(DST_DIR, "entry.png")

MAX_BYTES = 1_048_576  # 1 MiB sealed-scorer gate
MAX_DIM = 1024         # max width/height in pixels
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Parse width/height from a PNG's IHDR chunk; raise ValueError if invalid."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file (bad magic bytes)")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SRC):
        print(f"error: source image not found: {SRC}", file=sys.stderr)
        return 1

    os.makedirs(DST_DIR, exist_ok=True)
    # Byte-identical copy: the entry image is shipped as generated, with no
    # resizing or re-encoding, so the output is exactly the approved cat.png.
    shutil.copyfile(SRC, DST)

    size = os.path.getsize(DST)
    if size > MAX_BYTES:
        print(f"error: entry.png is {size} bytes, over the 1 MiB limit", file=sys.stderr)
        return 1

    try:
        width, height = png_dimensions(DST)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if width > MAX_DIM or height > MAX_DIM:
        print(
            f"error: entry.png is {width}x{height}, over the {MAX_DIM}x{MAX_DIM} limit",
            file=sys.stderr,
        )
        return 1

    print(f"entry written: {DST} ({size} bytes, {width}x{height} PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
