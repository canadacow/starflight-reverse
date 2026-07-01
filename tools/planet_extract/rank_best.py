"""Rank the best planets using REAL engine-extracted data (_planets.csv) and
the verified shipped formulas.

  COLONY $  : exact PLANET>EVAL gate + payout (validated 56/56 vs the cheat
              sheet). Habitable -> +PLAN*5*1000; else 0.
  MINERAL $ : one full 8000-unit cargo of the planet's best mineral type,
              scaled by PLAN-MIN density. Mineral sale = qty*ELEM-VAL*10 /100
              (the in-game display scaling) = qty*ELEM-VAL/10 MU. Types are
              the real min1/min2/min3 element ids; density is real PLAN-MIN.
  BIO $     : real PLAN-LIFE density * the valuate() distance multiplier
              (captured life is worth more the farther from Arth, 125,100).
"""
import csv, math, struct, pathlib
import numpy as np
ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
ARTH = (125, 100)
CARGO = 8000

# ---- validated terrain height maps (48x24, signed). Minerals come from
#      MOUNTAINS (high ground you drive the terrain vehicle onto); life roams
#      LAND. So accessible yield is gated by terrain, not the nominal density.
_data = (ROOT / "sf1_planet_surfaces.bin").read_bytes(); _o = 0
(_cnt,) = struct.unpack_from("<Q", _data, _o); _o += 8
_nat = {}
for _ in range(_cnt):
    (_k,) = struct.unpack_from("<I", _data, _o); _o += 4
    (_sz,) = struct.unpack_from("<Q", _data, _o); _o += 8
    _nat[_k] = np.frombuffer(_data, np.int8, _sz, _o).astype(np.int16); _o += _sz
def terrain(seed):
    h = _nat.get(seed)
    if h is None: return 0.0, 0, 0.0     # unknown -> treat as no usable surface
    land = h >= 0
    # WF1C1/WED9D place a deposit only where surface elevation > 0x3F (63):
    # "no mountainous terrain, no minerals" is literally A@ 0x3f > in the code.
    peaks = int((h > 63).sum())           # mountain cells (the exact threshold)
    # WF079/WEE4D place LIFE only on MID-elevation cells: WED79 elev>0x20(32)
    # AND WED8B elev<0x40(64). Life avoids deep water and high mountain both.
    biome = float(((h > 32) & (h < 64)).mean())
    return float(land.mean()), peaks, biome
# NOTE: these gates read the coarse 48x24 MERCATOR here; the engine actually
# gates on the full-res ~1920x960 CONTOUR (SEED-OV/WED5B). This is a density
# proxy for the ranked LIST; exact per-deposit placement is the full-res job.

# element record-id -> market value (FIELDS00 !ELEMENT table)
EV = {1:44,2:56,3:52,4:16,5:24,6:100,7:76,8:12,9:8,10:40,11:64,12:32,13:20,
      14:80,15:84,16:60,17:88,18:72,19:56,20:48,21:68,22:28}
# WF0C7 top-10% "surprise" deposit: a random element 1..22 EXCLUDING endurium(6).
# Expected value of that uniform pick over the remaining 21 elements:
_EV_SURPRISE = sum(v for k,v in EV.items() if k!=6)/21.0
ENAME = {1:"aluminum",2:"antimony",3:"chromium",4:"cobalt",5:"copper",6:"ENDURIUM",
      7:"gold",8:"iron",9:"lead",10:"magnesium",11:"mercury",12:"molybdenum",
      13:"nickel",14:"platinum",15:"plutonium",16:"promethium",17:"RODINIUM",
      18:"silver",19:"tin",20:"titanium",21:"tungsten",22:"zinc"}

ROLE = {(18,50,8):"Tesseract",(112,200,5):"Red Cylinder",(132,165,1):"Small Egg",
    (215,86,3):"Earth(dead)",(81,98,1):"Focusing Stone",(180,124,3):"Rod Device",
    (148,63,4):"Elan",(150,148,3):"Votiputox",(129,33,2):"Thoss",(55,32,4):"Uhlek",
    (234,20,4):"Heaven",(68,66,1):"Shimmering Ball",(20,198,3):"Crystal Cone",
    (56,144,3):"Crystal Pearl",(118,146,5):"Dodecahedron",(238,189,6):"Black Egg"}

