"""Render the 'best planets' as the in-game orbital view, using the exact
fract.cpp color pipeline (GetPlanetColorMap + ToAlbedo) over the validated
height maps.  Output: a labeled PNG contact sheet.
"""
import re, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import simulate as S          # runs the sim; gives S.ranked, S.nat, S.role, S.status

ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
ss = (ROOT / "src/emul/starsystem.h").read_text()

# ---- colortable (fract.cpp) : EGA 16-color, 0xRRGGBB
colortable = [0x000000,0x0000AA,0x00AA00,0x00AAAA,0xAA0000,0xAA00AA,0xAA5500,
              0xAAAAAA,0x555555,0x5555FF,0x55FF55,0x55FFFF,0xFF5555,0xFF55FF,
              0xFFFF55,0xFFFFFF]

# ---- planet_color_map[][0x40]
rows = []
body = ss[ss.index("planet_color_map[][0x40]="):]
for line in body.splitlines():
    nums = re.findall(r"0x([0-9a-fA-F]{2})", line)
    if line.strip().startswith("{") and nums:
        rows.append([int(x,16) for x in nums][:0x40])
    if line.strip().startswith("};"): break
planet_color_map = rows
# ---- planettypes surftype/lseed for GetPlanetColorMap
ptype_surf = {}
for m in re.finditer(r"\.idx=\s*(\d+), \.d1=\s*\d+, \.surftype=\s*(\d+),"
    r" \.mass=\s*\d+, \.lseed=\s*(\d+)", ss):
    ptype_surf[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))

def get_palette(species):
    surf, lseed = ptype_surf.get(species, (2, 0))
    if surf == 4: c = 4
    elif surf == 1: c = 5
    elif surf == 3: c = 3
    else: c = 1 if (lseed & 0xFF) != 0 else 2
    return planet_color_map[c + 9]

def to_albedo(palette, val):                       # exact ToAlbedo
    c = 0 if val < 0 else ((val >> 1) & 0x38)
    return colortable[palette[c] & 0xF]

def render_planet(seed, species):
    n = S.nat.get(seed)
    if n is None: return None
    pal = get_palette(species)
    img = np.zeros((24, 48, 3), np.uint8)
    h = n.astype(np.int16)
    for t in range(min(len(h), 1152)):
        rgb = to_albedo(pal, int(h[t]))
        r, c = t // 48, t % 48
        img[r, c] = ((rgb >> 16) & 0xFF, (rgb >> 8) & 0xFF, rgb & 0xFF)
    return img

# ---- pick top planets (exclude the all-zero/dead duds; want viable best)
top = [p for p in S.ranked if p["total$"] > 0][:16]

K = 6                      # pixel upscale -> 288x144 tiles
TW, TH = 48*K, 24*K
CAPH = 34                  # caption strip
COLS, ROWS = 4, 4
PAD = 8
sheetW = COLS*TW + (COLS+1)*PAD
sheetH = ROWS*(TH+CAPH) + (ROWS+1)*PAD + 28
sheet = Image.new("RGB", (sheetW, sheetH), (8, 10, 26))
draw = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype("arial.ttf", 12); big = ImageFont.truetype("arialbd.ttf", 16)
except Exception: font = ImageFont.load_default(); big = font

draw.text((PAD, 6), "STARFLIGHT - BEST PLANETS (fract.cpp terrain, in-game palette)  "
          "mineral + bio + colony, MU", fill=(180,200,255), font=big)

for idx, p in enumerate(top):
    arr = render_planet(p["seed"], p["species"])
    if arr is None: continue
    tile = Image.fromarray(arr).resize((TW, TH), Image.NEAREST)
    r, c = divmod(idx, COLS)
    x = PAD + c*(TW+PAD); y = 28 + PAD + r*(TH+CAPH+PAD)
    sheet.paste(tile, (x, y))
    draw.rectangle([x, y, x+TW-1, y+TH-1], outline=(60,70,110))
    rl = S.role(p)
    cap1 = f"{p['x']},{p['y']} o{p['orbit']} ({p['cls']})  {S.status(p)}"
    cap2 = f"M{p['mineral$']/1000:.0f}k B{p['bio$']/1000:.1f}k C{p['colony$']/1000:.0f}k = {p['total$']/1000:.0f}k"
    draw.text((x+2, y+TH+1), cap1 + ("  "+rl if rl else ""), fill=(200,210,235), font=font)
    draw.text((x+2, y+TH+15), cap2, fill=(255,225,140), font=font)

out = ROOT / "tools/planet_ranking/best_planets.png"
sheet.save(out)
print("wrote", out, sheet.size)
