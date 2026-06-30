"""Cross-check the known colonization cheat-sheet against our extracted
_planets.csv (real engine attributes) and the PLANET>EVAL colony formula."""
import csv, pathlib, re

ROOT = pathlib.Path(r"C:\dev\starflight-reverse")

# --- cheat sheet: (x,y, Pn orbit, payout MU). * = guarded.
SHEET = """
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
for tok in re.findall(r"\*?(\d+),(\d+)\s+P(\d+)\s+(\d+)", SHEET):
    x, y, orb, pay = map(int, tok)
    sheet[(x, y, orb)] = pay
print(f"cheat-sheet colonizable planets: {len(sheet)}")

# --- per-system orbitmask -> occupied slots (slot = bit_index+1).
#     cheat-sheet Pn = the Nth OCCUPIED slot (player numbering skips gaps).
sysmask = {}
ss = (ROOT / "src/emul/starsystem.h").read_text()
for m in re.finditer(r"\.x=\s*(\d+), \.y=\s*(\d+), \.nplanets=\d+,"
                     r" \.orbitmask=0x([0-9a-f]+)", ss):
    sysmask[(int(m.group(1)), int(m.group(2)))] = int(m.group(3), 16)
def occupied_slots(xy):
    mask = sysmask.get(xy, 0)
    return [b + 1 for b in range(8) if mask & (1 << b)]
def pn_to_slot(xy, pn):
    slots = occupied_slots(xy)
    return slots[pn - 1] if 1 <= pn <= len(slots) else None

# --- our extracted data, keyed by (x,y,slot)
rows = {}
with open(ROOT / "tools/planet_extract/_planets.csv") as f:
    for r in csv.DictReader(f):
        if r["surftype"] in (None, "", "ARTH", "FAILED"):
            continue   # placeholder rows (Arth home system / errored planets)
        key = (int(r["x"]), int(r["y"]), int(r["orbit"]))
        rows[key] = {k: int(r[k], 0) for k in
                     ("surftype","mass","life","min","coldest","warmest",
                      "activity","density","atmo","hydro","species")}
# remap cheat sheet (x,y,Pn) -> (x,y,slot)
sheet = {(x, y, pn_to_slot((x, y), pn)): pay for (x, y, pn), pay in sheet.items()}

# --- PLANET>EVAL habitability gate + payout (from CAPTAIN_CMP)
#   EBITS bits: XHEAT(warmest<2) XCOLD(coldest>2) CRUSH(mass>200) STORM(act not 2..4)
#   (NO.02/NH2O stubbed 0). habitable = no bits set.
#   +PLAN = (warmest>=2)+(coldest<=2)+(mass<131)+(2<=act<=4)+(life>0)
#           +max(min>0, min//50);  payout = PLAN*5*1000 (min 100, max 50000)
# EXACT shipped formula (CAPTAIN WF30E/WF348/WF292). Our CSV columns map to
# the record offsets: "coldest"=WE086 (XHEAT field, off 15), "warmest"=WE08E
# (XCOLD field, off 16), mass=WE061, activity=WE069, life=WE071, min=WE079.
def ebits(d):
    xheat = d["coldest"] > 3                 # WF1AB: WE086 C@ 3 >
    xcold = d["warmest"] < 2                 # WF199: WE08E C@ 2 <
    crush = d["mass"] > 200                  # WF1BD: > 0xc8
    storm = d["activity"] > 2                # WF1DF: > 2
    no_o2 = not ((15 <= d["atmo"] < 17) or d["hydro"] == 2)   # WF1FB
    no_h2o = not (d["hydro"] == 5 or d["atmo"] == 21)          # WF219
    return xheat, xcold, crush, storm, no_o2, no_h2o
def habitable(d):
    return not any(ebits(d))
def plan_bonus(d):
    b  = (not (d["coldest"] > 3))            # XHEAT bonus
    b += (not (d["warmest"] < 2))            # XCOLD bonus
    b += (d["mass"] > 69) + (d["mass"] < 131)        # CRUSH bonus 0..2
    b += (d["activity"] < 4) + (d["activity"] < 3)   # STORM bonus 0..2
    b += (d["life"] > 0)                              # +LIFE
    b += max(1 if d["min"] > 0 else 0, d["min"] // 50)  # +MINERALS
    return b
def evaluate(d):
    if not habitable(d):
        return None
    return max(plan_bonus(d) * 5 * 1000, 100)        # WF348 + WF292

# 0) EMPIRICAL: attribute ranges over the 56 KNOWN-colonizable planets.
fields = ("surftype","mass","life","min","coldest","warmest","activity","density")
present = [rows[k] for k in sheet if k in rows]
print("\n=== attribute ranges over the 56 colonizable planets ===")
for fld in fields:
    vals = sorted(set(d[fld] for d in present))
    lo, hi = min(d[fld] for d in present), max(d[fld] for d in present)
    show = vals if len(vals) <= 12 else f"{lo}..{hi}"
    print(f"  {fld:9}: min={lo:5} max={hi:5}  values={show}")
# distribution of surftype among colonizable
from collections import Counter
print("  surftype counts:", dict(Counter(d['surftype'] for d in present)))
print("  activity counts:", dict(Counter(d['activity'] for d in present)))
print("  density  counts:", dict(Counter(d['density'] for d in present)))

# 1) does every cheat-sheet planet pass our habitability gate?
miss_data = pass_gate = fail_gate = 0
pay_exact = pay_close = pay_off = 0
print("\ncheat-sheet planets that FAIL our gate (should be ~0 if correct):")
for key, pay in sorted(sheet.items()):
    d = rows.get(key)
    if not d:
        miss_data += 1; print(f"  {key} : NOT IN OUR DATA"); continue
    mine = evaluate(d)
    if mine is None:
        fail_gate += 1
        names = ["XHEAT","XCOLD","CRUSH","STORM","NO_O2","NO_H2O"]
        bits = [names[i] for i,b in enumerate(ebits(d)) if b]
        print(f"  {key} atmo={d['atmo']} hydro={d['hydro']} surf={d['surftype']}"
              f" -> FAIL: {','.join(bits)}")
    else:
        pass_gate += 1
        if mine == pay: pay_exact += 1
        elif abs(mine - pay) <= 5000: pay_close += 1
        else: pay_off += 1
print(f"\nGATE: {pass_gate}/{len(sheet)} cheat-sheet planets pass our habitability "
      f"gate; {fail_gate} fail; {miss_data} missing from data")
print(f"PAYOUT (for the {pass_gate} that pass): exact={pay_exact} "
      f"within5k={pay_close} off={pay_off}")

# 2) how many planets does OUR gate call habitable, and overlap with sheet?
ours = {k for k, d in rows.items() if evaluate(d) is not None}
print(f"\nOUR gate calls {len(ours)} planets habitable (sheet lists {len(sheet)}).")
print(f"  in both: {len(ours & set(sheet))}")
print(f"  ours only (not on sheet): {len(ours - set(sheet))}")
print(f"  sheet only (we miss): {len(set(sheet) - ours)}")

# --- find the discriminator: ATMO/density/etc for colonizable vs false-pos
from collections import Counter
colon = [rows[k] for k in sheet]
falsepos = [rows[k] for k in (ours - set(sheet))]
print("\n=== ATMO: colonizable vs false-positives ===")
print("  colonizable atmo:", dict(sorted(Counter(d['atmo'] for d in colon).items())))
print("  false-pos   atmo:", dict(sorted(Counter(d['atmo'] for d in falsepos).items())))
print("  colonizable density:", dict(sorted(Counter(d['density'] for d in colon).items())))
print("  false-pos   density:", dict(sorted(Counter(d['density'] for d in falsepos).items())))
print("  colonizable surftype:", dict(sorted(Counter(d['surftype'] for d in colon).items())))
print("  false-pos   surftype:", dict(sorted(Counter(d['surftype'] for d in falsepos).items())))
