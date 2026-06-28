"""Re-decode the PLANET attribute file (62 records x 22 bytes) directly from
Starb.com with the correct PLANCOMP field layout, to recover WARMEST/COLDEST/
ATMO that starsystem.h's planettypes table zeroed out.

PLANET file: directory idx 0x20, start 0x658f0, reclen 0x16=22 (LoadDataType
plan_dash_mass {PLANETIDX,0x02,0x02,0x16,...}).  Starb off = 0x658f0-0x3e800.
Layout (PLANCOMP): 0 type,1 surf,2-3 mass,4 life,5-6 lseed,7-8 tseed,9 min,
 10 aruin,11 rruin,12-14 mineral1-3,15 coldest,16 warmest,17-18 atmo-act,
 19 atmo-dens,20 narrowest,21 flattest.  species(1-60) indexes this table.
"""
import pathlib, struct
b = pathlib.Path(r"C:\dev\starflight-reverse\starflt1-in\Starb.com").read_bytes()
BASE = 0x658f0 - 0x3e800
REC = 22
def u8(o): return b[o]
def u16(o): return b[o] | (b[o+1] << 8)
def s16(o):
    v = u16(o); return v - 0x10000 if v >= 0x8000 else v

print(f"PLANET records at Starb 0x{BASE:x}, reclen {REC}")
print(f"{'idx':>3}{'type':>5}{'surf':>5}{'mass':>5}{'life':>5}{'min':>5}"
      f"{'cold':>5}{'warm':>5}{'atmoA':>6}{'atmoD':>6}")
nonzero_temp = 0
for i in range(62):
    o = BASE + i*REC
    typ=u8(o); surf=u8(o+1); mass=u16(o+2); life=u8(o+4); mn=u8(o+9)
    cold=u8(o+15); warm=u8(o+16); aa=s16(o+17); ad=u8(o+19)
    if cold or warm: nonzero_temp += 1
    if i < 5 or 16 <= i <= 36 or cold or warm:
        print(f"{i:>3}{typ:>5}{surf:>5}{mass:>5}{life:>5}{mn:>5}"
              f"{cold:>5}{warm:>5}{aa:>6}{ad:>6}")
print(f"\nrecords with nonzero cold/warm: {nonzero_temp}/62")
