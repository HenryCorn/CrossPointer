"""Image -> cross-stitch pattern conversion algorithms.

All algorithms share the same contract: take an RGB image, a target stitch
count for the longest side, and a color budget; return a Pattern whose colors
are real DMC floss colors.
"""

import numpy as np
from PIL import Image

from crosspointer.color import ciede2000, srgb_to_lab
from crosspointer.palette import load_palette, nearest_dmc, palette_lab, snap_to_distinct_dmc
from crosspointer.pattern import Pattern

ALGORITHMS = ("direct", "kmeans", "mediancut", "dither")


def downscale(image: Image.Image, max_stitches: int) -> np.ndarray:
    """Resize so the longest side is `max_stitches`. Returns (H, W, 3) uint8."""
    img = image.convert("RGB")
    w, h = img.size
    scale = max_stitches / max(w, h)
    new_w = max(1, round(w * scale))
    new_h = max(1, round(h * scale))
    return np.asarray(img.resize((new_w, new_h), Image.Resampling.BOX))


def _kmeans_lab(pixels_lab: np.ndarray, k: int, seed: int = 0, iters: int = 30) -> np.ndarray:
    """Plain k-means in Lab space with k-means++ init. Returns (k, 3) centroids."""
    rng = np.random.default_rng(seed)
    n = len(pixels_lab)
    k = min(k, n)

    # k-means++ init
    centroids = np.empty((k, 3))
    centroids[0] = pixels_lab[rng.integers(n)]
    d2 = np.sum((pixels_lab - centroids[0]) ** 2, axis=1)
    for i in range(1, k):
        probs = d2 / d2.sum() if d2.sum() > 0 else np.full(n, 1 / n)
        centroids[i] = pixels_lab[rng.choice(n, p=probs)]
        d2 = np.minimum(d2, np.sum((pixels_lab - centroids[i]) ** 2, axis=1))

    labels = np.zeros(n, dtype=np.int64)
    for _ in range(iters):
        dists = np.sum((pixels_lab[:, None, :] - centroids[None, :, :]) ** 2, axis=2)
        new_labels = np.argmin(dists, axis=1)
        if np.array_equal(new_labels, labels) and _ > 0:
            break
        labels = new_labels
        for i in range(k):
            members = pixels_lab[labels == i]
            if len(members):
                centroids[i] = members.mean(axis=0)
            else:  # dead cluster: respawn at the worst-fit pixel
                centroids[i] = pixels_lab[np.argmax(np.min(dists, axis=1))]
    return centroids


def _assign_to_subpalette(pixels_lab: np.ndarray, dmc_indices: np.ndarray) -> np.ndarray:
    """Map each Lab pixel to the nearest color among the given DMC indices.

    Returns positions into `dmc_indices` (not global palette indices).
    """
    sub_lab = palette_lab()[dmc_indices]
    dists = ciede2000(pixels_lab[:, None, :], sub_lab[None, :, :])
    return np.argmin(dists, axis=1)


def _select_dmc_subpalette(pixels_lab: np.ndarray, max_colors: int, seed: int = 0) -> np.ndarray:
    """Pick up to max_colors distinct DMC indices that best cover the pixels."""
    centroids = _kmeans_lab(pixels_lab, max_colors, seed=seed)
    return snap_to_distinct_dmc(centroids)


def _build_pattern(shape: tuple[int, int], dmc_indices: np.ndarray, flat_positions: np.ndarray) -> Pattern:
    palette = load_palette()
    colors = [palette[i] for i in dmc_indices]
    grid = flat_positions.reshape(shape)
    return Pattern(grid=grid, colors=colors).compact()


def direct_nearest(cells: np.ndarray, max_colors: int, seed: int = 0) -> Pattern:
    """Baseline: every cell -> its nearest DMC color. Ignores the color budget."""
    h, w, _ = cells.shape
    lab = srgb_to_lab(cells.reshape(-1, 3))
    global_idx = nearest_dmc(lab)
    used, positions = np.unique(global_idx, return_inverse=True)
    return _build_pattern((h, w), used, positions)


