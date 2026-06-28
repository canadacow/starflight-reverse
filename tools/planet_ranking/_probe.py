"""Empirically locate the seed (and thus the field frame) by testing every
byte offset in the planet instance against the known seed."""
import re
import pathlib

ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
h = (ROOT / "starflt1-out/data/instance.h").read_text()
b = (ROOT / "starflt1-in/Starb.com").read_bytes()
ss = (ROOT / "src/emul/starsystem.h").read_text()

known = {}
for m in re.finditer(
    r"\.instanceoffset=0x([0-9a-f]+), \.starsystemoffset=0x[0-9a-f]+,"
    r" \.species=(\d+), \.x=\s*\d+, \.y=\s*\d+, \.orbit=(\d+), \.seed=0x([0-9a-f]+)",
    ss):
    known[int(m.group(1), 16)] = int(m.group(4), 16)

def u16(off):
    return b[off] | (b[off + 1] << 8)

# For each candidate offset, count how many planets have u16(off+k)==seed
best = []
for k in range(-8, 28):
    match = 0
    for off, seed in known.items():
        pos = off + k
        if 0 <= pos < len(b) - 1 and u16(pos) == seed:
            match += 1
    best.append((match, k))
best.sort(reverse=True)
print("offset (rel to instanceoffset) : #planets where u16==seed")
for match, k in best[:8]:
    print(f"  k={k:+d}: {match}/{len(known)}")

# also test single-byte and absolute (seed stored elsewhere?)
# show the raw bytes of Earth (0x10ad) and a neighbor for inspection
for off in (0x10ad, 0x10b8, 0x10c3):
    row = " ".join(f"{b[off+i]:02x}" for i in range(0, 26))
    print(f"  inst 0x{off:04x} seed=0x{known.get(off,0):04x}: {row}")
