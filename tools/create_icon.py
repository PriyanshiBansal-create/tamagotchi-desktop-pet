"""Create a Windows ICO with the sizes used by Windows shell and high-DPI UI."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image


ICON_SIZES = (16, 32, 48, 64, 128, 256)


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python tools/create_icon.py <source.png> <output.ico>")
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    if not source.is_file():
        print(f"Icon source not found: {source}")
        return 1

    output.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        rgba = image.convert("RGBA")
        rgba.save(output, format="ICO", sizes=[(size, size) for size in ICON_SIZES])
    print(f"Created {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
