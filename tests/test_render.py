import io

import numpy as np
import pytest
from PIL import Image

from crosspointer.palette import load_palette
from crosspointer.pattern import Pattern
from crosspointer.quantize import generate_pattern
from crosspointer.render_pdf import _STRINGS, SYMBOLS, render_pdf
from crosspointer.render_png import CELL, render_png, render_preview


@pytest.fixture(scope="module")
def pattern():
    rng = np.random.default_rng(1)
    img = Image.fromarray(rng.integers(0, 256, size=(90, 120, 3), dtype=np.uint8))
    return generate_pattern(img, max_stitches=80, max_colors=20)


def test_render_png_dimensions(pattern):
    png = render_png(pattern)
    img = Image.open(io.BytesIO(png))
    assert img.size == (pattern.width * CELL, pattern.height * CELL)


def test_render_preview_is_png(pattern):
    data = render_preview(pattern)
    assert data[:8] == b"\x89PNG\r\n\x1a\n"


def test_render_pdf_valid(pattern):
    pdf = render_pdf(pattern, title="Test pattern")
    assert pdf[:5] == b"%PDF-"
    assert len(pdf) > 5000


@pytest.mark.parametrize("lang", ["en", "es"])
def test_render_pdf_valid_per_language(pattern, lang):
    pdf = render_pdf(pattern, lang=lang)
    assert pdf[:5] == b"%PDF-"
    assert len(pdf) > 5000


def test_render_pdf_unknown_lang_falls_back_to_english(pattern):
    pdf = render_pdf(pattern, lang="fr")
    assert pdf[:5] == b"%PDF-"


def test_pdf_strings_keys_match_across_languages():
    assert set(_STRINGS["en"]) == set(_STRINGS["es"])
    for lang, strings in _STRINGS.items():
        assert strings["default_title"], lang


def test_render_pdf_rejects_too_many_colors():
    palette = load_palette()
    n = len(SYMBOLS) + 1
    grid = np.arange(n).reshape(1, -1)
    too_many = Pattern(grid=grid, colors=list(palette[:n]))
    with pytest.raises(ValueError):
        render_pdf(too_many)


def test_symbols_are_distinct_and_latin1():
    assert len(SYMBOLS) == len(set(SYMBOLS))
    assert len(SYMBOLS) >= 60
    for s in SYMBOLS:
        s.encode("latin-1")
