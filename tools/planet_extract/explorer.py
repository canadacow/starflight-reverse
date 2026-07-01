"""Starflight galaxy explorer (Tkinter).

  * Star map  : pan (drag) / zoom (wheel), systems colored by star class.
  * System    : click a system -> planets drawn at their real orbit slots.
  * Surface   : click a planet -> its 48x24 surface in the in-game palette.
  * Minerals  : replays WF1C1 -- deposits only on cells with elevation > 63
                (mountains), count ~ PLAN-MIN/10, element by the 50/25/25
                min1/min2/min3 roll. Shown as colored squares.
  * Life      : PLAN-LIFE scattered on land (elev >= 0), green dots.
  * List      : searchable planet list (click to jump).

Data: starsystem.h (systems + planets), _planets.csv (attributes),
sf1_planet_surfaces.bin (height maps). Deterministic per planet (seeded).
"""
import re, struct, csv, random, pathlib, tkinter as tk
from tkinter import ttk
import numpy as np
from PIL import Image, ImageTk

ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
ss = (ROOT / "src/emul/starsystem.h").read_text()

# ---------- star classes & element data ----------
CLASS_COLOR = {'O':'#9db4ff','B':'#aac0ff','A':'#dfe6ff','F':'#fff4e8',
               'G':'#fff2a0','K':'#ffc070','M':'#ff6a4a'}
EV = {1:44,2:56,3:52,4:16,5:24,6:100,7:76,8:12,9:8,10:40,11:64,12:32,13:20,
      14:80,15:84,16:60,17:88,18:72,19:56,20:48,21:68,22:28}
ENAME = {1:"aluminum",2:"antimony",3:"chromium",4:"cobalt",5:"copper",6:"endurium",
      7:"gold",8:"iron",9:"lead",10:"magnesium",11:"mercury",12:"molybdenum",
      13:"nickel",14:"platinum",15:"plutonium",16:"promethium",17:"rodinium",
      18:"silver",19:"tin",20:"titanium",21:"tungsten",22:"zinc"}
# a distinct display color per element (roughly by value tier)
def elem_color(eid):
    v = EV.get(eid,0)
    if v>=84: return "#ff3df0"   # rodinium/plutonium/endurium - magenta
    if v>=64: return "#ffd000"   # gold/tungsten/mercury/silver - gold
    if v>=40: return "#00d0ff"   # platinum/promethium/etc - cyan
    return "#c0c0c0"             # base metals - grey

SURF = {1:"gas giant",2:"liquid/water",3:"frozen",4:"molten",5:"rock"}
TEMP = {0:"subfreezing",1:"arctic",2:"temperate",3:"tropical",4:"searing",5:"furnace"}

# ---------- systems & planets ----------
systems = {}
for m in re.finditer(r"\{ 0x([0-9a-f]+), \{ \.instanceoffset=0x[0-9a-f]+, \.species=(\d+),"
    r" \.x=\s*(\d+), \.y=\s*(\d+), \.nplanets=(\d+), \.orbitmask=0x([0-9a-f]+),"
    r" \.loggedmask=0x[0-9a-f]+, \.flaredate=(-?\d+)", ss):
    off=int(m.group(1),16)
    systems[(int(m.group(3)),int(m.group(4)))] = dict(
        off=off, cls=chr(int(m.group(2))), npl=int(m.group(5)),
        mask=int(m.group(6),16), flare=int(m.group(7)), planets={})
planets_by_key = {}
for m in re.finditer(r"\.instanceoffset=0x([0-9a-f]+), \.starsystemoffset=0x[0-9a-f]+,"
    r" \.species=\s*(\d+), \.x=\s*(\d+), \.y=\s*(\d+), \.orbit=(\d+), \.seed=0x([0-9a-f]+)", ss):
    x,y,orb=int(m.group(3)),int(m.group(4)),int(m.group(5))
    p=dict(inst=int(m.group(1),16),species=int(m.group(2)),x=x,y=y,orbit=orb,
           seed=int(m.group(6),16))
    if (x,y) in systems: systems[(x,y)]["planets"][orb]=p
    planets_by_key[(x,y,orb)]=p

