"""Search all 65,536 MERCATOR-GEN seeds for the terrain closest to the
hand-drawn Earth map.

The generator is a Python port of src/emul/fract.cpp's MERCATOR-GEN path
(FILLARRAY -> GENANCHORS -> SETANCHORS -> FRACT-REGION/FRACTALIZE), with
MERCATOR parameters: 48x24 array, STD=117, ratio 20882/32767, SPHEREWRAP
on, SIGNEXTEND on, XYANCHOR off (so the RNG is one pure LCG stream from
the seed).

Because the fractal's control flow is purely geometric (the only
data-dependent branch, the write-if-FNULL guard, depends on cell
position, not values), the op sequence is identical for every seed.
We trace it once, then replay it vectorized across all 65,536 seeds
with numpy.

Validation: sf1_planet_surfaces.bin holds the original game's captured
48x24 natives keyed by seed. Regenerating those seeds must reproduce
them byte-for-byte (except Earth, which the devs drew by hand).
"""

import struct
import sys
from pathlib import Path

import numpy as np

REPO = Path(r"C:\dev\starflight-reverse")
BIN = REPO / "sf1_planet_surfaces.bin"
OUT_DIR = Path(__file__).resolve().parent

W, H = 48, 24
STD0 = 117
RATIO_NUM, RATIO_DEN = 20882, 32767  # NEWSTD: std = std*20882/32767
EARTH_SEED = 0x03B8

# ---------------------------------------------------------------- bin load

def load_natives():
    data = BIN.read_bytes()
    off = 0
    (count,) = struct.unpack_from("<Q", data, off); off += 8
    natives = {}
    for _ in range(count):
        (key,) = struct.unpack_from("<I", data, off); off += 4
        (size,) = struct.unpack_from("<Q", data, off); off += 8
        natives[key] = np.frombuffer(data, dtype=np.int8, count=size, offset=off).copy()
        off += size
    return natives


def native_to_grid(native):
    """bin natives are stored row j=23 first (see GetFullResPlanetData);
    convert to grid[y][x] with y=0 at the bottom like the engine array."""
    g = np.zeros((H, W), dtype=np.int16)
    t = 0
    for j in range(H - 1, -1, -1):
        g[j, :] = native[t:t + W]
        t += W
    return g

# ------------------------------------------------------- trace the fractal

# op kinds replayed later:
#   ('anchor', idx_or_None)            1 LCG draw; store raw draw if idx
#   ('e2', tgt_or_None, s1, s2)        avg2 + 1 LCG draw + clamp (+store)
#   ('e4', tgt_or_None, s1,s2,s3,s4)   avg4 + 1 LCG draw + clamp (+store)

def wrap_cell(x, y):
    # SWRAP for the mercator case: y always in range here; x wraps mod 48
    if x < 0:
        x += W
    elif x >= W:
        x -= W
    return y * W + x


def trace_mercator():
    ops = []
    written = set()

    def store_height(x, y):
        idx = wrap_cell(x, y)
        if idx in written:
            return None
        written.add(idx)
        return idx

    # GENANCHORS: 4 draws pushed a1..a4; SETANCHORS pops a4->(XUR,YLL),
    # a3->(XUR,YUR), a2->(XLL,YUR), a1->(XLL,YLL); write-if-empty.
    anchor_targets = [(W, 0), (W, 23), (0, 23), (0, 0)]  # consume a4..a1
    pending = [store_height(x, y) for (x, y) in anchor_targets]
    # a1 is drawn first; its target is consumed last. Emit draws in draw
    # order with the matching target.
    for i in range(4):
        ops.append(("anchor", pending[3 - i]))

    def yshift(t, yll, yur, ymid):
        s1 = wrap_cell(t, yll)
        s2 = wrap_cell(t, yur)
        ops.append(("e2", store_height(t, ymid), s1, s2))

    def xshift(t, xll, xur, xmid):
        s1 = wrap_cell(xll, t)
        s2 = wrap_cell(xur, t)
        ops.append(("e2", store_height(xmid, t), s1, s2))

    def fractal(xll, yll, xur, yur):
        dx1 = (xur - xll - 1) > 0
        dy1 = (yur - yll - 1) > 0
        if not (dx1 or dy1):
            return
        xmid = (xll + xur) >> 1
        ymid = (yll + yur) >> 1
        # EDGES
        if dy1:
            if xll == 0:
                yshift(xll, yll, yur, ymid)
            yshift(xur, yll, yur, ymid)
        if dx1:
            if yll == 0:
                xshift(yll, xll, xur, xmid)
            xshift(yur, xll, xur, xmid)
        # CENTER
        if dy1 and dx1:
            s = [wrap_cell(xmid, yll), wrap_cell(xmid, yur),
                 wrap_cell(xll, ymid), wrap_cell(xur, ymid)]
            ops.append(("e4", store_height(xmid, ymid), *s))
        # recurse, quadrant order from FRACTAL()
        fractal(xll, yll, xmid, ymid)
        fractal(xmid, yll, xur, ymid)
        fractal(xll, ymid, xmid, yur)
        fractal(xmid, ymid, xur, yur)

    fractal(0, 0, W, H - 1)
    assert len(written) == W * H, f"only {len(written)} cells written"
    return ops


