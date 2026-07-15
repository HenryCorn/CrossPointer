import numpy as np
import pytest
from skimage.color import deltaE_ciede2000, rgb2lab

from crosspointer.color import ciede2000, srgb_to_lab


def test_srgb_to_lab_matches_skimage():
    rng = np.random.default_rng(42)
    rgb = rng.integers(0, 256, size=(100, 3), dtype=np.uint8)
    ours = srgb_to_lab(rgb)
    ref = rgb2lab(rgb / 255.0)
    # skimage uses slightly different sRGB matrix precision; 0.01 Lab units
    # is far below any perceptible difference.
    np.testing.assert_allclose(ours, ref, atol=0.01)


def test_ciede2000_matches_skimage():
    rng = np.random.default_rng(7)
    lab1 = srgb_to_lab(rng.integers(0, 256, size=(50, 3)))
    lab2 = srgb_to_lab(rng.integers(0, 256, size=(50, 3)))
    ours = ciede2000(lab1, lab2)
    ref = deltaE_ciede2000(lab1, lab2)
    np.testing.assert_allclose(ours, ref, atol=1e-6)


def test_ciede2000_identical_colors_is_zero():
    lab = srgb_to_lab([[120, 30, 210]])
    assert ciede2000(lab, lab)[0] == pytest.approx(0.0, abs=1e-12)