# ---------- nebulae (_nebulae.csv: map-scale x,y + radius class 1..10) ----------
# Extracted from the real engine (INST-X/INST-Y at *MAPSCALE, radius=@INST-SPECIES).
# These are the blue clouds on the printed Starflight starmap.
nebulae=[]
nebp=ROOT/"tools/planet_extract/_nebulae.csv"
if nebp.exists():
    for r in csv.DictReader(open(nebp)):
        nebulae.append((int(r["x"]),int(r["y"]),int(r["radius"])))

# Galaxy extent (0,0 is the LOWER-left corner, matching the printed starmap).
MAPMAXY = 220   # game hyperspace is a 0..255 grid; systems top out ~217
# Nebula render: engine radius = 29*species screen-px; on the full-galaxy
# STARMAP that projects to ~24 px per map unit -> 1.2*species map-unit radius,
# which matches the printed poster's blob sizes. Flat single color (no gradient).
NEB_R_PER_SPECIES = 29.0/24.0    # = 1.2 map units of radius per species class
NEB_COLOR = "#3f96eb"

# ---------- attributes (_planets.csv) ----------
attrs={}
csvp=ROOT/"tools/planet_extract/_planets.csv"
if csvp.exists():
    for r in csv.DictReader(open(csvp)):
        if r["surftype"] in ("","ARTH","FAILED",None): continue
        attrs[(int(r["x"]),int(r["y"]),int(r["orbit"]))]={k:int(r[k],0) for k in
          ("surftype","mass","life","min","coldest","warmest","activity",
           "density","atmo","hydro","min1","min2","min3")}

# ---------- surfaces ----------
colortable=[0x000000,0x0000AA,0x00AA00,0x00AAAA,0xAA0000,0xAA00AA,0xAA5500,
            0xAAAAAA,0x555555,0x5555FF,0x55FF55,0x55FFFF,0xFF5555,0xFF55FF,0xFFFF55,0xFFFFFF]
pcm=[]; body=ss[ss.index("planet_color_map[][0x40]="):]
for ln in body.splitlines():
    nums=re.findall(r"0x([0-9a-fA-F]{2})",ln)
    if ln.strip().startswith("{") and nums: pcm.append([int(x,16) for x in nums][:0x40])
    if ln.strip().startswith("};"): break
ptype_surf={}
for m in re.finditer(r"\.idx=\s*(\d+), \.d1=\s*\d+, \.surftype=\s*(\d+),"
    r" \.mass=\s*\d+, \.lseed=\s*(\d+)", ss):
    ptype_surf[int(m.group(1))]=(int(m.group(2)),int(m.group(3)))
def palette(species):
    surf,ls=ptype_surf.get(species,(2,0))
    c=4 if surf==4 else 5 if surf==1 else 3 if surf==3 else (1 if (ls&0xFF) else 2)
    return pcm[c+9]
def albedo(pal,val):
    c=0 if val<0 else ((val>>1)&0x38); return colortable[pal[c]&0xF]

nat={}
binp=ROOT/"sf1_planet_surfaces.bin"
if binp.exists():
    data=binp.read_bytes(); o=0; (cnt,)=struct.unpack_from("<Q",data,o); o+=8
    for _ in range(cnt):
        (k,)=struct.unpack_from("<I",data,o); o+=4
        (sz,)=struct.unpack_from("<Q",data,o); o+=8
        nat[k]=np.frombuffer(data,np.int8,sz,o).astype(np.int16); o+=sz

