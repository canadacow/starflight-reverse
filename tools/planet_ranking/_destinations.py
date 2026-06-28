"""Grounded 'where to go' table: join the authored artifact/ruin placements
and colony-relevant systems to star class + flare status (all validated
data), since per-planet economic stats are procedurally generated and not
stored."""
import re, pathlib
ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
ss = (ROOT / "src/emul/starsystem.h").read_text()

# star systems: (x,y) -> (class letter, nplanets, flaredate)
systems = {}
for m in re.finditer(
    r"\.species=(\d+), \.x=\s*(\d+), \.y=\s*(\d+), \.nplanets=(\d+),"
    r" \.orbitmask=0x[0-9a-f]+, \.loggedmask=0x[0-9a-f]+, \.flaredate=(-?\d+)", ss):
    cls = chr(int(m.group(1))); x = int(m.group(2)); y = int(m.group(3))
    systems[(x, y)] = (cls, int(m.group(4)), int(m.group(5)))

START = -256  # STARDATE epoch
def status(fd):
    day = fd - START
    if day <= 0: return f"DEAD (flared day {day})"
    if day < 120: return f"FLARES day {day} -- urgent"
    if day < 300: return f"flares day {day}"
    return f"safe (flares day {day})"

# Authored artifact placements (from ARTIFAX_CMP.md)
artifacts = [
    (215,86,3,"HYPERCUBE"),(215,86,4,"RING-DEVICE"),(234,20,4,"BLACK-EGG"),
    (238,189,6,"BLACK-EGG"),(180,124,3,"ROD-DEVICE"),(18,50,8,"TESSERACT"),
    (81,98,1,"ELLIPSOID/FOCUSING-STONE"),(112,200,5,"RED-CYLINDER"),
    (68,66,1,"SHIMMERING-BALL"),(118,146,5,"DODECAHEDRON"),
    (143,115,5,"BLACK-EGG"),(56,144,3,"CRYSTAL-PEARL"),
    (20,198,3,"CRYSTAL-CONE"),(132,165,1,"CRYSTAL-ORB/SMALL-EGG"),
]
print("=== ARTIFACT WORLDS (authored, fixed value) ===")
print(f"{'system':>9} orb {'class':<5} {'artifact':<26} status")
for x,y,orb,name in artifacts:
    cls,npl,fd = systems.get((x,y),('?',0,0))
    print(f"  {x:3},{y:<3} {orb:>2}  {cls:<5} {name:<26} {status(fd) if (x,y) in systems else 'system?'}")

# Key named systems
print("\n=== KEY NAMED SYSTEMS (star class + viability) ===")
named = {"Arth/Sol":(215,86),"Mardan":(217,88),"Crystal Planet":(192,152),
    "Heaven(Mechan)":(234,20),"Votiputox(Veloxi)":(150,148),"Elan(Elowan)":(148,63),
    "Thoss(Thrynn)":(129,33),"Spemin home":(82,148),"Gazurtoid home":(86,55),
    "Uhlek ganglion":(55,32),"New Scotland(rich)":(220,5),"derelict colony":(175,94)}
for nm,(x,y) in named.items():
    cls,npl,fd = systems.get((x,y),('?',0,0))
    print(f"  {nm:<22} {x:3},{y:<3} class {cls} planets {npl}  {status(fd) if (x,y) in systems else '?'}")

# Best-class temperate systems still safe, most planets
print("\n=== MOST PLANETS, SAFE G/K SYSTEMS (colony hunting grounds) ===")
cands = [((x,y),v) for (x,y),v in systems.items()
         if v[0] in "GK" and (v[2]-START) > 300 and v[1] >= 6]
cands.sort(key=lambda t: -t[1][1])
for (x,y),(cls,npl,fd) in cands[:12]:
    print(f"  {x:3},{y:<3} class {cls} planets {npl} flares day {fd-START}")
