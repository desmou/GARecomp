#!/usr/bin/env python3
"""Places the code overlay of Galerians: Ash (USA) where the translator takes it.

    galerians_overlay.py <disc.iso> <game folder>

The game loads DATA/OVER0.BD2 after its boot program, past the program's own memory: the file's first 2048 bytes are a
header the game skips, and the rest lands at 0x002E7000 and is called through function pointers. The ELF declares no
segment there, so the translator does not know the area holds code. This writes that image, read from the player's own
disc and checked against the retail file, to <game folder>/overlays/002E7000_<CRC32>.bin; port.sh then translates it as
a fixed-base module, which the runtime uses only while its code words are in memory.
"""
import binascii
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = 0x002E7000
HEADER = 0x800
FILE = "DATA/OVER0.BD2"
SIZE = 81920
SHA256 = "c7d8b9a045893f78c76b6cc57170db9490ce51ce104fe55d37ba0a05b98cf023"


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__.strip())
    iso, game = Path(argv[1]), Path(argv[2])
    disc_py = Path(__file__).resolve().parents[1] / "ps2-native-recomp/scripts/disc.py"
    if not disc_py.is_file():  # the launcher's layout: the translator beside this scripts folder's parent
        disc_py = Path(game).resolve().parents[1] / "scripts/disc.py"
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-I", str(disc_py), "extract", str(iso), tmp, FILE], check=True,
                       stdout=subprocess.DEVNULL)
        data = (Path(tmp) / FILE).read_bytes()
    if len(data) != SIZE or hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit(f"{FILE} on this disc differs from the USA retail disc; use an unmodified image of your own disc.")
    image = data[HEADER:]
    folder = game / "overlays"
    folder.mkdir(parents=True, exist_ok=True)
    name = "%08X_%08X.bin" % (BASE, binascii.crc32(image) & 0xFFFFFFFF)
    target = folder / name
    if not target.is_file() or target.read_bytes() != image:
        part = target.with_suffix(".part")
        part.write_bytes(image)
        os.replace(part, target)
    print(f"overlay {name}: {len(image)} bytes at {BASE:#010x}")


if __name__ == "__main__":
    main(sys.argv)
