#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — entry program.

Writes the badge presentation image to /output/entry.png.

The image ships in this repository as entry.png: a presentation of
the FIRST NOTE stamp from the Detail Passport of cathiewood.ai
(SYMPHONY Prelude Pass No. 923, Soundcheck FIRST NOTE badge #395,
personal melody D4 A5 G5 G4 D5 E5 C4 C4 — the site's public
keccak256(address) derivation). The program validates the image
against the competition gate (whole PNG, at most 1 MiB, at most
1024x1024) before writing it out, and reads the written file back
to confirm the bytes on disk are exactly the bytes it checked.
"""

import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
SOURCE = Path(__file__).with_name("entry.png")
OUTPUT = Path("/output/entry.png")
FALLBACK = Path(__file__).with_name("output") / "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_size(data: bytes) -> tuple[int, int]:
    """Width and height from the IHDR chunk; ValueError if not PNG."""
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check(data: bytes) -> None:
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    width, height = png_size(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"entry.png is {width}x{height}, over the 1024x1024 gate")


def publish(data: bytes) -> Path:
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def verify_written(written: Path, data: bytes) -> tuple[int, int]:
    """Re-read the published file and assert it is the checked image.

    Byte equality alone would pass a truncated-then-padded file only
    if the bytes matched, so also re-parse the dimensions from the
    bytes on disk and require them to equal the source dimensions.
    """
    on_disk = written.read_bytes()
    if on_disk != data:
        raise ValueError("readback does not match the checked image")
    width, height = png_size(on_disk)
    if (width, height) != png_size(data):
        raise ValueError("readback dimensions differ from the checked image")
    assert 0 < width <= MAX_DIM and 0 < height <= MAX_DIM
    return width, height


def main() -> int:
    try:
        data = SOURCE.read_bytes()
        check(data)
        written = publish(data)
        width, height = verify_written(written, data)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {written} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
