import simulate as S
ranked = sorted([p for p in S.planets if p["ter"]], key=lambda p: -p["total$"])
top = [p for p in ranked if p["total$"] > 0][:16]
print("=== What is ACTUALLY on the 16-tile sheet ===")
for i, p in enumerate(top, 1):
    print(f"{i:2}. {p['x']},{p['y']} o{p['orbit']}  seed=0x{p['seed']:04x} "
          f"species={p['species']} total={p['total$']:.0f}")
hv = next(p for p in ranked if (p['x'], p['y'], p['orbit']) == (145, 107, 4))
r = ranked.index(hv) + 1
print(f"\nHEAVEN 145,107 o4: rank {r}/{len(ranked)} total {hv['total$']:.0f} "
      f"seed=0x{hv['seed']:04x} species={hv['species']}  in_top16={hv in top}")
print(f"16th-place cutoff total = {top[-1]['total$']:.0f}")
# sanity: does the renderer caption match the planet object? show first tile's
# caption fields exactly as render.py builds them
p = top[0]
print(f"\ntile#1 caption would read: '{p['x']},{p['y']} o{p['orbit']} ({p['cls']})'"
      f"  seed used for image = 0x{p['seed']:04x}")
