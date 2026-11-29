#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261128.

Copies the frontpage poster (poster.png, 1024x1024) from the bot
directory into the output directory and verifies it before finishing.
Standard library only. No network access.
"""
import hashlib
import os
import shutil
import struct
import sys


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def read_png_size(path):
    """Return (width, height) parsed from a PNG IHDR chunk, stdlib only."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        fail("poster.png is not a PNG file (bad magic bytes)")
    if header[12:16] != b"IHDR":
        fail("poster.png has no IHDR chunk where expected")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def has_idat_chunk(path):
    """Check the PNG actually carries image data (an IDAT chunk)."""
    with open(path, "rb") as handle:
        data = handle.read()
    return b"IDAT" in data


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR", ".")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    source = os.path.join(bot_dir, "poster.png")
    if not os.path.isfile(source):
        fail("poster.png not found in bot directory: " + bot_dir)
    width, height = read_png_size(source)
    if (width, height) != (1024, 1024):
        fail("poster.png is %dx%d, expected 1024x1024" % (width, height))
    if not has_idat_chunk(source):
        fail("poster.png has no IDAT chunk (no image data)")
    source_size = os.path.getsize(source)
    if source_size < 50000:
        fail("poster.png is only %d bytes, too small for a dense frontpage" % source_size)
    source_digest = sha256_of(source)
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "poster.png")
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    if size == 0:
        fail("copied poster.png is empty")
    if sha256_of(target) != source_digest:
        fail("copied poster.png differs from the source file")
    print("poster.png: %dx%d, %d bytes, sha256 %s" % (width, height, size, source_digest))
    print("OK: poster written to " + target)


if __name__ == "__main__":
    main()
