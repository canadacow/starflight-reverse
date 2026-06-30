"""Render our computed colonization chart next to the known cheat sheet."""
import csv, pathlib, re
ROOT = pathlib.Path(r"C:\dev\starflight-reverse")

# ---- cheat sheet (x,y, Pn, payout, guarded)
SHEET_RAW = """
12,112 P2 35000 | 14,5 P1 35000 | 16,163 P3 35000 | 17,108 P1 30000
17,213 P1 35000 | 18,50 P4 30000 | 33,6 P1 30000 | 65,99 P2 30000
*68,66 P1 55000 | 69,163 P1 40000 | 78,123 P1 40000 | 81,98 P1 50000
86,80 P1 35000 | 87,40 P2 35000 | 88,78 P1 35000 | 90,8 P2 35000
91,86 P4 35000 | 94,118 P3 30000 | 98,82 P1 35000 | 103,185 P3 35000
104,71 P1 35000 | 105,165 P4 35000 | 112,200 P3 40000 | 114,138 P2 30000
118,146 P4 40000 | 121,158 P2 30000 | 123,101 P1 35000 | 125,189 P2 30000
128,187 P1 35000 | *128,124 P1 30000 | 129,33 P2 35000 | 137,153 P1 30000
*143,115 P1 35000 | *145,107 P4 50000 | 145,168 P1 35000 | 149,133 P4 40000
149,133 P5 40000 | 149,173 P2 40000 | 151,68 P1 35000 | 160,48 P2 30000
163,46 P3 35000 | 163,46 P4 35000 | 164,85 P8 50000 | 169,2 P1 35000
175,94 P1 35000 | 188,74 P2 35000 | 199,181 P2 35000 | 209,80 P4 35000
211,93 P2 30000 | 215,86 P2 35000 | 215,86 P3 35000 | 217,88 P4 50000
221,109 P2 35000 | 226,167 P2 40000 | 234,20 P2 30000 | 247,81 P1 40000
"""
sheet = {}
for m in re.finditer(r"(\*?)(\d+),(\d+)\s+P(\d+)\s+(\d+)", SHEET_RAW):
    guard, x, y, pn, pay = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    sheet[(x, y, pn)] = (pay, bool(guard))

# ---- orbitmask: Pn -> Nth occupied slot
sysmask = {}
ss = (ROOT / "src/emul/starsystem.h").read_text()
for m in re.finditer(r"\.x=\s*(\d+), \.y=\s*(\d+), \.nplanets=\d+, \.orbitmask=0x([0-9a-f]+)", ss):
    sysmask[(int(m.group(1)), int(m.group(2)))] = int(m.group(3), 16)
def slots(xy): mask = sysmask.get(xy, 0); return [b+1 for b in range(8) if mask & (1 << b)]
def pn2slot(xy, pn):
    s = slots(xy); return s[pn-1] if 1 <= pn <= len(s) else None

# ---- our extracted data
rows = {}
with open(ROOT / "tools/planet_extract/_planets.csv") as f:
    for r in csv.DictReader(f):
        rows[(int(r["x"]), int(r["y"]), int(r["orbit"]))] = {
            k: int(r[k], 0) for k in ("surftype","mass","life","min","coldest",
            "warmest","activity","density","atmo","hydro")}

# ---- our shipped-formula evaluation (payout exact; gate per decompiled code)
def evaluate(d):
    xheat = d["coldest"] > 3; xcold = d["warmest"] < 2
    crush = d["mass"] > 200;  storm = d["activity"] > 2
    no_o2 = not ((15 <= d["atmo"] < 17) or d["hydro"] == 2)
    no_h2o = not (d["hydro"] == 5 or d["atmo"] == 21)
    if xheat or xcold or crush or storm or no_o2 or no_h2o: return None
    b = (not xheat) + (not xcold) + (d["mass"]>69)+(d["mass"]<131) \
        + (d["activity"]<4)+(d["activity"]<3) + (d["life"]>0) \
        + max(1 if d["min"]>0 else 0, d["min"]//50)
    return max(b*5*1000, 100)

# build slot->Pn label per system for our chart
def slot_to_pn(xy, slot):
    s = slots(xy)
    return s.index(slot)+1 if slot in s else 0

# ---- SIDE BY SIDE table
print(f"{'PLANET (x,y Pn)':<16} {'CHEAT $':>8} {'OUR $':>8}  {'MATCH':<6}  why")
print("-"*70)
agree_pay = 0; gate_miss = 0
for (x,y,pn),(pay,guard) in sorted(sheet.items()):
    slot = pn2slot((x,y), pn)
    d = rows.get((x,y,slot))
    label = f"{'*' if guard else ' '}{x},{y} P{pn}"
    if d is None:
        print(f"{label:<16} {pay:>8} {'--':>8}  {'NODATA':<6}"); continue
    mine = evaluate(d)
    if mine is None:
        gate_miss += 1
        nm = []
        if d["coldest"]>3: nm.append("hot")
        if d["warmest"]<2: nm.append("cold")
        if d["mass"]>200: nm.append("grav")
        if d["activity"]>2: nm.append("storm")
        if not ((15<=d["atmo"]<17) or d["hydro"]==2): nm.append("O2")
        if not (d["hydro"]==5 or d["atmo"]==21): nm.append("H2O")
        print(f"{label:<16} {pay:>8} {'(uninhb)':>8}  {'gate':<6}  fails {','.join(nm)} (atmo={d['atmo']} hydro={d['hydro']})")
    else:
        m = "EXACT" if mine == pay else f"off {mine-pay:+}"
        if mine == pay: agree_pay += 1
        print(f"{label:<16} {pay:>8} {mine:>8}  {m:<6}")
print("-"*70)
print(f"payout EXACT where we agree habitable: {agree_pay}/{len(sheet)}   "
      f"gate misses (we call uninhabitable): {gate_miss}/{len(sheet)}")
