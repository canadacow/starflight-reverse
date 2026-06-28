"""Decode hardcoded surface coordinates of every MESSAGE/ARTIFACT node.

Encoding (calibrated on Mars's polar station and Earth Base One):
  X word at +0x0d: 0..2304 across 360 deg, 1152 = 0 deg, lon = (1152-X)/6.4 degW
  Y word at +0x0f: 0..960 across 180 deg, lat = (Y-480)/(16/3) degN
"""
import re
import pathlib
import numpy as np
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.setrecursionlimit(10000)
import search as S

h = pathlib.Path(r"C:\dev\starflight-reverse\starflt1-out\data\instance.h").read_text()
b = pathlib.Path(r"C:\dev\starflight-reverse\starflt1-in\Starb.com").read_bytes()

pat = re.compile(
    r"\{ \.instanceoffset=0x([0-9a-f]+), \.sib=0x([0-9a-f]+), \.prev=0x([0-9a-f]+),"
    r" \.off=0x([0-9a-f]+), \.class=0x([0-9a-f]+), \.species=0x([0-9a-f]+) \}"
)
nodes = {int(m.group(1), 16): dict(cls=int(m.group(5), 16))
         for m in pat.finditer(h)}


def fmt(x, y):
    lon = (1152 - x) / 6.4
    lat = (y - 480) * 3 / 16
    we = "W" if lon >= 0 else "E"
    ns = "N" if lat >= 0 else "S"
    return f"{abs(lat):5.1f}{ns} x {abs(lon):5.1f}{we}"


print("all placed (nonzero-coord) MESSAGE/ARTIFACT nodes:")
for off, n in sorted(nodes.items()):
    if n["cls"] not in (0x1B, 0x1C):
        continue
    x = int.from_bytes(b[off + 0x0D:off + 0x0F], "little")
    y = int.from_bytes(b[off + 0x0F:off + 0x11], "little")
    if x == 0 and y == 0:
        continue
    kind = "ARTIFACT" if n["cls"] == 0x1C else "MESSAGE "
    print(f"  0x{off:04x} {kind} raw=({x:4d},{y:3d})  {fmt(x, y)}")

# Earth land check: convert Earth's two sites to mercator cells
natives = S.load_natives()
earth = S.native_to_grid(natives[S.EARTH_SEED])
print("\nEarth hand-drawn map at the landmark cells:")
for (x, y, label) in [(484, 543, "Earth Base One 12N x 104W"),
                      (429, 593, "second Earth ruin")]:
    col, row = x // 48, y // 40
    v = int(earth[row, col])
    around = earth[max(0, row - 1):row + 2, max(0, col - 1):col + 2]
    print(f"  {label}: cell(col={col},row={row}) height={v} "
          f"({'LAND' if v >= 0 else 'WATER'}); 3x3 neighborhood:\n{np.array(around)}")
