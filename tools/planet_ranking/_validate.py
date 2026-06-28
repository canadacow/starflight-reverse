"""Validate the PLANET instance field layout by checking that the stored
terrain-seed (tseed) matches the known per-planet seed for all 811 planets.

FIELDS03 instance ifields (base = instanceoffset + IHEADLEN):
  +0 life(1) +1 difficulty(1) +2 roughness(1) +3 lseed(2) +5 tseed(2)
  +7 aruin(2) +9 rruin(2) +11 phii(2)
IHEADLEN candidates tested below.
"""
import re
import pathlib
import collections

ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
h = (ROOT / "starflt1-out/data/instance.h").read_text()
b = (ROOT / "starflt1-in/Starb.com").read_bytes()
ss = (ROOT / "src/emul/starsystem.h").read_text()

# known seeds per planet instance from starsystem.h
known = {}
for m in re.finditer(
    r"\.instanceoffset=0x([0-9a-f]+), \.starsystemoffset=0x[0-9a-f]+,"
    r" \.species=(\d+), \.x=\s*\d+, \.y=\s*\d+, \.orbit=(\d+), \.seed=0x([0-9a-f]+)",
    ss):
    known[int(m.group(1), 16)] = dict(species=int(m.group(2)),
                                      orbit=int(m.group(3)), seed=int(m.group(4), 16))

# all PLANET-class instances
planet_offs = []
for m in re.finditer(
    r"\.instanceoffset=0x([0-9a-f]+), \.sib=0x[0-9a-f]+, \.prev=0x[0-9a-f]+,"
    r" \.off=0x[0-9a-f]+, \.class=0x20, \.species=0x[0-9a-f]+", h):
    planet_offs.append(int(m.group(1), 16))

print(f"PLANET instances: {len(planet_offs)}, known-seed planets: {len(known)}")

def u16(off):
    return b[off] | (b[off + 1] << 8)

for IHEAD in (0x0b, 0x0a, 0x0c, 0x09):
    match = tot = 0
    for off in planet_offs:
        if off not in known:
            continue
        tot += 1
        tseed = u16(off + IHEAD + 5)
        if tseed == known[off]["seed"]:
            match += 1
    print(f"IHEADLEN=0x{IHEAD:02x}: tseed==seed for {match}/{tot}")