def colony(d):
    xheat=d["coldest"]>3; xcold=d["warmest"]<2; crush=d["mass"]>200; storm=d["activity"]>2
    no_o2 = not((15<=d["atmo"]<17) or d["hydro"]==2)
    no_h2o= not(d["hydro"]==5 or d["atmo"]==21)
    if xheat or xcold or crush or storm or no_o2 or no_h2o: return 0
    b=(not xheat)+(not xcold)+(d["mass"]>69)+(d["mass"]<131)+(d["activity"]<4) \
      +(d["activity"]<3)+(d["life"]>0)+max(1 if d["min"]>0 else 0, d["min"]//50)
    return max(b*5*1000, 100)

def mineral(d):
    if d["surftype"] == 1:                    # gas giant: no surface at all
        return 0, 0
    # WF0F7 picks each deposit's element by r=RRND(0,100):
    #   r<50 -> min1, r<75 -> min2, r<90 -> min3, r>=90 -> WF0C7 (surprise).
    # WF0C7: if min1 != endurium(6) -> a RANDOM element (1..22 excl 6); else
    # endurium. So the split is 50/25/15/10, and the top 10% is a random
    # element unless min1 is endurium (then it's endurium, EV 100).
    ev_surprise = EV[6] if d["min1"] == 6 else _EV_SURPRISE
    mix = (0.50*EV.get(d["min1"],0) + 0.25*EV.get(d["min2"],0)
           + 0.15*EV.get(d["min3"],0) + 0.10*ev_surprise)
    # recoverable tonnage = mountainous area (elev>63) x deposit density
    # (count ~ PLAN-MIN), cargo-capped. No mountains -> ~no minerals.
    tons=min(CARGO, d["_peaks"]*8) * (d["min"]/255.0)
    return int(tons*mix/10), round(mix)       # qty*mixValue/10 MU

def dist_mult(x,y):
    return 1.0 + math.hypot(x-ARTH[0], y-ARTH[1])/3.0

def bio(d):
    # capturable life scales with the MID-elevation biome area (WED79/WED8B
    # gate life to elev 32..64, not all land) and PLAN-LIFE density, and is
    # worth more far from Arth; a hold only fits so many creatures, so cap it
    # like a cargo run (it shouldn't dwarf a colony find).
    raw = (d["life"]/255.0) * d["_biome"] * dist_mult(d["x"],d["y"]) * 2000
    return min(int(raw), 45000)

rows=[]
with open(ROOT/"tools/planet_extract/_planets.csv") as f:
    for r in csv.DictReader(f):
        if r["surftype"] in (None,"","ARTH","FAILED"): continue
        d={k:int(r[k],0) for k in ("x","y","orbit","species","surftype","mass",
           "life","min","coldest","warmest","activity","density","atmo","hydro",
           "min1","min2","min3")}
        d["seed"]=r["seed"]
        d["_land"], d["_peaks"], d["_biome"] = terrain(int(r["seed"],0))
        d["colony"]=colony(d); d["mineral"],d["best_ev"]=mineral(d); d["bio"]=bio(d)
        d["total"]=d["colony"]+d["mineral"]+d["bio"]
        rows.append(d)

def role(d): return ROLE.get((d["x"],d["y"],d["orbit"]),"")
def line(d):
    return (f"  {d['x']:3},{d['y']:<3} o{d['orbit']} C{d['colony']//1000:>2}k "
            f"M{d['mineral']//1000:>3}k B{d['bio']//1000:>2}k = {d['total']//1000:>3}k  "
            f"land{int(d['_land']*100):>3}% mtn{d['_peaks']:>4} "
            f"{ENAME.get(d['min1'],'?')[:8]:<8} life{d['life']:>3}  {role(d)}")

rows.sort(key=lambda d:-d["total"])
print(f"Ranked {len(rows)} planets by total $ (colony + mineral + bio), real data.\n")
print("===== TOP 25 PLANETS =====")
print("  system    orbit  Colony Mineral Bio  Total   topMineral  life  role")
for d in rows[:25]: print(line(d))
print("\n===== WORST 8 =====")
for d in rows[-8:]: print(line(d))

print("\n--- axis leaders ---")
print("richest MINERAL $:")
for d in sorted(rows,key=lambda d:-d["mineral"])[:5]:
    print(f"  {d['x']},{d['y']} o{d['orbit']}: {d['mineral']//1000}k  "
          f"({ENAME.get(d['min1'],'?')}/{ENAME.get(d['min2'],'?')}/{ENAME.get(d['min3'],'?')}, "
          f"density {d['min']}) {role(d)}")
print("richest BIO $ (life x remoteness):")
for d in sorted(rows,key=lambda d:-d["bio"])[:5]:
    print(f"  {d['x']},{d['y']} o{d['orbit']}: {d['bio']//1000}k  life={d['life']} {role(d)}")
print("best COLONY worlds:")
for d in sorted([r for r in rows if r['colony']],key=lambda d:-d["colony"])[:6]:
    print(f"  {d['x']},{d['y']} o{d['orbit']}: {d['colony']} MU {role(d)}")
print(f"\nhabitable planets: {sum(1 for d in rows if d['colony'])} / {len(rows)}")
