"""Pattern model: a grid of stitches, each referencing a DMC color."""

from dataclasses import dataclass, field

import numpy as np

from crosspointer.palette import DmcColor


@dataclass
class Pattern:
    """grid[y, x] indexes into `colors` (the DMC colors used by this pattern)."""

    grid: np.ndarray  # (H, W) int
    colors: list[DmcColor]

    def __post_init__(self):
        self.grid = np.asarray(self.grid, dtype=np.int64)

    @property
    def height(self) -> int:
        return self.grid.shape[0]

    @property
    def width(self) -> int:
        return self.grid.shape[1]

    def stitch_counts(self) -> list[int]:
        """Number of stitches per color, aligned with `colors`."""
        counts = np.bincount(self.grid.ravel(), minlength=len(self.colors))
        return counts.tolist()

    def to_rgb(self) -> np.ndarray:
        """(H, W, 3) uint8 image, one pixel per stitch."""
        lut = np.array([c.rgb for c in self.colors], dtype=np.uint8)
        return lut[self.grid]

    def compact(self) -> "Pattern":
        """Drop colors with zero stitches and reindex the grid."""
        counts = np.bincount(self.grid.ravel(), minlength=len(self.colors))
        used = np.flatnonzero(counts)
        remap = np.full(len(self.colors), -1, dtype=np.int64)
        remap[used] = np.arange(len(used))
        return Pattern(grid=remap[self.grid], colors=[self.colors[i] for i in used])
