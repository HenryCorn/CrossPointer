"""DMC floss palette: loading and nearest-color lookup."""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from crosspointer.color import ciede2000, srgb_to_lab

_DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "dmc_colors.json"


@dataclass(frozen=True)
class DmcColor:
    code: str
    name: str
    rgb: tuple[int, int, int]


@lru_cache(maxsize=1)
def load_palette() -> tuple[DmcColor, ...]:
    with open(_DATA_FILE) as f:
        raw = json.load(f)
    return tuple(DmcColor(c["code"], c["name"], tuple(c["rgb"])) for c in raw)


@lru_cache(maxsize=1)
def palette_rgb() -> np.ndarray:
    """(P, 3) uint8 array of all DMC colors."""
    return np.array([c.rgb for c in load_palette()], dtype=np.uint8)


@lru_cache(maxsize=1)
def palette_lab() -> np.ndarray:
    """(P, 3) Lab array of all DMC colors."""
    return srgb_to_lab(palette_rgb())


def nearest_dmc(lab_colors: np.ndarray, k: int = 1) -> np.ndarray:
    """Indices of the k nearest DMC colors (CIEDE2000) for each Lab color.

    lab_colors: (N, 3). Returns (N,) if k == 1, else (N, k) sorted by distance.
    """
    lab_colors = np.atleast_2d(lab_colors)
    dists = ciede2000(lab_colors[:, None, :], palette_lab()[None, :, :])  # (N, P)
    if k == 1:
        return np.argmin(dists, axis=1)
    return np.argsort(dists, axis=1)[:, :k]


def snap_to_distinct_dmc(lab_centroids: np.ndarray) -> np.ndarray:
    """Snap each Lab centroid to its nearest DMC color, guaranteeing distinct
    palette indices: when two centroids claim the same DMC color, the closer
    one wins and the other takes its next-nearest unclaimed color.
    """
    lab_centroids = np.atleast_2d(lab_centroids)
    n = len(lab_centroids)
    ranked = nearest_dmc(lab_centroids, k=min(n + 1, len(load_palette())))
    dists = ciede2000(lab_centroids[:, None, :], palette_lab()[None, :, :])

    result = np.full(n, -1, dtype=np.int64)
    taken: set[int] = set()
    # Assign in order of best-match distance so closer centroids win ties.
    order = np.argsort(dists[np.arange(n), ranked[:, 0]])
    for i in order:
        for cand in ranked[i]:
            if int(cand) not in taken:
                result[i] = cand
                taken.add(int(cand))
                break
        else:  # palette exhausted of pre-ranked candidates; brute force
            remaining = [p for p in range(len(load_palette())) if p not in taken]
            best = remaining[int(np.argmin(dists[i, remaining]))]
            result[i] = best
            taken.add(best)
    return result