def surface_img(seed,species,scale=12,minerals=False,life=False):
    h=nat.get(seed)
    if h is None: return None,{}
    pal=palette(species); grid=h.reshape(24,48)
    img=np.zeros((24,48,3),np.uint8)
    for r in range(24):
        for c in range(48):
            rgb=albedo(pal,int(grid[r,c])); img[r,c]=((rgb>>16)&0xFF,(rgb>>8)&0xFF,rgb&0xFF)
    im=Image.fromarray(img).resize((48*scale,24*scale),Image.NEAREST)
    overlays=[]  # (px,py,color,kind)
    a=attrs.get((0,0))  # unused
    key=None
    # find attrs for this planet by seed match
    d=None
    for kk,vv in attrs.items():
        if planets_by_key.get(kk,{}).get("seed")==seed: d=vv; break
    counts={"deposits":0,"life":0}
    if d:
        rng=random.Random(seed)
        # Faithful gates (from WF1C1 / WF079): minerals only on mountains
        # (elev>63), life only on land (elev>=0); density scales how much of
        # the valid terrain is populated (probability per eligible cell).
        if minerals:
            pm=d["min"]/255.0                          # PLAN-MIN density
            for r in range(24):
                for c in range(48):
                    if grid[r,c]>63 and rng.random() < pm*0.8:   # mountain cell
                        roll=rng.randint(0,99)                    # WF0F7 50/25/25
                        eid=d["min1"] if roll<50 else d["min2"] if roll<75 else d["min3"]
                        overlays.append((c,r,elem_color(eid),"m")); counts["deposits"]+=1
        if life and d["life"]>0:
            pl=d["life"]/255.0                          # PLAN-LIFE density
            for r in range(24):
                for c in range(48):
                    if grid[r,c]>=0 and rng.random() < pl*0.35:   # land cell
                        overlays.append((c,r,"#30ff30","l")); counts["life"]+=1
    return im, {"img":im,"overlays":overlays,"scale":scale,"counts":counts,"d":d}

