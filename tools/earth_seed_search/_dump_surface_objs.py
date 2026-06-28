"""Dump raw class bytes of MESSAGE/ARTIFACT instances under Earth (0x10ad)
and Mars (0x10a2) to find surface coordinates."""
import re
import pathlib

h = pathlib.Path(r"C:\dev\starflight-reverse\starflt1-out\data\instance.h").read_text()
b = pathlib.Path(r"C:\dev\starflight-reverse\starflt1-in\Starb.com").read_bytes()

pat = re.compile(
    r"\{ \.instanceoffset=0x([0-9a-f]+), \.sib=0x([0-9a-f]+), \.prev=0x([0-9a-f]+),"
    r" \.off=0x([0-9a-f]+), \.class=0x([0-9a-f]+), \.species=0x([0-9a-f]+) \}"
)
nodes = {}
for m in pat.finditer(h):
    off = int(m.group(1), 16)
    nodes[off] = dict(sib=int(m.group(2), 16), prev=int(m.group(3), 16),
                      cls=int(m.group(5), 16), spec=int(m.group(6), 16))

CLASSNAMES = {0x1b: "MESSAGE", 0x1c: "ARTIFACT"}
all_objs = [(off, n) for off, n in sorted(nodes.items()) if n["cls"] in CLASSNAMES]
print(f"total MESSAGE/ARTIFACT nodes: {len(all_objs)}")
print("first 40 (offset, class, prev, sib, class bytes):")
for off, n in all_objs[:40]:
    raw = b[off:off + 0x1a]
    name = CLASSNAMES[n["cls"]]
    body = " ".join(f"{x:02x}" for x in raw[11:])
    print(f"  0x{off:04x} {name:8s} prev=0x{n['prev']:04x} sib=0x{n['sib']:04x}  +0x0b: {body}")
