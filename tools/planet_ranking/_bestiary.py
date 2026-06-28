"""Decode the CREATURE data file and apply the in-game `valuate` formula.

CREATURE file: directory idx 0x44, fileno=2, start=0x69d80, blocksize=156.
Starb offset = fileoffset - 0x3e800 = 0x2b580.
Fields (FIELDS03 / ITEMS-OV / HP-OV), byte offsets within a record:
  11 size.index   12 niche   50 color#   51 stun.effect   52 hit.points
  53 t.level(temperament)   54 i.level(intelligence)   55 a.level(aggression)
  58-59 volume    56-57 height

valuate ( ITEMS-OV ):
  v = niche)val + i.level/10
  v = v * size.index
  v = v * (dist*2 + 1)        # dist from Arth(125,100); per-PLANET, not here
  if hits==0: v //= 10        # dead worth less
niche)val: n%4==0 ->10 ; elif n%2==0 ->30 ; else 50
"""
import pathlib
ROOT = pathlib.Path(r"C:\dev\starflight-reverse")
b = (ROOT / "starflt1-in/Starb.com").read_bytes()

START = 0x69d80 - 0x3e800      # 0x2b580
RECLEN = 156
NREC = 100

def u8(rec, o): return rec[o]
def u16(rec, o): return rec[o] | (rec[o+1] << 8)

def niche_val(n):
    if n % 4 == 0: return 10
    if n % 2 == 0: return 30
    return 50

def base_value(size_index, niche, i_level):
    # valuate WITHOUT the planet distance multiplier (alive)
    return (niche_val(niche) + i_level // 10) * size_index

rows = []
for i in range(NREC):
    o = START + i * RECLEN
    rec = b[o:o + RECLEN]
    if len(rec) < RECLEN: break
    size_i = u8(rec, 11); niche = u8(rec, 12)
    hits = u8(rec, 52); i_lvl = u8(rec, 54); a_lvl = u8(rec, 55)
    vol = u16(rec, 58); ht = u16(rec, 56)
    bv = base_value(size_i, niche, i_lvl)
    rows.append(dict(i=i, size=size_i, niche=niche, hits=hits, ilvl=i_lvl,
                     alvl=a_lvl, vol=vol, ht=ht, base=bv))

# sanity: field ranges
import statistics
def rng(k): vals=[r[k] for r in rows]; return f"{k}: min{min(vals)} max{max(vals)} med{int(statistics.median(vals))}"
print("field sanity over", len(rows), "records:")
for k in ("size","niche","hits","ilvl","alvl","vol","ht","base"): print("  "+rng(k))

print("\n=== TOP 15 creatures by base valuate (pre-distance, alive) ===")
print(f"{'rec':>3} {'size':>4} {'niche':>5} {'ilvl':>4} {'hits':>4} {'vol':>5} {'base$':>6}")
for r in sorted(rows, key=lambda r:-r["base"])[:15]:
    print(f"{r['i']:>3} {r['size']:>4} {r['niche']:>5} {r['ilvl']:>4} "
          f"{r['hits']:>4} {r['vol']:>5} {r['base']:>6}")
print("\n=== value-per-cargo-volume (best to capture given 8000 hold) ===")
forsale = [r for r in rows if r["vol"] > 0]
for r in sorted(forsale, key=lambda r:-(r["base"]/r["vol"]))[:10]:
    print(f"  rec{r['i']:>3} base${r['base']:>5} vol{r['vol']:>4} "
          f"-> {r['base']/r['vol']:.2f} $/vol; {8000//r['vol']} fit in full hold")
