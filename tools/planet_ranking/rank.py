"""Rank Starflight planets by a transparent, data-grounded score.

Inputs (all validated/authored data, no invented numbers):
  - sf1_planet_surfaces.bin : per-seed 48x24 signed height maps (the
    fractal natives; 810/811 regenerate exactly -> trustworthy terrain).
  - starsystem.h `planets`   : 811 planets (seed, species, system, orbit, x,y)
  - starsystem.h `starsystem`: 270 systems (star class, flaredate)
  - starsystem.h `planettypes`: attribute rows for the 43 authored worlds
    (species 18-60), giving PLAN-TYPE, PLAN-SURFTYPE, MASS, and mineral.

Axes:
  * MINERAL YIELD  = terrain ruggedness (std-dev of surface elevation over
    land cells) -- minerals concentrate in mountains (HP-OV `peak`), so a
    rugged solid surface = more/denser deposits to mine. Gas/ocean worlds
    score low (little minable surface).
  * COLONY VALUE   = Earth-likeness: PLAN-TYPE (7=Earth,3=Earth-like best),
    surftype (2=liquid/water best; 1=gas,4=molten worst), survivable mass.
    Only computable for the 43 authored worlds (others' temp/atmo are
    generated at scan time and not stored).
"""
import re, struct, pathlib
import numpy as np

ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
ss = (ROOT / "src/emul/starsystem.h").read_text()

# ---- load validated height-map natives, keyed by seed
data = (ROOT / "sf1_planet_surfaces.bin").read_bytes()
off = 0
(count,) = struct.unpack_from("<Q", data, off); off += 8
natives = {}
for _ in range(count):
    (key,) = struct.unpack_from("<I", data, off); off += 4
    (sz,) = struct.unpack_from("<Q", data, off); off += 8
    natives[key] = np.frombuffer(data, np.int8, sz, off).astype(np.int16); off += sz

# ---- parse planets (811)
planets = []
for m in re.finditer(
    r"\.instanceoffset=0x([0-9a-f]+), \.starsystemoffset=0x([0-9a-f]+),"
    r" \.species=\s*(\d+), \.x=\s*(\d+), \.y=\s*(\d+), \.orbit=(\d+),"
    r" \.seed=0x([0-9a-f]+)", ss):
    planets.append(dict(inst=int(m.group(1),16), sys=int(m.group(2),16),
        species=int(m.group(3)), x=int(m.group(4)), y=int(m.group(5)),
        orbit=int(m.group(6)), seed=int(m.group(7),16)))

# ---- parse star systems (class letter, flaredate)
systems = {}
for m in re.finditer(
    r"\{ 0x([0-9a-f]+), \{ \.instanceoffset=0x[0-9a-f]+, \.species=(\d+),"
    r" \.x=\s*\d+, \.y=\s*\d+, \.nplanets=(\d+), \.orbitmask=0x[0-9a-f]+,"
    r" \.loggedmask=0x[0-9a-f]+, \.flaredate=(-?\d+)", ss):
    systems[int(m.group(1),16)] = dict(cls=chr(int(m.group(2))),
        npl=int(m.group(3)), flare=int(m.group(4)))

# ---- parse planettypes (authored attrs for species 18-60)
# byte layout anchored on tseed (confirmed Earth idx18 tseed=0x03b8):
# field order: idx d1 surftype mass lseed d8 tseed d0 min d2 ...
# PLANCOMP record: TYPE SURFTYPE MASS LIFE LSEED TSEED MIN ARUIN RRUIN ...
# => d1=TYPE, surftype=SURFTYPE, mass=MASS, lseed=LIFE, d8=LSEED,
#    tseed=TSEED, d0=MIN(mineral), min=ARUIN, d2=RRUIN(ruins flag)
ptypes = {}
for m in re.finditer(
    r"\.idx=\s*(\d+), \.d1=\s*(\d+), \.surftype=\s*(\d+), \.mass=\s*(\d+),"
    r" \.lseed=\s*(\d+), \.d8=\s*(\d+), \.tseed=0x([0-9a-f]+), \.d0=\s*(\d+),"
    r" \.min=\s*(\d+), \.d2=\s*(\d+)", ss):
    ptypes[int(m.group(1))] = dict(ptype=int(m.group(2)), surf=int(m.group(3)),
        mass=int(m.group(4)), life=int(m.group(5)), mineral=int(m.group(8)),
        aruin=int(m.group(9)), ruins=int(m.group(10)))

