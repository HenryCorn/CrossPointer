import numpy as np
import pytest
from PIL import Image

from crosspointer.quantize import ALGORITHMS, downscale, generate_pattern, merge_isolated
from crosspointer.pattern import Pattern
from crosspointer.palette import load_palette


@pytest.fixture(scope="module")
def photo():
    """Synthetic photo-like image: smooth gradients plus shapes."""
    rng = np.random.default_rng(3)
    h, w = 240, 320
    yy, xx = np.mgrid[0:h, 0:w]
    img = np.stack(
        [
            (xx / w * 255),
            (yy / h * 255),
            ((xx + yy) / (w + h) * 255),
        ],
        axis=-1,
    )
    img[60:120, 80:200] = [200, 40, 40]
    img[140:200, 120:260] = [40, 120, 220]
    img += rng.normal(0, 6, img.shape)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def test_downscale_longest_side(photo):
    cells = downscale(photo, 100)
    assert max(cells.shape[:2]) == 100
    assert cells.shape[2] == 3


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_generate_pattern_respects_color_budget(photo, algorithm):
    pattern = generate_pattern(photo, max_stitches=60, max_colors=12, algorithm=algorithm)
    assert max(pattern.grid.shape) == 60
    if algorithm != "direct":  # direct is the unbounded baseline
        assert len(pattern.colors) <= 12
    # every color must be a real DMC color and actually used
    dmc_rgbs = {c.rgb for c in load_palette()}
    assert all(c.rgb in dmc_rgbs for c in pattern.colors)
    assert min(pattern.stitch_counts()) > 0


def test_generate_pattern_is_deterministic(photo):
    p1 = generate_pattern(photo, max_stitches=50, max_colors=10, algorithm="kmeans")
    p2 = generate_pattern(photo, max_stitches=50, max_colors=10, algorithm="kmeans")
    np.testing.assert_array_equal(p1.grid, p2.grid)
    assert [c.code for c in p1.colors] == [c.code for c in p2.colors]


def test_merge_isolated_removes_lone_stitches():
    palette = load_palette()
    grid = np.zeros((5, 5), dtype=np.int64)
    grid[2, 2] = 1  # lone stitch surrounded by color 0
    pattern = Pattern(grid=grid, colors=[palette[0], palette[1]])
    cleaned = merge_isolated(pattern)
    assert len(cleaned.colors) == 1
    assert (cleaned.grid == 0).all()


def test_pattern_compact_and_counts():
    palette = load_palette()
    grid = np.array([[0, 0], [2, 2]])
    pattern = Pattern(grid=grid, colors=[palette[0], palette[1], palette[2]]).compact()
    assert len(pattern.colors) == 2
    assert pattern.stitch_counts() == [2, 2]
