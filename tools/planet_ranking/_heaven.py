"""Locate Heaven (the Noah-9 / Mechan colony) and show how it scores in the
planet simulation.  Heaven's system is 234,20 (per ENCTRS HOMeworld> data
and the Noah-9 ruin log); the colony world is the 4th planet ("the 4th
planet, has a capacity to support several hundred thousand colonists")."""
import simulate as S

heaven_sys = (145, 107)   # Mechan homeworld: "ON" guard group sits here (ENCTRS)
print(f"=== All planets in Heaven's system {heaven_sys} ===")
sysp = [p for p in S.planets if (p["x"], p["y"]) == heaven_sys and p["ter"]]
sysp.sort(key=lambda p: p["orbit"])
print(f"system class {sysp[0]['cls'] if sysp else '?'}, "
      f"flare day-of-play {sysp[0]['flare']+256 if sysp else '?'}  "
      f"(status: {S.status(sysp[0]) if sysp else '?'})")
print(f"{'orbit':>5}{'land%':>6}{'peaks':>6}{'mineral$':>9}{'bio$':>7}"
      f"{'colony$':>8}{'total$':>8}  habitable")
for p in sysp:
    print(f"{p['orbit']:>5}{p['ter']['lf']*100:>5.0f}%{p['ter']['peaks']:>6}"
          f"{p['mineral$']:>9.0f}{p['bio$']:>7.0f}{p['colony$']:>8.0f}"
          f"{p['total$']:>8.0f}  {p.get('habitable')}")

# Heaven = 4th planet
heaven = next((p for p in sysp if p["orbit"] == 4), None)
if heaven:
    ranked = sorted([p for p in S.planets if p["ter"]], key=lambda p:-p["total$"])
    rank = ranked.index(heaven) + 1
    print(f"\nHEAVEN (234,20 orbit 4): total {heaven['total$']:.0f} MU  "
          f"-> rank {rank} of {len(ranked)}")
    print(f"  mineral {heaven['mineral$']:.0f}, bio {heaven['bio$']:.0f}, "
          f"colony {heaven['colony$']:.0f}; habitable={heaven.get('habitable')}; "
          f"status={S.status(heaven)}")
