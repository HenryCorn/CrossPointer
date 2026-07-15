"""Metrics for scoring a generated pattern against the downscaled original."""

import numpy as np
from skimage.metrics import structural_similarity

from crosspointer.color import ciede2000, srgb_to_lab
from crosspointer.pattern import Pattern


def score(pattern: Pattern, reference_cells: np.ndarray) -> dict:
    """reference_cells: (H, W, 3) uint8 — the box-downscaled original image."""
    rendered = pattern.to_rgb()
    assert rendered.shape == reference_cells.shape

    de = ciede2000(
        srgb_to_lab(rendered.reshape(-1, 3)),
        srgb_to_lab(reference_cells.reshape(-1, 3)),
    )

    ssim = structural_similarity(
        reference_cells, rendered, channel_axis=2, data_range=255
    )

    return {
        "de_mean": float(de.mean()),
        "de_p95": float(np.percentile(de, 95)),
        "ssim": float(ssim),
        "colors": len(pattern.colors),
        "isolated_pct": 100 * isolated_ratio(pattern),
    }


def isolated_ratio(pattern: Pattern) -> float:
    """Fraction of stitches with no 4-neighbor of the same color (hard to stitch)."""
    g = pattern.grid
    h, w = g.shape
    padded = np.pad(g, 1, mode="constant", constant_values=-1)
    same = np.zeros((h, w), dtype=bool)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        same |= padded[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w] == g
    return float((~same).mean())
