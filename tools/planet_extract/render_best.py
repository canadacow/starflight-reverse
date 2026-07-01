"""Render the new best-planets ranking (real engine data, rank_best.py) as the
in-game orbital view using the exact fract.cpp palette pipeline."""
import re, struct, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rank_best as RB           # gives RB.rows (sorted), RB.ROLE, RB.ENAME

ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
ss = (ROOT / "src/emul/starsystem.h").read_text()

# ---- fract.cpp EGA colortable
colortable = [0x000000,0x0000AA,0x00AA00,0x00AAAA,0xAA0000,0xAA00AA,0xAA5500,
              0xAAAAAA,0x555555,0x5555FF,0x55FF55,0x55FFFF,0xFF5555,0xFF55FF,
              0xFFFF55,0xFFFFFF]
# ---- planet_color_map[][0x40]
pcm = []
body = ss[ss.index("planet_color_map[][0x40]="):]
for ln in body.splitlines():
    nums = re.findall(r"0x([0-9a-fA-F]{2})", ln)
    if ln.strip().startswith("{") and nums: pcm.append([int(x,16) for x in nums][:0x40])
    if ln.strip().startswith("};"): break
ptype_surf = {}
for m in re.finditer(r"\.idx=\s*(\d+), \.d1=\s*\d+, \.surftype=\s*(\d+),"
    r" \.mass=\s*\d+, \.lseed=\s*(\d+)", ss):
    ptype_surf[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
def get_palette(species):
    surf, lseed = ptype_surf.get(species, (2,0))
    c = 4 if surf==4 else 5 if surf==1 else 3 if surf==3 else (1 if (lseed&0xFF) else 2)
    return pcm[c+9]
def to_albedo(pal, val):
    c = 0 if val < 0 else ((val>>1)&0x38)
    return colortable[pal[c]&0xF]

# ---- validated height-map natives by seed
data = (ROOT/"sf1_planet_surfaces.bin").read_bytes(); off=0
(cnt,)=struct.unpack_from("<Q",data,off); off+=8
nat={}
for _ in range(cnt):
    (k,)=struct.unpack_from("<I",data,off); off+=4
    (sz,)=struct.unpack_from("<Q",data,off); off+=8
    nat[k]=np.frombuffer(data,np.int8,sz,off); off+=sz

def render(seed, species):
    n = nat.get(seed)
    if n is None: return None
    pal = get_palette(species); h = n.astype(np.int16)
    img = np.zeros((24,48,3), np.uint8)
    for t in range(min(len(h),1152)):
        rgb = to_albedo(pal, int(h[t])); r,c = t//48, t%48
        img[r,c] = ((rgb>>16)&0xFF,(rgb>>8)&0xFF,rgb&0xFF)
    return img

top = [d for d in RB.rows if d["total"] > 0][:16]
K=6; TW,TH=48*K,24*K; CAP=42; COLS,ROWS=4,4; PAD=8
W = COLS*TW+(COLS+1)*PAD; H = 30+ROWS*(TH+CAP)+(ROWS+1)*PAD
sheet = Image.new("RGB",(W,H),(8,10,26)); dr=ImageDraw.Draw(sheet)
try: font=ImageFont.truetype("arial.ttf",11); big=ImageFont.truetype("arialbd.ttf",15)
except Exception: font=big=ImageFont.load_default()
dr.text((PAD,7),"STARFLIGHT - BEST PLANETS (real engine data: colony + mineral + bio)",
        fill=(180,200,255),font=big)
for i,d in enumerate(top):
    arr = render(int(d["seed"],0), d["species"])
    r,c = divmod(i,COLS); x=PAD+c*(TW+PAD); y=30+PAD+r*(TH+CAP+PAD)
    if arr is not None:
        sheet.paste(Image.fromarray(arr).resize((TW,TH),Image.NEAREST),(x,y))
    dr.rectangle([x,y,x+TW-1,y+TH-1],outline=(70,80,120))
    role = RB.ROLE.get((d["x"],d["y"],d["orbit"]),"")
    dr.text((x+2,y+TH+1), f"#{i+1} {d['x']},{d['y']} o{d['orbit']}"+("  "+role if role else ""),
            fill=(210,220,245),font=font)
    dr.text((x+2,y+TH+14), f"C{d['colony']//1000}k M{d['mineral']//1000}k "
            f"B{d['bio']//1000}k = {d['total']//1000}k", fill=(255,225,140),font=font)
    dr.text((x+2,y+TH+27), f"{RB.ENAME.get(d['min1'],'?')[:9]} life{d['life']}",
            fill=(150,200,150),font=font)
out = ROOT/"tools/planet_extract/best_planets.png"
sheet.save(out); print("wrote", out, sheet.size)
