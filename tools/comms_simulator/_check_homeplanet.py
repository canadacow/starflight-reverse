"""Read the ?HOME-PLANET byte (ENCOUNTER class field at +0x0b) of every
ENCOUNTER instance in the universe data, grouped by species.

SPACIAL-CONTEXT = ?HOME-PLANET + 1 per ENCSETUP (HYPER-OV.c:1311-1315),
so flag=1 encounters run the comm module in homeworld context."""
import re
import pathlib
import collections

h = pathlib.Path(r"C:\dev\starflight-reverse\starflt1-out\data\instance.h").read_text()
b = pathlib.Path(r"C:\dev\starflight-reverse\starflt1-in\Starb.com").read_bytes()

pat = re.compile(
    r"\{ \.instanceoffset=0x([0-9a-f]+), \.sib=0x[0-9a-f]+, \.prev=0x[0-9a-f]+,"
    r" \.off=0x[0-9a-f]+, \.class=0x3d, \.species=0x([0-9a-f]+) \}"
)
stats = collections.defaultdict(collections.Counter)
locs = collections.defaultdict(list)
for m in pat.finditer(h):
    off = int(m.group(1), 16)
    spec = int(m.group(2), 16)
    flag = b[off + 0x0B]
    stats[spec][flag] += 1
    if flag:
        locs[spec].append(hex(off))

names = {1: "ELOWAN", 2: "GAZURTOID", 3: "MECHAN", 4: "ANCIENT", 5: "NOMAD",
         6: "SPEMIN", 7: "THRYNN", 8: "VELOXI", 9: "UHLEK", 0xA: "VPROBE",
         0xB: "MINSTREL", 0x10: "?16", 0x12: "?18", 0x13: "BEACON", 0x15: "POLICE"}
for spec in sorted(stats):
    nm = names.get(spec, "?")
    print(f"species 0x{spec:02x} {nm:10s} ?HOME-PLANET counts: {dict(stats[spec])}")