def std_schedule(ops):
    """std decays per recursion *level*, but NEWSTD runs inside each region
    before its children; the trace above flattens recursion, so recompute
    per-op std by re-walking with the same structure."""
    stds = []

    def gen_std(xll, yll, xur, yur, std):
        dx1 = (xur - xll - 1) > 0
        dy1 = (yur - yll - 1) > 0
        if not (dx1 or dy1):
            return
        n = 0
        if dy1:
            n += (1 if xll == 0 else 0) + 1
        if dx1:
            n += (1 if yll == 0 else 0) + 1
        if dy1 and dx1:
            n += 1
        stds.extend([std] * n)
        nstd = (std * RATIO_NUM) // RATIO_DEN
        if nstd <= 0:
            nstd = 1
        xmid = (xll + xur) >> 1
        ymid = (yll + yur) >> 1
        gen_std(xll, yll, xmid, ymid, nstd)
        gen_std(xmid, yll, xur, ymid, nstd)
        gen_std(xll, ymid, xmid, yur, nstd)
        gen_std(xmid, ymid, xur, yur, nstd)

    stds_anchor = [STD0] * 4
    gen_std(0, 0, W, H - 1, STD0)
    assert len(stds_anchor) + len(stds) == len(ops)
    return stds_anchor + stds

# ------------------------------------------------------- vectorized replay

def replay_all(ops, stds, seeds):
    n = len(seeds)
    lcg = seeds.astype(np.uint32).copy()
    grid = np.zeros((n, W * H), dtype=np.int16)

    def draw(std):
        nonlocal lcg
        lcg = (lcg * 0x7ABD + 0x1B0F) & 0xFFFF
        # RRND(-std, std): ((lcg * 2std) >> 16) - std
        return ((lcg * (2 * std)) >> 16).astype(np.int16) - std

    for op, std in zip(ops, stds):
        kind = op[0]
        d = draw(std)
        if kind == "anchor":
            if op[1] is not None:
                grid[:, op[1]] = d
        elif kind == "e2":
            avg = (grid[:, op[2]] + grid[:, op[3]]) >> 1
            val = np.clip(d + avg, -0x7F, 0x7F)
            if op[1] is not None:
                grid[:, op[1]] = val
        else:  # e4
            avg = (grid[:, op[2]] + grid[:, op[3]]
                   + grid[:, op[4]] + grid[:, op[5]]) >> 2
            val = np.clip(d + avg, -0x7F, 0x7F)
            if op[1] is not None:
                grid[:, op[1]] = val
    return grid

# ------------------------------------------------------------- rendering

