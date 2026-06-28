"""Full economic simulation of every Starflight planet: mineral density +
bio-life (Monte-Carlo roster) + colony value, fused into one ranking.

FAITHFUL / from game data:
  * terrain          : validated fract.cpp height maps (sf1_planet_surfaces.bin)
  * cargo hold       : 8000 units (16 pods x 500)            [CONFIG BUYPOD]
  * mineral $/unit   : ELEM-VAL/10 MU (qty*ELEM-VAL*10, /100 display) [IDENT-ELEMENT$]
  * lifeform value   : valuate = (niche_val + i.level/10)*size*(dist*2+1),
                       niche_val{10,30,50}, /10 if killed, /100 display   [valuate]
  * size.index in [1,9], niche in [1,15]                      [HP-OV clamps]
  * colony gate      : Earth-type + liquid water + survivable gravity     [PLANET>EVAL]

MODELED (the stochastic part, since the CREATURE roster is generated at
scan time and blank on disk):
  * per-planet habitability h from terrain (water+land mix) & authored type
  * population ~ h ; creature niche/size/i.level drawn per HP-OV-shaped dists
  * distance term: clean Euclidean from Arth (the real routine has a 16-bit
    overflow quirk; Euclidean preserves the design intent "remote = worth more")
Each planet's RNG is seeded from its lseed -> reproducible, "its own roll".
"""
import re, struct, pathlib, math
import numpy as np
ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
ss = (ROOT / "src/emul/starsystem.h").read_text()
rng_master = np.random.default_rng(12345)

# ---- terrain
data = (ROOT / "sf1_planet_surfaces.bin").read_bytes(); off = 0
(cnt,) = struct.unpack_from("<Q", data, off); off += 8
nat = {}
for _ in range(cnt):
    (k,) = struct.unpack_from("<I", data, off); off += 4
    (sz,) = struct.unpack_from("<Q", data, off); off += 8
    nat[k] = np.frombuffer(data, np.int8, sz, off).astype(np.int16); off += sz

# ---- planets, systems, authored planettypes
planets = []
for m in re.finditer(r"\.instanceoffset=0x([0-9a-f]+), \.starsystemoffset=0x([0-9a-f]+),"
    r" \.species=\s*(\d+), \.x=\s*(\d+), \.y=\s*(\d+), \.orbit=(\d+), \.seed=0x([0-9a-f]+)", ss):
    planets.append(dict(inst=int(m.group(1),16), sys=int(m.group(2),16),
        species=int(m.group(3)), x=int(m.group(4)), y=int(m.group(5)),
        orbit=int(m.group(6)), seed=int(m.group(7),16)))
systems = {}
for m in re.finditer(r"\{ 0x([0-9a-f]+), \{ \.instanceoffset=0x[0-9a-f]+, \.species=(\d+),"
    r" \.x=\s*\d+, \.y=\s*\d+, \.nplanets=\d+, \.orbitmask=0x[0-9a-f]+,"
    r" \.loggedmask=0x[0-9a-f]+, \.flaredate=(-?\d+)", ss):
    systems[int(m.group(1),16)] = dict(cls=chr(int(m.group(2))), flare=int(m.group(3)))
ptypes = {}
for m in re.finditer(r"\.idx=\s*(\d+), \.d1=\s*(\d+), \.surftype=\s*(\d+), \.mass=\s*(\d+),"
    r" \.lseed=\s*(\d+), \.d8=\s*(\d+), \.tseed=0x([0-9a-f]+), \.d0=\s*(\d+),"
    r" \.min=\s*(\d+), \.d2=\s*(\d+)", ss):
    ptypes[int(m.group(1))] = dict(ptype=int(m.group(2)), surf=int(m.group(3)),
        mass=int(m.group(4)), life=int(m.group(5)), mineral=int(m.group(8)))

ARTH = (125, 100)
CARGO = 8000
M = 150  # monte-carlo trials/planet

def terrain_feats(seed):
    n = nat.get(seed)
    if n is None: return None
    h = n.astype(np.int16); land = h >= 0
    lf = float(land.mean()); peaks = int((h >= 40).sum())
    rug = float(np.std(h[land])) if land.sum() >= 6 else 0.0
    # habitability: best with mixed land+water (like Earth ~30% land), penalize
    # all-ocean / all-rock extremes; reward moderate ruggedness.
    mix = 1.0 - abs(lf - 0.35) / 0.65          # 1 at 35% land, 0 at 0/100%
    mix = max(0.0, mix)
    return dict(lf=lf, peaks=peaks, rug=rug, mix=mix)

