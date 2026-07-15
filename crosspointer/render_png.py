"""Render a Pattern to a PNG color chart with grid lines."""

import io

import numpy as np
from PIL import Image

from crosspointer.pattern import Pattern

CELL = 10  # px per stitch
GRID = (150, 150, 150)
GRID_BOLD = (60, 60, 60)


def render_png(pattern: Pattern) -> bytes:
    """Color chart: one CELL x CELL square per stitch, thin grid lines every
    stitch, bold lines every 10 stitches and on the border."""
    h, w = pattern.height, pattern.width
    img = np.repeat(np.repeat(pattern.to_rgb(), CELL, axis=0), CELL, axis=1)

    for x in range(w + 1):
        px = min(x * CELL, img.shape[1] - 1)
        color, thick = (GRID_BOLD, 2) if x % 10 == 0 or x == w else (GRID, 1)
        img[:, max(px - thick + 1, 0) : px + 1] = color
    for y in range(h + 1):
        py = min(y * CELL, img.shape[0] - 1)
        color, thick = (GRID_BOLD, 2) if y % 10 == 0 or y == h else (GRID, 1)
        img[max(py - thick + 1, 0) : py + 1, :] = color

    buf = io.BytesIO()
    Image.fromarray(img).save(buf, format="PNG")
    return buf.getvalue()


def render_preview(pattern: Pattern, max_px: int = 800) -> bytes:
    """Small gridless preview for showing on screen."""
    scale = max(1, max_px // max(pattern.width, pattern.height))
    rgb = pattern.to_rgb()
    img = Image.fromarray(rgb).resize(
        (pattern.width * scale, pattern.height * scale), Image.Resampling.NEAREST
    )
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
