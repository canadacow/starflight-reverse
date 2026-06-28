"""Read the PLANET data file (directory idx 0x20, fileno=2, start 0x658f0,
size 0x550) and test whether it contains 32-byte PLANET records whose
PLAN-TSEED (offset +7) matches known per-planet seeds."""
import re, pathlib
ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
b = (ROOT / "starflt1-in/Starb.com").read_bytes()
ss = (ROOT / "src/emul/starsystem.h").read_text()

seeds = set()
for m in re.finditer(r"\.seed=0x([0-9a-f]+)\}\}", ss):
    seeds.add(int(m.group(1), 16))
# also grab from PLANETENTRY lines
for m in re.finditer(r"\.orbit=\d+, \.seed=0x([0-9a-f]+)", ss):
    seeds.add(int(m.group(1), 16))
print(f"distinct known seeds: {len(seeds)} (e.g. {sorted(list(seeds))[:6]})")

FSTART = 0x658f0
SIZE = 0x550
# try a few file->Starb mappings
for label, mem in [("raw", FSTART), ("-0x3e800", FSTART - 0x3e800),
                   ("-0x3e800+0x1000", FSTART - 0x3e800 + 0x1000),
                   ("-0x3d800", FSTART - 0x3d800)]:
    if mem < 0 or mem + SIZE > len(b):
        print(f"  mapping {label}: out of range ({hex(mem)})"); continue
    region = b[mem:mem + SIZE]
    # test record sizes
    hits = {}
    for rec in (22, 26, 32):
        c = 0
        for off in range(0, SIZE - 8, rec):
            ts = region[off + 7] | (region[off + 8] << 8)
            if ts in seeds:
                c += 1
        hits[rec] = c
    print(f"  mapping {label} @ {hex(mem)}: seed-at-+7 hits per recsize {hits}")
    # show first 64 bytes
    print("   ", " ".join(f"{x:02x}" for x in region[:48]))
