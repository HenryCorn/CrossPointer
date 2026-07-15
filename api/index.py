"""CrossPointer API — converts an uploaded image to a cross-stitch pattern.

Deployed as a Vercel Python function; also runnable locally:
    uvicorn api.index:app --reload
"""

import base64
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps, UnidentifiedImageError

from crosspointer.quantize import generate_pattern
from crosspointer.render_pdf import AIDA_14_STITCHES_PER_CM, render_pdf
from crosspointer.render_png import render_png, render_preview

MAX_UPLOAD_BYTES = 8 * 1024 * 1024

SIZES = {"small": 60, "medium": 100, "large": 150}
COLOR_COUNTS = {"few": 15, "normal": 30, "many": 50}
LANGUAGES = {"en", "es"}

app = FastAPI(title="CrossPointer")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"ok": True}


@app.post("/api/generate")
async def generate(
    image: UploadFile = File(...),
    size: str = Form("medium"),
    colors: str = Form("normal"),
    lang: str = Form("en"),
):
    # Error responses use a machine-readable `error` code (not free text) so
    # the frontend can show it in whichever language the user picked.
    if size not in SIZES:
        raise HTTPException(422, {"error": "invalid_size"})
    if colors not in COLOR_COUNTS:
        raise HTTPException(422, {"error": "invalid_colors"})
    if lang not in LANGUAGES:
        lang = "en"

    data = await image.read()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, {"error": "file_too_large"})
    try:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img)  # phone photos carry rotation in EXIF
        img = img.convert("RGB")
    except UnidentifiedImageError:
        raise HTTPException(415, {"error": "not_an_image"})

    pattern = generate_pattern(img, max_stitches=SIZES[size], max_colors=COLOR_COUNTS[colors])

    pdf = render_pdf(pattern, lang=lang)
    chart_png = render_png(pattern)
    preview = render_preview(pattern, max_px=600)

    return {
        "pdf_base64": base64.b64encode(pdf).decode(),
        "png_base64": base64.b64encode(chart_png).decode(),
        "preview_base64": base64.b64encode(preview).decode(),
        "stats": {
            "width": pattern.width,
            "height": pattern.height,
            "colors": len(pattern.colors),
            "width_cm": round(pattern.width / AIDA_14_STITCHES_PER_CM, 1),
            "height_cm": round(pattern.height / AIDA_14_STITCHES_PER_CM, 1),
        },
    }


# Local development convenience: serve the frontend too. On Vercel the CDN
# serves public/ directly and this mount is never reached.
_public = Path(__file__).resolve().parent.parent / "public"
if _public.is_dir():
    app.mount("/", StaticFiles(directory=_public, html=True), name="static")
