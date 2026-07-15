import base64
import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from api.index import app

client = TestClient(app)


def _photo_bytes(fmt="PNG"):
    rng = np.random.default_rng(5)
    arr = rng.integers(0, 256, size=(120, 160, 3), dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format=fmt)
    return buf.getvalue()


def test_health():
    assert client.get("/api/health").json() == {"ok": True}


def test_generate_returns_pdf_png_and_stats():
    resp = client.post(
        "/api/generate",
        files={"image": ("photo.png", _photo_bytes(), "image/png")},
        data={"size": "small", "colors": "few"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert base64.b64decode(body["pdf_base64"])[:5] == b"%PDF-"
    assert base64.b64decode(body["png_base64"])[:8] == b"\x89PNG\r\n\x1a\n"
    assert base64.b64decode(body["preview_base64"])[:8] == b"\x89PNG\r\n\x1a\n"
    stats = body["stats"]
    assert max(stats["width"], stats["height"]) == 60
    assert stats["colors"] <= 15


def test_generate_rejects_bad_size():
    resp = client.post(
        "/api/generate",
        files={"image": ("photo.png", _photo_bytes(), "image/png")},
        data={"size": "enormous", "colors": "few"},
    )
    assert resp.status_code == 422
    assert resp.json()["detail"] == {"error": "invalid_size"}


def test_generate_rejects_non_image():
    resp = client.post(
        "/api/generate",
        files={"image": ("notes.txt", b"hello world", "text/plain")},
        data={"size": "small", "colors": "few"},
    )
    assert resp.status_code == 415
    assert resp.json()["detail"] == {"error": "not_an_image"}


@pytest.mark.parametrize("fmt", ["JPEG", "PNG"])
def test_generate_accepts_jpeg_and_png(fmt):
    resp = client.post(
        "/api/generate",
        files={"image": (f"p.{fmt.lower()}", _photo_bytes(fmt), f"image/{fmt.lower()}")},
        data={"size": "small", "colors": "few"},
    )
    assert resp.status_code == 200


def test_generate_spanish_pdf():
    resp = client.post(
        "/api/generate",
        files={"image": ("photo.png", _photo_bytes(), "image/png")},
        data={"size": "small", "colors": "few", "lang": "es"},
    )
    assert resp.status_code == 200
    pdf = base64.b64decode(resp.json()["pdf_base64"])
    assert pdf[:5] == b"%PDF-"


def test_generate_unknown_lang_falls_back_to_english():
    resp = client.post(
        "/api/generate",
        files={"image": ("photo.png", _photo_bytes(), "image/png")},
        data={"size": "small", "colors": "few", "lang": "fr"},
    )
    assert resp.status_code == 200
