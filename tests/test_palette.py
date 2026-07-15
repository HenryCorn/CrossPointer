import numpy as np

from crosspointer.color import srgb_to_lab
from crosspointer.palette import load_palette, nearest_dmc, palette_rgb, snap_to_distinct_dmc


def test_palette_loads_all_colors():
    palette = load_palette()
    assert len(palette) > 400
    assert all(len(c.rgb) == 3 for c in palette)
    codes = [c.code for c in palette]
    assert len(codes) == len(set(codes))


def test_nearest_dmc_exact_color_maps_to_itself():
    rgb = palette_rgb()
    lab = srgb_to_lab(rgb[:20])
    idx = nearest_dmc(lab)
    # An exact palette color must be its own nearest neighbor (distance 0).
    np.testing.assert_array_equal(idx, np.arange(20))


def test_snap_to_distinct_dmc_no_duplicates():
    # Two nearly identical colors must snap to two different DMC entries.
    lab = srgb_to_lab([[250, 250, 250], [251, 251, 251], [10, 10, 10], [11, 11, 11]])
    snapped = snap_to_distinct_dmc(lab)
    assert len(set(snapped.tolist())) == 4
