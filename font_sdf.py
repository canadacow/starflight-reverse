#!/usr/bin/env python3
"""
Generate a high-resolution signed-distance-field atlas for Starflight's FONT1 glyph set.
Inputs the phorfeir.ttf face and emits FONT1_sdf.png using the glyph order from the
classic Starflight font table so downstream code can keep the same UV layout.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt

# Glyph order must remain stable so existing UV lookups still work.
FONT_GLYPHS: Sequence[str] = [
    " ", "!", '"', "#", "$", "%", "&", "'", "[", "]", "*", "+", ",", "-", ".", "/",
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", ":", ";", "<", "=", ">", "?",
    "@", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O",
    "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z",
]

ROOT = Path(__file__).resolve().parent
TTF_PATH = ROOT / "phorfeir.ttf"
OUTPUT_PATH = ROOT / "FONT1_sdf.png"

GLYPH_SIZE: Tuple[int, int] = (192, 256)  # width, height in pixels per tile
FONT_SIZE = 192                            # font size in points
SDF_RADIUS_PIXELS = 64.0                   # max distance to encode in the SDF
GRID_COLUMNS = 12                          # atlas columns; rows computed automatically


def render_glyph(char: str, font: ImageFont.FreeTypeFont) -> np.ndarray:
    """Render a single glyph to a grayscale numpy array."""
    img = Image.new("L", GLYPH_SIZE, color=0)
    draw = ImageDraw.Draw(img)

    bbox = font.getbbox(char, anchor="lt")
    if bbox:
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
    else:
        w = h = 0

    offset_x = (GLYPH_SIZE[0] - w) // 2 - bbox[0] if bbox else (GLYPH_SIZE[0] // 2)
    offset_y = (GLYPH_SIZE[1] - h) // 2 - bbox[1] if bbox else (GLYPH_SIZE[1] // 2)
    draw.text((offset_x, offset_y), char, fill=255, font=font)

    return np.asarray(img, dtype=np.float32) / 255.0


def mask_to_sdf(mask: np.ndarray) -> np.ndarray:
    """Convert a 2D glyph mask into a normalized SDF tile."""
    inside = mask > 0.5
    outside = ~inside

    if inside.any():
        dist_inside = distance_transform_edt(inside)
    else:
        dist_inside = np.zeros_like(mask)

    if outside.any():
        dist_outside = distance_transform_edt(outside)
    else:
        dist_outside = np.zeros_like(mask)

    sdf = dist_outside - dist_inside
    normalized = np.clip((sdf / SDF_RADIUS_PIXELS) * 0.5 + 0.5, 0.0, 1.0)
    return (normalized * 255.0).astype(np.uint8)


def generate_tiles(font: ImageFont.FreeTypeFont) -> List[np.ndarray]:
    """Render all glyphs into SDF tiles."""
    tiles: List[np.ndarray] = []
    for glyph in FONT_GLYPHS:
        mask = render_glyph(glyph, font)
        tiles.append(mask_to_sdf(mask))
    return tiles


def pack_tiles(tiles: Sequence[np.ndarray]) -> Image.Image:
    """Pack SDF tiles into a single atlas image."""
    cols = GRID_COLUMNS
    rows = math.ceil(len(tiles) / cols)
    atlas_w = cols * GLYPH_SIZE[0]
    atlas_h = rows * GLYPH_SIZE[1]
    atlas = Image.new("L", (atlas_w, atlas_h), color=128)

    for idx, tile in enumerate(tiles):
        col = idx % cols
        row = idx // cols
        tile_img = Image.fromarray(tile, mode="L")
        atlas.paste(tile_img, (col * GLYPH_SIZE[0], row * GLYPH_SIZE[1]))

    return atlas


def main() -> None:
    if not TTF_PATH.exists():
        raise FileNotFoundError(f"Cannot locate font at {TTF_PATH}")

    font = ImageFont.truetype(str(TTF_PATH), FONT_SIZE)
    tiles = generate_tiles(font)
    atlas = pack_tiles(tiles)
    atlas.save(OUTPUT_PATH)
    print(f"Saved {OUTPUT_PATH} ({atlas.size[0]}x{atlas.size[1]} pixels)")


if __name__ == "__main__":
    main()

