# CrossPointer

Turn any photo into a printable cross-stitch pattern. Built for a 60+
audience: upload a photo, pick a size and color count with big friendly
buttons, and download a PDF with the symbol chart and DMC thread list.
Available in English and Spanish (site UI and the generated PDF both
translate; a toggle at the top remembers the choice and defaults to the
browser's language). Translation strings live in `public/app.js`
(`I18N`) and `crosspointer/render_pdf.py` (`_STRINGS`).

## How it works

The image is downscaled so one pixel = one stitch, then quantized to real
DMC floss colors: k-means clustering in CIELAB space, centroids snapped to
distinct DMC colors (CIEDE2000 nearest), plus a cleanup pass that merges
isolated single stitches. This approach won an evaluation against three
alternatives — see `eval/RESULTS.md`.

## Development

```bash
uv venv .venv && uv pip install -p .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m pytest              # tests
.venv/bin/uvicorn api.index:app --reload  # run app at http://127.0.0.1:8000
```

Rebuild the eval dataset and rerun the algorithm comparison:

```bash
.venv/bin/python eval/fetch_dataset.py
.venv/bin/python eval/run_eval.py
```

## Deployment

Deployed on Vercel: static frontend from `public/`, FastAPI backend as a
Python function in `api/index.py`. `vercel deploy` is all it takes.
