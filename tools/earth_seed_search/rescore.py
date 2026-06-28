"""Re-rank the seed search with land-IoU (intersection-over-union of the
land masks), which an all-ocean map scores 0 on, and render a PNG
contact sheet."""
from pathlib import Path

import numpy as np

import search as S

OUT_DIR = Path(__file__).resolve().parent


def main():
    natives = S.load_natives()
    earth = S.native_to_grid(natives[S.EARTH_SEED])
    ops = S.trace_mercator()
    stds = S.std_schedule(ops)
    grids = S.replay_all(ops, stds, np.arange(0x10000, dtype=np.uint32))

    target = earth.reshape(-1)
    t_land = target >= 0
    g_land = grids >= 0

    inter = (g_land & t_land[None, :]).sum(axis=1)
    union = (g_land | t_land[None, :]).sum(axis=1)
    iou = inter / np.maximum(union, 1)

    tpr = inter / t_land.sum()                                # land recall
    tnr = ((~g_land) & (~t_land)[None, :]).sum(axis=1) / (~t_land).sum()
    bal = (tpr + tnr) / 2

    order = np.argsort(-iou)
    print("top seeds by land-IoU:")
    for i in order[:12]:
        print(f"  seed 0x{i:04x}: IoU={iou[i]:.3f} balanced-acc={bal[i]:.3f} "
              f"land%={g_land[i].mean():.2f}")
    print(f"\nbaselines: all-ocean IoU=0.000, "
          f"random map IoU~{iou.mean():.3f}, Earth land%={t_land.mean():.2f}")
    e = S.EARTH_SEED
    print(f"Earth's own seed 0x{e:04x}: IoU={iou[e]:.3f}")

    top = [int(i) for i in order[:11]]
    K = 8
    tiles = [S.to_rgb(earth)] + [S.to_rgb(grids[i].reshape(S.H, S.W)) for i in top]
    tiles = [S.upscale(t, K)[::-1] for t in tiles]  # flip to screen orientation
    sep = 4
    cols, rows = 4, 3
    th, tw = tiles[0].shape[:2]
    sheet = np.full((rows * th + (rows - 1) * sep,
                     cols * tw + (cols - 1) * sep, 3), 255, dtype=np.uint8)
    for n, t in enumerate(tiles):
        r, c = divmod(n, cols)
        y0 = r * (th + sep); x0 = c * (tw + sep)
        sheet[y0:y0 + th, x0:x0 + tw] = t

    from PIL import Image
    Image.fromarray(sheet).save(OUT_DIR / "earth_vs_top_seeds.png")
    print(f"\nwrote {OUT_DIR / 'earth_vs_top_seeds.png'}")
    print("layout: top-left = hand-drawn Earth; then best-IoU seeds in reading order:")
    print("  " + ", ".join(f"0x{i:04x}" for i in top))


if __name__ == "__main__":
    import sys
    sys.setrecursionlimit(10000)
    main()