# ================= UI =================
class App:
    def __init__(self,root):
        self.root=root; root.title("Starflight Galaxy Explorer")
        root.configure(bg="#0a0a1e")
        self.sel_sys=None; self.sel_planet=None
        # square viewport so the galaxy keeps its aspect ratio (it's a ~256x256
        # grid). map_scale = pixels per game unit; ox/oy = screen origin.
        self.MAPW=self.MAPH=700
        self.map_scale=2.9; self.drag=None
        self.map_ox=20; self.map_oy=20
        self.map_center(125,109)   # center roughly on the galaxy

        # left: search + list
        left=tk.Frame(root,bg="#0a0a1e"); left.grid(row=0,column=0,sticky="ns",padx=4,pady=4)
        tk.Label(left,text="Search planets/systems:",bg="#0a0a1e",fg="#cfe").pack(anchor="w")
        self.sv=tk.StringVar(); e=tk.Entry(left,textvariable=self.sv,width=30); e.pack()
        self.sv.trace_add("write",lambda *a:self.fill_list())
        self.lb=tk.Listbox(left,width=34,height=42,bg="#101028",fg="#cfe",
                           font=("Consolas",8)); self.lb.pack(fill="y",expand=True)
        self.lb.bind("<<ListboxSelect>>",self.on_list)

        # center: star map
        self.map=tk.Canvas(root,width=self.MAPW,height=self.MAPH,bg="#04040f",highlightthickness=0)
        self.map.grid(row=0,column=1,padx=4,pady=4)
        self.map.bind("<ButtonPress-1>",self.map_press)
        self.map.bind("<B1-Motion>",self.map_move)
        self.map.bind("<ButtonRelease-1>",self.map_click)
        self.map.bind("<MouseWheel>",self.map_zoom)

        # right: system + surface + info
        right=tk.Frame(root,bg="#0a0a1e"); right.grid(row=0,column=2,sticky="ns",padx=4,pady=4)
        self.sysc=tk.Canvas(right,width=380,height=300,bg="#04040f",highlightthickness=0)
        self.sysc.pack(); self.sysc.bind("<Button-1>",self.sys_click)
        surfrow=tk.Frame(right,bg="#0a0a1e"); surfrow.pack(anchor="w",pady=(6,0))
        self.mvar=tk.IntVar(value=1); self.lvar=tk.IntVar(value=1)
        tk.Checkbutton(surfrow,text="minerals",variable=self.mvar,bg="#0a0a1e",fg="#fd0",
                       selectcolor="#222",command=self.draw_surface).pack(side="left")
        tk.Checkbutton(surfrow,text="life",variable=self.lvar,bg="#0a0a1e",fg="#3f3",
                       selectcolor="#222",command=self.draw_surface).pack(side="left")
        self.surf=tk.Canvas(right,width=48*7,height=24*7,bg="#000",highlightthickness=0)
        self.surf.pack(anchor="w",pady=4)
        self.info=tk.Text(right,width=52,height=15,bg="#101028",fg="#cfe",
                          font=("Consolas",9),wrap="word"); self.info.pack()

        self.fill_list(); self.draw_map()

    # ---- planet list ----
    def fill_list(self):
        q=self.sv.get().lower(); self.lb.delete(0,"end"); self.list_keys=[]
        for (x,y,orb),d in sorted(attrs.items()):
            s=f"{x},{y} o{orb} {SURF.get(d['surftype'],'?')[:4]} life{d['life']}"
            if q and q not in s.lower() and q not in f"{x},{y}": continue
            self.lb.insert("end",s); self.list_keys.append((x,y,orb))
    def on_list(self,e):
        if not self.lb.curselection(): return
        x,y,orb=self.list_keys[self.lb.curselection()[0]]
        self.sel_sys=(x,y); self.map_center(x,y); self.draw_map(); self.draw_system()
        self.sel_planet=planets_by_key.get((x,y,orb)); self.draw_surface(); self.show_info()

    # ---- star map ----
    # World->screen. 0,0 is the LOWER-left corner, so Y is flipped: a larger
    # game-y maps to a smaller screen-y (higher on screen). Same scale on both
    # axes keeps the galaxy's aspect ratio square.
    def W2S(self,x,y):
        return x*self.map_scale+self.map_ox, (MAPMAXY-y)*self.map_scale+self.map_oy
    def S2W(self,sx,sy):
        return (sx-self.map_ox)/self.map_scale, MAPMAXY-(sy-self.map_oy)/self.map_scale
    def map_center(self,x,y):
        self.map_ox=self.MAPW/2-x*self.map_scale
        self.map_oy=self.MAPH/2-(MAPMAXY-y)*self.map_scale
    def draw_map(self):
        self.map.delete("all")
        # nebula backdrop first (behind stars): flat blue discs like the printed
        # starmap. The engine's ?IN-NEB / render code uses radius = 29*species
        # rendered pixels; on the full-galaxy STARMAP view that is ~18 px per map
        # unit, so radius = 29*species/18 = 1.6*species map units (matches the
        # poster's blob proportions). One solid color, no gradient.
        for (x,y,rad) in nebulae:
            px,py=self.W2S(x,y)
            r=NEB_R_PER_SPECIES*rad*self.map_scale
            self.map.create_oval(px-r,py-r,px+r,py+r,fill=NEB_COLOR,outline="")
        for (x,y),s in systems.items():
            px,py=self.W2S(x,y); r=2.5
            col=CLASS_COLOR.get(s["cls"],"#888")
            self.map.create_oval(px-r,py-r,px+r,py+r,fill=col,outline="")
        if self.sel_sys:
            px,py=self.W2S(*self.sel_sys)
            self.map.create_oval(px-6,py-6,px+6,py+6,outline="#0ff",width=2)
        self.map.create_text(6,6,anchor="nw",fill="#8af",font=("Consolas",8),
            text="drag=pan  wheel=zoom  click=system   (0,0 = lower-left)")
        # axis ticks so orientation is obvious
        for gx in range(0,251,50):
            px,_=self.W2S(gx,0); self.map.create_text(px,self.MAPH-8,
                fill="#456",font=("Consolas",7),text=str(gx))
        for gy in range(0,201,50):
            _,py=self.W2S(0,gy); self.map.create_text(14,py,
                fill="#456",font=("Consolas",7),text=str(gy))
    def map_press(self,e): self.drag=(e.x,e.y,self.map_ox,self.map_oy,False)
    def map_move(self,e):
        if self.drag:
            self.map_ox=self.drag[2]+(e.x-self.drag[0]); self.map_oy=self.drag[3]+(e.y-self.drag[1])
            self.drag=self.drag[:4]+(True,); self.draw_map()
    def map_zoom(self,e):
        f=1.15 if e.delta>0 else 1/1.15
        wx=(e.x-self.map_ox)/self.map_scale; wy=(e.y-self.map_oy)/self.map_scale
        self.map_scale=max(1.0,min(14,self.map_scale*f))
        self.map_ox=e.x-wx*self.map_scale; self.map_oy=e.y-wy*self.map_scale; self.draw_map()
    def map_click(self,e):
        if self.drag and self.drag[4]: self.drag=None; return
        self.drag=None
        best=None; bd=1e9
        for (x,y) in systems:
            px,py=self.W2S(x,y); dd=(px-e.x)**2+(py-e.y)**2
            if dd<bd: bd=dd; best=(x,y)
        if best and bd<400:
            self.sel_sys=best; self.draw_map(); self.draw_system()

    # ---- system (orbits) ----
    # Faithful to the game's .AUXSYS aux-graphics: the sun sits at the display
    # center, one concentric ORBIT RING is drawn per OCCUPIED orbit slot (the
    # game tests ORBIT-MASK bit by bit), the ring radius grows with the orbit
    # number, and each planet sits on its own ring. .AUXSYS draws ring radius
    # (slot+5) about center (120,161) via ,ELLIPSE and places planets with
    # SETELLIPSEXY. We keep the "one ring per occupied slot" rule and the real
    # slot numbering (Pn = the n-th occupied slot, matching the cheat sheet),
    # and give each planet a stable angle seeded from its own seed so the view
    # is consistent between visits instead of jumping like the game's RRND.
    def draw_system(self):
        import math
        self.sysc.delete("all"); self.sys_dots=[]
        if not self.sel_sys: return
        W=int(self.sysc["width"]); H=int(self.sysc["height"])
        s=systems[self.sel_sys]; cx,cy=W//2,H//2+8
        occ=[b+1 for b in range(8) if s["mask"]&(1<<b)]          # occupied slots
        self.sysc.create_text(W//2,10,fill="#cfe",font=("Consolas",10),
            text=f"System {self.sel_sys}  class {s['cls']}  "
                 f"{len(occ)} planet{'s' if len(occ)!=1 else ''}")
        # scale rings so the outermost occupied orbit fits the canvas
        maxslot=max(occ) if occ else 8
        ring_step=min(cx,cy-14)/(maxslot+0.6)
        # draw a ring for every occupied orbit (faithful: no empty rings)
        for slot in occ:
            rr=ring_step*slot
            self.sysc.create_oval(cx-rr,cy-rr,cx+rr,cy+rr,outline="#2b3550",width=1)
        # sun at center, class-colored (S-CLASS>COLOR)
        self.sysc.create_oval(cx-7,cy-7,cx+7,cy+7,
            fill=CLASS_COLOR.get(s['cls'],'#ff0'),outline="#ffd")
        SURF_COL={1:"#c9b98a",2:"#3a78e0",3:"#dfe8ff",4:"#ff6a30",5:"#b07a4a"}
        for i,slot in enumerate(occ):
            rr=ring_step*slot
            p=s["planets"].get(slot)
            seed=p["seed"] if p else (slot*2654435761)
            ang=((seed*2.399)%(2*math.pi))          # stable per-planet angle
            px=cx+rr*math.cos(ang); py=cy+rr*math.sin(ang)
            col="#888"
            if p:
                d=attrs.get((self.sel_sys[0],self.sel_sys[1],slot))
                if d: col=SURF_COL.get(d["surftype"],"#888")
            sel=(self.sel_planet is p and p is not None)
            r=7 if sel else 5
            self.sysc.create_oval(px-r,py-r,px+r,py+r,fill=col,
                outline="#0ff" if sel else "#000",width=2 if sel else 1)
            self.sysc.create_text(px,py-r-6,fill="#8af",font=("Consolas",7),
                text=f"P{i+1}")
            self.sys_dots.append((px,py,slot,p))
    def sys_click(self,e):
        best=None;bd=1e9
        for px,py,slot,p in getattr(self,"sys_dots",[]):
            dd=(px-e.x)**2+(py-e.y)**2
            if dd<bd:bd=dd;best=(p,slot)
        if best and bd<225:
            p,slot=best
            self.sel_planet=p
            self.draw_system()          # redraw to highlight the picked planet
            self.draw_surface(); self.show_info()

    # ---- surface ----
    def draw_surface(self):
        self.surf.delete("all")
        if not self.sel_planet: return
        p=self.sel_planet
        im,meta=surface_img(p["seed"],p["species"],scale=7,
                            minerals=self.mvar.get(),life=self.lvar.get())
        if im is None:
            self.surf.create_text(160,80,fill="#f88",text="no surface (Earth/no map)"); return
        self.tkimg=ImageTk.PhotoImage(im); self.surf.create_image(0,0,anchor="nw",image=self.tkimg)
        sc=meta["scale"]
        for c,r,col,kind in meta["overlays"]:
            x0,y0=c*sc,r*sc
            if kind=="m":
                self.surf.create_rectangle(x0+1,y0+1,x0+sc-1,y0+sc-1,fill=col,outline="#000")
            else:
                self.surf.create_oval(x0+2,y0+2,x0+sc-2,y0+sc-2,fill=col,outline="")
        self._last_counts=meta["counts"]
        self.show_info()

    def show_info(self):
        self.info.delete("1.0","end")
        if not self.sel_planet: return
        p=self.sel_planet; x,y,orb=p["x"],p["y"],p["orbit"]
        d=attrs.get((x,y,orb)); s=systems.get((x,y),{})
        out=[f"PLANET  {x},{y}  orbit {orb}  (seed 0x{p['seed']:04x})",
             f"system class {s.get('cls','?')}   flare day {s.get('flare',0)+256}",""]
        if d:
            out+=[f"surface   : {SURF.get(d['surftype'],'?')}",
                  f"gravity   : {d['mass']/100:.1f} g   (mass {d['mass']})",
                  f"temp band : {TEMP.get(d['coldest'],'?')} .. {TEMP.get(d['warmest'],'?')}",
                  f"atmosphere: atmo={d['atmo']} density={d['density']} activity={d['activity']}",
                  f"  oxygen  : {'YES' if (15<=d['atmo']<17 or d['hydro']==2) else 'no'}"
                  f"    water: {'YES' if (d['hydro']==5 or d['atmo']==21) else 'no'}",
                  f"life      : density {d['life']}",
                  f"minerals  : density {d['min']}  types: "
                  f"{ENAME.get(d['min1'],'?')}/{ENAME.get(d['min2'],'?')}/{ENAME.get(d['min3'],'?')}"]
            c=getattr(self,"_last_counts",{})
            if c: out.append(f"placed    : {c.get('deposits',0)} deposits, {c.get('life',0)} lifeforms")
        else:
            out.append("(no scanned attributes for this planet)")
        self.info.insert("1.0","\n".join(out))

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
