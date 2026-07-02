"""Build a self-contained, GPU-accelerated (PixiJS) Starflight galaxy explorer.

Parses the real engine data --
  * src/emul/starsystem.h        : 270 systems, 811 planets, planettypes, palette
  * tools/planet_extract/_planets.csv : real extracted planet attributes
  * tools/planet_extract/_nebulae.csv : real nebula centers + radius class
  * sf1_planet_surfaces.bin      : validated 48x24 signed height maps by seed
-- precomputes each planet's 48x24 RGB surface in the exact fract.cpp palette,
and emits galaxy_explorer.html with everything inlined (no fetch, no build
step, opens by double-click). PixiJS is pulled from a CDN.

Coordinate convention matches the printed starmap: 0,0 is the LOWER-left.
Nebula radius = 29*species/24 map units (engine ?IN-NEB radius on the
full-galaxy STARMAP scale). See build notes in the emitted file.
"""
from __future__ import annotations
import re, csv, json, struct, base64, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SS   = (ROOT / "src/emul/starsystem.h").read_text()
OUT  = pathlib.Path(__file__).resolve().parent / "galaxy_explorer.html"

# ---------------------------------------------------------------- star classes
CLASS_COLOR = {'O':0x9db4ff,'B':0xaac0ff,'A':0xdfe6ff,'F':0xfff4e8,
               'G':0xfff2a0,'K':0xffc070,'M':0xff6a4a}
# element market value + names (FIELDS00 !ELEMENT table)
EV = {1:44,2:56,3:52,4:16,5:24,6:100,7:76,8:12,9:8,10:40,11:64,12:32,13:20,
      14:80,15:84,16:60,17:88,18:72,19:56,20:48,21:68,22:28}
ENAME = {1:"aluminum",2:"antimony",3:"chromium",4:"cobalt",5:"copper",6:"endurium",
      7:"gold",8:"iron",9:"lead",10:"magnesium",11:"mercury",12:"molybdenum",
      13:"nickel",14:"platinum",15:"plutonium",16:"promethium",17:"rodinium",
      18:"silver",19:"tin",20:"titanium",21:"tungsten",22:"zinc"}
SURF = {0:"crystal",1:"gas giant",2:"liquid",3:"frozen",4:"molten",5:"rock"}
TEMP = {0:"subfreezing",1:"arctic",2:"temperate",3:"tropical",4:"searing",5:"furnace"}
# COMPOUNDS file (idx 0x82): ATMO/HYDRO values index this table directly
# (src/extract/data.h compounds[]; SCIENCE.c WF0DE displays record ATMO/HYDRO).
COMPOUNDS = ["none","nitrogen","oxygen","methane","carbon monoxide","water",
    "ammonia compounds","chlorine compounds","methanol, ethanol",
    "sulfur compounds","silicon compounds","sodium compounds",
    "fluorine compounds","metal compounds","hydrogen, helium",
    "nitrogen, oxygen","oxygen, carbon dioxide","ammonia, hydrogen",
    "methane, ammonia, argon","fluorine, chlorine","methane, hydrogen cyanide",
    "oxygen, hydrogen","hydrogen"]

# ---------------------------------------------------------------- systems
systems = {}
for m in re.finditer(
    r"\{ 0x([0-9a-f]+), \{ \.instanceoffset=0x[0-9a-f]+, \.species=(\d+),"
    r" \.x=\s*(\d+), \.y=\s*(\d+), \.nplanets=(\d+), \.orbitmask=0x([0-9a-f]+),"
    r" \.loggedmask=0x[0-9a-f]+, \.flaredate=(-?\d+)", SS):
    x, y = int(m.group(3)), int(m.group(4))
    systems[(x, y)] = dict(x=x, y=y, cls=chr(int(m.group(2))),
        mask=int(m.group(6), 16), flare=int(m.group(7)), planets={})

planets_by_key = {}
for m in re.finditer(
    r"\.instanceoffset=0x([0-9a-f]+), \.starsystemoffset=0x[0-9a-f]+,"
    r" \.species=\s*(\d+), \.x=\s*(\d+), \.y=\s*(\d+), \.orbit=(\d+),"
    r" \.seed=0x([0-9a-f]+)", SS):
    x, y, orb = int(m.group(3)), int(m.group(4)), int(m.group(5))
    p = dict(species=int(m.group(2)), x=x, y=y, orbit=orb,
             seed=int(m.group(6), 16))
    if (x, y) in systems: systems[(x, y)]["planets"][orb] = p
    planets_by_key[(x, y, orb)] = p

# ---------------------------------------------------------------- attributes
attrs = {}
csvp = ROOT / "tools/planet_extract/_planets.csv"
for r in csv.DictReader(open(csvp)):
    if r["surftype"] in ("", "ARTH", "FAILED", None): continue
    attrs[(int(r["x"]), int(r["y"]), int(r["orbit"]))] = {k: int(r[k], 0) for k in
        ("surftype","mass","life","min","coldest","warmest","activity",
         "density","atmo","hydro","min1","min2","min3")}

