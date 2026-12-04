#!/usr/bin/env python3
"""news-image-20261203 entrypoint (v2 — winner format).

The finished picture is composed ahead of time by compose.py: a broadsheet
"world on one page" for Thursday 3 December 2026 — huge serif date, UTC
timeline, one big hero story (Bitcoin bleeds, drawn candlestick chart with
a giant -12%, WHY IT MATTERS, world map with numbered pins), 12 numbered
story cards with small drawn scenes and status tags, an ALSO-ON list of 18
more dated stories, a DATE CHECK box and a legend strip. 31 dated stories
in all. Every scene is drawn in code; no photographs anywhere.

This program only checks the contest limits and copies that picture,
byte-for-byte, to $MAKEFUN_OUTPUT_DIR/entry.png — the file the grader
reads. The output keeps the name entry.png although the bytes are JPEG;
the two are told apart from their first bytes. Copying instead of
re-drawing keeps two runs byte-identical.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def read_jpeg_size(path):
    """Return (width, height) from a JPEG's SOF marker, or None."""
    with open(path, "rb") as fh:
        if fh.read(2) != b"\xff\xd8":
            return None
        while True:
            marker = fh.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                return None
            if marker[1] in (0xC0, 0xC1, 0xC2):
                fh.read(3)
                height, width = struct.unpack(">HH", fh.read(4))
                return width, height
            (length,) = struct.unpack(">H", fh.read(2))
            fh.seek(length - 2, 1)


def main():
    if not os.path.isfile(SOURCE):
        print("entry.jpg is missing next to main.py", file=sys.stderr)
        return 1
    nbytes = os.path.getsize(SOURCE)
    if nbytes > MAX_BYTES:
        print(f"entry.jpg is {nbytes} bytes, above the 1 MiB cap",
              file=sys.stderr)
        return 1
    dims = read_jpeg_size(SOURCE)
    if dims is None:
        print("entry.jpg does not start with a JPEG marker", file=sys.stderr)
        return 1
    if dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        print(f"entry.jpg is {dims[0]}x{dims[1]}, above 1024x1024",
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    print(f"wrote {target} ({nbytes} bytes, {dims[0]}x{dims[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