SURF = {1:"gas",2:"liquid",3:"frozen",4:"molten",5:"rock"}
PTYPE = {1:"planetoid",2:"small",3:"earth-like",4:"large",5:"gas-giant",6:"crystal",7:"EARTH"}

def ruggedness(seed):
    n = natives.get(seed)
    if n is None: return None, None, None
    h = n.astype(np.int16)
    land = h >= 0
    landfrac = land.mean()
    if land.sum() < 8:           # ocean/gas world: little minable surface
        return float(np.std(h)) * 0.2, landfrac, float(np.std(h))
    rug = float(np.std(h[land])) # elevation spread over solid ground
    return rug, landfrac, float(np.std(h))

for p in planets:
    rug, lf, allstd = ruggedness(p["seed"])
    p["rug"] = rug; p["landfrac"] = lf
    sysi = systems.get(p["sys"], {})
    p["cls"] = sysi.get("cls","?"); p["flare"] = sysi.get("flare",0)
    p["pt"] = ptypes.get(p["species"])  # authored attrs if special

# ================= MINERAL-YIELD RANKING (all planets w/ terrain) ========
mineable = [p for p in planets if p["rug"] is not None]
mineable.sort(key=lambda p: -p["rug"])
print(f"planets with terrain data: {len(mineable)}/{len(planets)}")
print("\n===== TOP 20 MINERAL-YIELD (most rugged minable surface) =====")
print(f"{'sys':>9} orb {'cls':>3} {'land%':>5} {'rug':>6}  seed")
for p in mineable[:20]:
    print(f"  {p['x']:3},{p['y']:<3} {p['orbit']:>2} {p['cls']:>3} "
          f"{p['landfrac']*100:4.0f}% {p['rug']:6.1f}  0x{p['seed']:04x}")
print("\n===== BOTTOM 10 (gas/ocean -> nothing to mine) =====")
for p in mineable[-10:]:
    print(f"  {p['x']:3},{p['y']:<3} {p['orbit']:>2} {p['cls']:>3} "
          f"{p['landfrac']*100:4.0f}% {p['rug']:6.1f}  0x{p['seed']:04x}")

# role annotations (artifact placements from ARTIFAX + known homeworlds)
ROLE = {(18,50):"Tesseract",(112,200):"Red Cylinder",(132,165):"Crystal Orb/Small Egg",
    (20,198):"Crystal Cone",(68,66):"Shimmering Ball",(180,124):"Rod Device",
    (215,86):"EARTH/Sol",(234,20):"Black Egg/Heaven",(238,189):"Black Egg",
    (143,115):"Black Egg",(56,144):"Crystal Pearl",(81,98):"Focusing Stone/Harrison",
    (118,146):"Dodecahedron",(150,148):"Votiputox(Veloxi)",(148,63):"Elan(Elowan)",
    (129,33):"Thoss(Thrynn)",(82,148):"Spemin home",(86,55):"Gazurtoid home",
    (55,32):"Uhlek ganglion"}

# ================= AUTHORED WORLDS (species 18-60) ========================
special = [p for p in planets if p["species"] >= 18 and p["pt"]]
print(f"\n\n===== {len(special)} HAND-AUTHORED WORLDS (species 18-60) =====")
def colony_score(pt):
    s = 0
    s += {7:50,3:40,2:20,4:15,1:8,5:0,6:5}.get(pt["ptype"],0)  # type
    s += {2:30,3:10,5:8,4:0,1:0}.get(pt["surf"],0)            # surface
    g = pt["mass"]
    s += 25 if 60 <= g <= 131 else (10 if g < 200 else 0)     # gravity
    return s
for p in special:
    p["colony"] = colony_score(p["pt"])
special.sort(key=lambda p: -(p["colony"]*1000 + p["pt"]["mineral"]))
print(f"{'sys':>9} orb {'cls':>3} {'type':<11}{'surf':<7}{'mass':>4}"
      f"{'min':>4}{'col':>4} ruin  role")
for p in special:
    pt = p["pt"]
    role = ROLE.get((p['x'],p['y']),"")
    print(f"  {p['x']:3},{p['y']:<3} {p['orbit']:>2} {p['cls']:>3} "
          f"{PTYPE.get(pt['ptype'],'?'):<11}{SURF.get(pt['surf'],'?'):<7}"
          f"{pt['mass']:>4}{pt['mineral']:>4}{p['colony']:>4} "
          f"{'yes' if pt['ruins']>=128 else '   '}  {role}")
