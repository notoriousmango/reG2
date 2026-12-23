#!/usr/bin/env python3
"""Pack the 11x11 syllables of Galmuri11 Bold 2.404 into 22 bytes per code point.

Source https://github.com/quiple/galmuri/blob/71e1cacf1437a11220307120e63e30bc275312d4/dist/Galmuri11-Bold.bdf
SHA-256 a206ee58122d22e71d5691d353933650828b94364d1a427e6380557753195352
See resources/glyphs/ko-LICENSE.txt for the font's copyright and SIL OFL 1.1.
"""
from pathlib import Path
import sys


def pack(path):
    syllables = {}
    lines = iter(path.read_text(encoding="utf-8").splitlines())
    for line in lines:
        if not line.startswith("ENCODING "):
            continue
        code = int(line.split()[1])
        if not 0xAC00 <= code <= 0xD7A3:
            continue
        box = next(s for s in lines if s.startswith("BBX "))
        width, height, x, y = map(int, box.split()[1:])
        if width not in (10, 11) or x != 0 or height + y != 11 or y not in (0, 1) or next(lines) != "BITMAP":
            raise ValueError(f"Unexpected bounds at U+{code:04X}")
        rows = bytes.fromhex("".join(next(lines) for _ in range(height)))
        if len(rows) != 2 * height or not any(rows) or code in syllables or next(lines) != "ENDCHAR":
            raise ValueError(f"Invalid bitmap at U+{code:04X}")
        syllables[code] = rows + bytes(2 * y)
    return b"".join(syllables[c] for c in range(0xAC00, 0xD7A4))


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "resources/glyphs/ko.bin"
    target.write_bytes(pack(Path(sys.argv[1])))