# ---------------------------------------------------------------- nebulae
nebulae = []
for r in csv.DictReader(open(ROOT / "tools/planet_extract/_nebulae.csv")):
    nebulae.append([int(r["x"]), int(r["y"]), int(r["radius"])])

# ---------------------------------------------------------------- palette
colortable = [0x000000,0x0000AA,0x00AA00,0x00AAAA,0xAA0000,0xAA00AA,0xAA5500,
              0xAAAAAA,0x555555,0x5555FF,0x55FF55,0x55FFFF,0xFF5555,0xFF55FF,
              0xFFFF55,0xFFFFFF]
pcm = []
body = SS[SS.index("planet_color_map[][0x40]="):]
for ln in body.splitlines():
    nums = re.findall(r"0x([0-9a-fA-F]{2})", ln)
    if ln.strip().startswith("{") and nums:
        pcm.append([int(x, 16) for x in nums][:0x40])
    if ln.strip().startswith("};"): break
ptype_surf = {}
for m in re.finditer(r"\.idx=\s*(\d+), \.d1=\s*\d+, \.surftype=\s*(\d+),"
    r" \.mass=\s*\d+, \.lseed=\s*(\d+)", SS):
    ptype_surf[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
def palette(species):
    surf, ls = ptype_surf.get(species, (2, 0))
    c = 4 if surf == 4 else 5 if surf == 1 else 3 if surf == 3 else (1 if (ls & 0xFF) else 2)
    return pcm[c + 9]
def albedo(pal, val):
    c = 0 if val < 0 else ((val >> 1) & 0x38)
    return colortable[pal[c] & 0xF]

# ---------------------------------------------------------------- height maps
nat = {}
data = (ROOT / "sf1_planet_surfaces.bin").read_bytes(); o = 0
(cnt,) = struct.unpack_from("<Q", data, o); o += 8
for _ in range(cnt):
    (k,) = struct.unpack_from("<I", data, o); o += 4
    (sz,) = struct.unpack_from("<Q", data, o); o += 8
    nat[k] = struct.unpack_from("<%db" % sz, data, o); o += sz  # signed bytes

# For each planet seed we emit: the raw 48x24 signed heights (base64, for the
# mineral/life overlay math) + a precomputed 48x24 RGB image (base64) in the
# exact fract.cpp palette. Keyed by seed so planets sharing a seed share data.
surfaces = {}
for (x, y, orb), p in planets_by_key.items():
    seed = p["seed"]
    if seed in surfaces or seed not in nat: continue
    h = nat[seed]
    pal = palette(p["species"])
    rgb = bytearray(48 * 24 * 3)
    heights = bytearray(48 * 24)          # unsigned (val+128) for JS
    for i, v in enumerate(h[:48 * 24]):
        c = albedo(pal, v)
        rgb[i*3] = (c >> 16) & 0xFF; rgb[i*3+1] = (c >> 8) & 0xFF; rgb[i*3+2] = c & 0xFF
        heights[i] = (v + 128) & 0xFF
    surfaces[seed] = {
        "rgb": base64.b64encode(bytes(rgb)).decode(),
        "h":   base64.b64encode(bytes(heights)).decode(),
    }

# ---------------------------------------------------------------- emit data
# per-species 64-byte contour palettes + EGA colortable: the browser colorizes
# the full-res fractal surface exactly like fract.cpp's ToAlbedo.
species_used = sorted({p["species"] for p in planets_by_key.values()})
palettes = {sp: list(palette(sp)) for sp in species_used}

DATA = {
    "classColor": CLASS_COLOR,
    "ev": EV, "ename": ENAME, "surf": SURF, "temp": TEMP, "compounds": COMPOUNDS,
    "palettes": palettes,
    "colortable": colortable,
    "systems": [
        {"x": s["x"], "y": s["y"], "cls": s["cls"], "mask": s["mask"],
         "flare": s["flare"],
         "planets": [
             {"x": s["x"], "y": s["y"], "orbit": orb,
              "species": pl["species"], "seed": pl["seed"],
              "a": attrs.get((s["x"], s["y"], orb))}
             for orb, pl in sorted(s["planets"].items())
         ]}
        for s in systems.values()
    ],
    "nebulae": nebulae,
    "surfaces": surfaces,
}

TEMPLATE = (pathlib.Path(__file__).resolve().parent / "explorer_template.html").read_text(encoding="utf-8")
FRACT_JS = (pathlib.Path(__file__).resolve().parent / "fract_port.js").read_text(encoding="utf-8")
html = TEMPLATE.replace("/*__DATA__*/", json.dumps(DATA, separators=(",", ":")))
html = html.replace("/*__FRACT_JS__*/", FRACT_JS)
OUT.write_text(html, encoding="utf-8")
sz = OUT.stat().st_size
print(f"wrote {OUT}  ({sz/1024:.0f} KB)  "
      f"{len(DATA['systems'])} systems, "
      f"{sum(len(s['planets']) for s in DATA['systems'])} planets, "
      f"{len(nebulae)} nebulae, {len(surfaces)} surfaces")
