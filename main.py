#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261206.

Copies the pre-rendered front page (entry.png, built by
generate_image.py) to $MAKEFUN_OUTPUT_DIR/entry.png after validating
it: PNG signature, 1024x1024 IHDR, every chunk CRC, and at most
1 MiB. Exits 1 on a corrupt image. Standard library only, no network.
The output directory itself is never deleted; only entry.png inside
it is written.
"""
import os
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
MAX_BYTES = 1_048_576


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    return 1


def validate_png(data):
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return "not a PNG (bad signature)"
    if len(data) > MAX_BYTES:
        return f"too large: {len(data)} bytes > {MAX_BYTES}"
    pos = 8
    width = height = None
    seen_iend = False
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return f"truncated chunk {ctype!r}"
        chunk_data = data[pos + 8:pos + 8 + length]
        (crc_stored,) = struct.unpack(">I", data[pos + 8 + length:end])
        crc_actual = zlib.crc32(ctype + chunk_data) & 0xFFFFFFFF
        if crc_actual != crc_stored:
            return f"bad CRC in chunk {ctype!r}"
        if ctype == b"IHDR":
            if length != 13:
                return "bad IHDR length"
            width, height = struct.unpack(">II", chunk_data[:8])
            if (width, height) != (1024, 1024):
                return f"wrong size: {width}x{height}, expected 1024x1024"
        if ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                return "trailing bytes after IEND"
            break
        pos = end
    if width is None:
        return "missing IHDR"
    if not seen_iend:
        return "missing IEND"
    return None


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        data = SRC.read_bytes()
    except OSError as exc:
        return fail(f"cannot read {SRC}: {exc}")
    problem = validate_png(data)
    if problem is not None:
        return fail(f"invalid entry.png: {problem}")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / "entry.png"
        target.write_bytes(data)
        # Read back and confirm the written bytes match exactly.
        if target.read_bytes() != data:
            return fail("written entry.png does not match source bytes")
    except OSError as exc:
        return fail(f"cannot write output: {exc}")
    print(f"wrote {out_dir / 'entry.png'} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