def kmeans_dmc(cells: np.ndarray, max_colors: int, seed: int = 0) -> Pattern:
    """K-means in Lab -> snap centroids to distinct DMC -> reassign cells."""
    h, w, _ = cells.shape
    lab = srgb_to_lab(cells.reshape(-1, 3))
    sub = _select_dmc_subpalette(lab, max_colors, seed=seed)
    positions = _assign_to_subpalette(lab, sub)
    return _build_pattern((h, w), sub, positions)


def mediancut_dmc(cells: np.ndarray, max_colors: int, seed: int = 0) -> Pattern:
    """Pillow median-cut quantization -> snap palette to distinct DMC -> reassign."""
    h, w, _ = cells.shape
    img = Image.fromarray(cells)
    quant = img.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(quant.getpalette()).reshape(-1, 3)
    used_entries = np.unique(np.asarray(quant))
    centroids_lab = srgb_to_lab(pal[used_entries])
    sub = snap_to_distinct_dmc(centroids_lab)
    lab = srgb_to_lab(cells.reshape(-1, 3))
    positions = _assign_to_subpalette(lab, sub)
    return _build_pattern((h, w), sub, positions)


def dither_dmc(cells: np.ndarray, max_colors: int, seed: int = 0) -> Pattern:
    """Floyd-Steinberg dithering constrained to a k-means-selected DMC palette."""
    h, w, _ = cells.shape
    lab = srgb_to_lab(cells.reshape(-1, 3))
    sub = _select_dmc_subpalette(lab, max_colors, seed=seed)
    sub_rgb = np.array([load_palette()[i].rgb for i in sub], dtype=np.float64)
    sub_lab = palette_lab()[sub]

    work = cells.astype(np.float64).copy()
    positions = np.zeros((h, w), dtype=np.int64)
    for y in range(h):
        for x in range(w):
            old = np.clip(work[y, x], 0, 255)
            pos = int(np.argmin(ciede2000(srgb_to_lab(old), sub_lab)))
            positions[y, x] = pos
            err = old - sub_rgb[pos]
            if x + 1 < w:
                work[y, x + 1] += err * 7 / 16
            if y + 1 < h:
                if x > 0:
                    work[y + 1, x - 1] += err * 3 / 16
                work[y + 1, x] += err * 5 / 16
                if x + 1 < w:
                    work[y + 1, x + 1] += err * 1 / 16
    return _build_pattern((h, w), sub, positions.ravel())


def merge_isolated(pattern: Pattern) -> Pattern:
    """Replace stitches with no same-color 4-neighbor by the most common color
    among their 8 neighbors. Improves stitchability at small fidelity cost.
    """
    g = pattern.grid.copy()
    h, w = g.shape
    if h < 2 or w < 2:
        return pattern

    padded = np.pad(g, 1, mode="edge")
    same4 = np.zeros((h, w), dtype=bool)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        same4 |= padded[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w] == g
    isolated = ~same4

    ys, xs = np.nonzero(isolated)
    for y, x in zip(ys, xs):
        neigh = padded[y : y + 3, x : x + 3].ravel()
        neigh = np.delete(neigh, 4)  # drop the center cell
        vals, counts = np.unique(neigh, return_counts=True)
        g[y, x] = vals[np.argmax(counts)]
    return Pattern(grid=g, colors=pattern.colors).compact()


_ALGO_FUNCS = {
    "direct": direct_nearest,
    "kmeans": kmeans_dmc,
    "mediancut": mediancut_dmc,
    "dither": dither_dmc,
}


def generate_pattern(
    image: Image.Image,
    max_stitches: int = 100,
    max_colors: int = 30,
    algorithm: str = "kmeans",
    clean: bool = True,
    seed: int = 0,
) -> Pattern:
    """Full pipeline: downscale -> quantize to DMC colors -> optional cleanup."""
    if algorithm not in _ALGO_FUNCS:
        raise ValueError(f"unknown algorithm {algorithm!r}, expected one of {ALGORITHMS}")
    cells = downscale(image, max_stitches)
    pattern = _ALGO_FUNCS[algorithm](cells, max_colors, seed=seed)
    if clean and algorithm != "dither":  # cleanup would undo dithering on purpose
        pattern = merge_isolated(pattern)
    return pattern
