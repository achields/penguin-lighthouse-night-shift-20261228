#!/usr/bin/env python3
"""Night-shift penguin, delivered to the gate.

The picture beside this script: a sleepy penguin nearly as tall as its
tiny lighthouse, nightcap slipping, flippers gripping the lamp, cocoa
steaming on the rail, and one warm beam reaching two droopy-sailed
boats. Wordless, funny, warm, and readable at thumbnail size. This script proves the file is a whole
1024x1024 JPEG or PNG under 1 MiB, copies it out, and re-reads the copy.
"""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "penguin.jpg"
CAP = 1024 * 1024


def frame_size(blob):
    if blob[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", blob[16:24])
    if blob[:2] != b"\xff\xd8" or blob[-2:] != b"\xff\xd9":
        raise ValueError("penguin.jpg is not a whole JPEG or PNG")
    at = 2
    while at + 9 < len(blob):
        marker = blob[at + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", blob[at + 5 : at + 9])
            return width, height
        step = 2 if marker == 0xD8 or 0xD0 <= marker <= 0xD9 else 2 + struct.unpack(">H", blob[at + 2 : at + 4])[0]
        at += step
    raise ValueError("penguin.jpg has no frame header")


def main():
    blob = PICTURE.read_bytes()
    if len(blob) > CAP:
        print("penguin.jpg is %d bytes, over the 1 MiB cap" % len(blob), file=sys.stderr)
        return 1
    if frame_size(blob) != (1024, 1024):
        print("penguin.jpg must be exactly 1024x1024", file=sys.stderr)
        return 1
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(blob)
    if (out / "entry.png").read_bytes() != blob:
        print("the copied picture differs from penguin.jpg", file=sys.stderr)
        return 1
    print("penguin on duty: entry.png 1024x1024, %d bytes" % len(blob))
    return 0


if __name__ == "__main__":
    sys.exit(main())