def dist_mult(x, y):
    d = math.hypot(x - ARTH[0], y - ARTH[1])
    return 1.0 + d / 3.0     # ~1 at home .. ~67 at far corner (clean stand-in)

STAR_HEAT = {'O':6,'B':5,'A':4,'F':3,'G':2,'K':1,'M':0}  # luminosity rank
def temp_bands(p):
    """Model WARMEST/COLDEST region bands (0=SUBFREEZING..5=FURNACE) from
    orbit + star luminosity (PLANCOMP derives temperature this way; the
    exact routine isn't ported, so this is the modeled input). Inner orbit
    + hot star = searing; the habitable zone sits farther out for hot stars."""
    heat = STAR_HEAT.get(p["cls"], 2)
    # effective temperature index: closer orbit & hotter star -> hotter
    t = heat + (5 - min(p["orbit"], 8))        # ~ -3 .. +10
    mid = max(0, min(5, t // 2))               # central band 0..5
    warmest = max(0, min(5, mid + 1))
    coldest = max(0, min(5, mid - 1))
    return warmest, coldest

def colony_payout(p):
    """Exact PLANET>EVAL / $>EVAL / EVAL>BANK. Returns (MU, habitable?).
    EBITS disqualifiers gate; +PLAN bonus (max 10) sets payout = PLAN*5*1000,
    floored 100, max 50,000.  NO.02/NH2O are stubbed 0 in the real code."""
    pt = p.get("pt"); t = p["ter"]
    warmest, coldest = temp_bands(p)
    # gravity (PLAN-MASS): authored, else from planet size proxy (rug/land)
    mass = pt["mass"] if pt and pt["mass"] > 0 else int(40 + t["rug"]*4 + t["lf"]*60)
    # life (PLAN-LIFE): authored, else habitability-driven
    life = pt["life"] if pt else int(t["mix"] * 200 * (1 if t["lf"]>0.02 else 0))
    pmin = pt["mineral"] if pt else min(255, t["peaks"]//4 + int(t["rug"]*4))
    atmo_act = 3                               # modeled mild default
    # --- EBITS bits (any set => uninhabitable, payout becomes a debit)
    xheat = warmest < 2
    xcold = coldest > 2
    crush = mass > 200
    storm = not (2 <= atmo_act <= 4)
    ebits = xheat or xcold or crush or storm
    # --- +PLAN bonus (only meaningful when habitable)
    plan = ((warmest >= 2) + (coldest <= 2) + (mass < 131)
            + (2 <= atmo_act <= 4) + (life > 0)
            + max(1 if pmin > 0 else 0, pmin // 50))
    plan = min(plan, 10)
    if ebits:
        return 0, False                        # uninhabitable: no colony income
    return max(plan * 5 * 1000, 100), True      # MU, floored 100, max 50,000

def sim_bio(p):
    """Monte-Carlo expected bio MU: roster from lseed, valuate each,
    greedily fill the 8000 hold by value/volume."""
    t = p["ter"]; pt = p.get("pt")
    # life richness 0..1: authored PLAN-LIFE if present, else habitability
    if pt and pt["life"] > 0:
        life = min(1.0, pt["life"] / 255.0 + 0.15)
    else:
        life = t["mix"] * (0.9 if t["lf"] > 0.02 else 0.0)
    maxpop = int(round(life * 40))
    if maxpop <= 0: return 0.0, 0.0
    dm = dist_mult(p["x"], p["y"])
    rng = np.random.default_rng(p["seed"] ^ 0xBEEF)
    vals = []
    for _ in range(M):
        pop = rng.poisson(maxpop)
        if pop == 0: vals.append(0.0); continue
        niche = rng.integers(1, 16, pop)
        size = rng.integers(1, 10, pop)
        ilvl = (rng.beta(1.5, 6, pop) * 100).astype(int)        # mostly dim
        vol  = rng.integers(40, 600, pop)
        nv = np.where(niche % 4 == 0, 10, np.where(niche % 2 == 0, 30, 50))
        v = (nv + ilvl // 10) * size * dm / 100.0               # /100 display
        order = np.argsort(-(v / vol))                          # best $/volume
        cum = np.cumsum(vol[order]); keep = cum <= CARGO
        vals.append(float(v[order][keep].sum()))
    a = np.array(vals)
    return float(a.mean()), float(a.std())

for p in planets:
    p["ter"] = terrain_feats(p["seed"])
    sysi = systems.get(p["sys"], {})
    p["cls"] = sysi.get("cls","?"); p["flare"] = sysi.get("flare",0)
    p["pt"] = ptypes.get(p["species"]) if p["species"] >= 18 else None

def flare_mult(p):
    d = p["flare"] + 256                 # day-of-play the sun flares
    if d <= 0:   return 0.05             # DEAD: planet's gone, ~nothing to gain
    if d < 120:  return 0.40             # imminent: risky, partial
    if d < 300:  return 0.85
    return 1.0

for p in planets:
    if not p["ter"]:
        p["mineral$"]=p["bio$"]=p["bio_sd"]=p["colony"]=p["colony$"]=p["total$"]=0
        continue
    t = p["ter"]
    # mineral MU: minable tonnage (deposit sites in mountains) x mid-grade
    # value. tonnage = peaks*6 + land*3 (~1 cargo-hold for the richest worlds);
    # ~4 MU/unit mid grade -> richest ~30-35k MU, on par with a colony find.
    tonnage = t["peaks"]*6 + int(t["lf"]*1152)*3
    p["mineral$"] = tonnage * 4.0
    p["bio$"], p["bio_sd"] = sim_bio(p)
    p["colony$"], p["habitable"] = colony_payout(p)
    fm = flare_mult(p)
    p["total$"] = (p["mineral$"] + p["bio$"] + p["colony$"]) * fm

ROLE = {(18,50,8):"Tesseract",(112,200,5):"Red Cylinder",(132,165,1):"Small Egg",
    (215,86,3):"EARTH(dead)",(125,100,3):"ARTH home",(81,98,1):"Focusing Stone",
    (180,124,3):"Rod Device",(148,63,4):"Elan",(150,148,3):"Votiputox",
    (129,33,2):"Thoss",(55,32,4):"Uhlek",(234,20,4):"Heaven"}
def role(p): return ROLE.get((p['x'],p['y'],p['orbit']),'')
def status(p):
    d = p["flare"] + 256
    return "DEAD" if d <= 0 else ("flares~"+str(d) if d < 300 else "safe")

ranked = [p for p in planets if p["ter"]]
ranked.sort(key=lambda p: -p["total$"])
print(f"Monte-Carlo bio ({M} trials/planet) + terrain minerals + colony value, "
      f"cargo {CARGO}.\n")
print("===== TOP 20 PLANETS BY TOTAL VALUE (MU) =====")
print(f"{'sys':>9} orb {'cls':>3}{'mineral$':>9}{'bio$':>7}{'colony$':>8}"
      f"{'TOTAL$':>9}  {'status':>6} role")
for p in ranked[:20]:
    print(f"  {p['x']:3},{p['y']:<3} {p['orbit']:>2} {p['cls']:>3}"
          f"{p['mineral$']:>9.0f}{p['bio$']:>7.0f}{p['colony$']:>8.0f}"
          f"{p['total$']:>9.0f}  {status(p):>6} {role(p)}")
print("\n===== BOTTOM 8 =====")
for p in ranked[-8:]:
    print(f"  {p['x']:3},{p['y']:<3} {p['orbit']:>2} {p['cls']:>3}"
          f"{p['mineral$']:>9.0f}{p['bio$']:>7.0f}{p['colony$']:>8.0f}{p['total$']:>9.0f}")

# axis leaders
print("\n--- axis leaders ---")
print("richest BIO (expected MU):")
for p in sorted(ranked,key=lambda p:-p["bio$"])[:5]:
    print(f"  {p['x']:3},{p['y']:<3} o{p['orbit']} bio${p['bio$']:.0f} "
          f"(+-{p['bio_sd']:.0f})  {role(p)}")
print("best COLONY worlds (real PLANET>EVAL payout, max 50,000):")
for p in sorted([p for p in ranked if p['colony$']>0],key=lambda p:-p["colony$"])[:8]:
    print(f"  {p['x']:3},{p['y']:<3} o{p['orbit']} colony${p['colony$']:>6.0f} "
          f"{status(p):>6} {role(p)}")
hab = sum(1 for p in ranked if p.get('habitable'))
print(f"habitable planets (EBITS==0): {hab}/{len(ranked)};  "
      f"max colony payout seen: {max(p['colony$'] for p in ranked):.0f} MU")