def to_rgb(grid_yx):
    """Simple sea/land shading: <0 water (blue), >=0 land green->brown->white."""
    img = np.zeros((H, W, 3), dtype=np.uint8)
    v = grid_yx.astype(np.int32)
    water = v < 0
    depth = np.clip(-v, 0, 127)
    img[..., 2] = np.where(water, 120 + (127 - depth), 0)
    img[..., 1] = np.where(water, 40 + (127 - depth) // 2, 0)
    land = ~water
    h = np.clip(v, 0, 127)
    img[..., 0] = np.where(land, 40 + h, img[..., 0])
    img[..., 1] = np.where(land, 110 + np.where(h > 60, h - 60, 0) // 2 - h // 3,
                           img[..., 1])
    img[..., 2] = np.where(land, 30 + np.where(h > 90, (h - 90) * 4, 0), img[..., 2])
    return img


def write_bmp(path, img):
    h, w, _ = img.shape
    row = w * 3
    pad = (4 - row % 4) % 4
    size = 54 + (row + pad) * h
    with open(path, "wb") as f:
        f.write(struct.pack("<2sIHHI", b"BM", size, 0, 0, 54))
        f.write(struct.pack("<IiiHHIIiiII", 40, w, h, 1, 24, 0,
                            (row + pad) * h, 2835, 2835, 0, 0))
        for y in range(h):  # BMP bottom-up; grid y=0 is bottom -> direct
            line = img[y, :, ::-1].tobytes()  # BGR
            f.write(line + b"\x00" * pad)


def upscale(img, k):
    return np.repeat(np.repeat(img, k, axis=0), k, axis=1)

# ---------------------------------------------------------------- main

def main():
    natives = load_natives()
    print(f"natives in bin: {len(natives)}")
    earth = native_to_grid(natives[EARTH_SEED])

    ops = trace_mercator()
    stds = std_schedule(ops)
    print(f"trace: {len(ops)} ops "
          f"({sum(1 for o in ops if o[1] is not None)} stores)")

    # ---- validation against original captures
    all_seeds = np.arange(0x10000, dtype=np.uint32)
    grids = replay_all(ops, stds, all_seeds)
    ok = bad = 0
    bad_seeds = []
    for seed, native in natives.items():
        g = native_to_grid(native).reshape(-1)
        mine = grids[seed].astype(np.int16)
        if np.array_equal(g, mine):
            ok += 1
        else:
            bad += 1
            bad_seeds.append((seed, int((g != mine).sum())))
    print(f"validation: {ok} exact, {bad} mismatched")
    if bad_seeds:
        bad_seeds.sort(key=lambda t: -t[1])
        for s, n in bad_seeds[:8]:
            print(f"  seed 0x{s:04x}: {n}/1152 cells differ"
                  + ("   <-- EARTH (hand-drawn)" if s == EARTH_SEED else ""))

    # ---- search
    target = earth.reshape(-1).astype(np.int16)
    t_land = target >= 0
    g_land = grids >= 0
    agree = (g_land == t_land[None, :]).mean(axis=1)

    tc = target - target.mean()
    gc = grids - grids.mean(axis=1, keepdims=True)
    denom = np.sqrt((gc.astype(np.float64) ** 2).sum(axis=1)) * np.sqrt((tc.astype(np.float64) ** 2).sum())
    corr = (gc @ tc.astype(np.float64)) / np.where(denom == 0, 1, denom)

    score = agree + 0.25 * corr  # mask agreement first, height corr tiebreak
    order = np.argsort(-score)

    print(f"\nEarth land fraction: {(~t_land).mean():.3f} water / {t_land.mean():.3f} land")
    print(f"random-seed mask agreement: mean={agree.mean():.3f} max={agree.max():.3f}")
    print(f"\ntop seeds (mask agreement, height corr):")
    top = []
    for i in order[:12]:
        print(f"  seed 0x{i:04x} ({i:5d}): agree={agree[i]:.4f} corr={corr[i]:+.3f}")
        top.append(int(i))

    # how fractal-like is hand-drawn Earth vs its own seed?
    e = EARTH_SEED
    print(f"\nEarth's own seed 0x{e:04x} regenerated: "
          f"agree={agree[e]:.4f} corr={corr[e]:+.3f} "
          f"(rank {int(np.where(order == e)[0][0]) + 1} of 65536)")

    # ---- contact sheet: Earth + top candidates
    K = 8
    tiles = [to_rgb(earth)] + [to_rgb(grids[i].reshape(H, W)) for i in top[:11]]
    rows = []
    for r in range(3):
        row_imgs = [upscale(t, K) for t in tiles[r * 4:(r + 1) * 4]]
        while len(row_imgs) < 4:
            row_imgs.append(np.zeros_like(row_imgs[0]))
        sep = np.full((H * K, 4, 3), 255, dtype=np.uint8)
        out = row_imgs[0]
        for im in row_imgs[1:]:
            out = np.concatenate([out, sep, im], axis=1)
        rows.append(out)
    sepr = np.full((4, rows[0].shape[1], 3), 255, dtype=np.uint8)
    sheet = rows[0]
    for r in rows[1:]:
        sheet = np.concatenate([sheet, sepr, r], axis=0)
    # BMP writes bottom-up with our y=0-at-bottom grids; rows list built
    # top-left = Earth, so flip the assembled sheet for visual order
    sheet = sheet[::-1].copy()
    write_bmp(OUT_DIR / "earth_vs_top_seeds.bmp", sheet)
    print(f"\nwrote {OUT_DIR / 'earth_vs_top_seeds.bmp'}"
          f"  (top-left=hand-drawn Earth, then best seeds in reading order)")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
