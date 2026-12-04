#!/usr/bin/env python3
"""Entrypoint for the news-image-20261203 entry. Stdlib only.

Reads ./entry.jpg, checks it is a JPEG of at most 1,048,576 bytes and
at most 1024x1024 pixels, then copies it byte-for-byte to
$MAKEFUN_OUTPUT_DIR/entry.png (creating the output directory if
needed) and prints a short confirmation. No network, no randomness.
"""

import os
import shutil
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024


def jpeg_size(path):
    """Return (width, height) parsed from the JPEG SOF marker."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg is not a JPEG (missing SOI marker)")
    i = 2
    while i < len(data) - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker == 0xFF:  # padding byte, skip it
            i += 1
            continue
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0 / SOF1 / SOF2
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        if seg_len < 2:
            raise ValueError("corrupt JPEG segment length")
        i += 2 + seg_len
    raise ValueError("no SOF marker found in entry.jpg")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    if not os.path.isfile(src):
        print("entry.jpg not found next to main.py", file=sys.stderr)
        return 1
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        print("entry.jpg is %d bytes, over the 1 MiB limit" % size,
              file=sys.stderr)
        return 1
    try:
        width, height = jpeg_size(src)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if width > MAX_DIM or height > MAX_DIM:
        print("entry.jpg is %dx%d, over the 1024x1024 limit"
              % (width, height), file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("OK: entry.jpg %dx%d, %d bytes -> %s" % (width, height, size, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
