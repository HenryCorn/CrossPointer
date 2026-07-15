"""Compare pattern-generation algorithm variants over the eval dataset.

For each (image x variant x setting): generate a pattern, render it back to
an image (one flat square per stitch), and score it against the
box-downscaled original. Writes eval/RESULTS.md and side-by-side previews
to eval/out/.

Run: python eval/run_eval.py [--quick]
"""

import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from crosspointer.quantize import _ALGO_FUNCS, downscale, merge_isolated  # noqa: E402
from metrics import score  # noqa: E402

EVAL_DIR = Path(__file__).parent
OUT_DIR = EVAL_DIR / "out"

# (label, algorithm, clean)
VARIANTS = [
    ("direct", "direct", False),
    ("kmeans", "kmeans", False),
    ("kmeans+clean", "kmeans", True),
    ("mediancut", "mediancut", False),
    ("mediancut+clean", "mediancut", True),
    ("dither", "dither", False),
]

# (label, max_stitches, max_colors) — mirrors the app's Medium/Normal and Small/Few
SETTINGS = [
    ("medium-normal", 100, 30),
    ("small-few", 60, 15),
]


def run_variant(cells, algorithm, clean, seed=0):
    t0 = time.perf_counter()
    pattern = _ALGO_FUNCS[algorithm](cells, max_colors_for_run, seed=seed)
    if clean:
        pattern = merge_isolated(pattern)
    elapsed = time.perf_counter() - t0
    return pattern, elapsed


def main():
    quick = "--quick" in sys.argv
    images = sorted((EVAL_DIR / "images").glob("*.png"))
    if quick:
        images = images[:4]
    OUT_DIR.mkdir(exist_ok=True)

    # results[setting][variant] = list of per-image metric dicts
    results = {s[0]: {v[0]: [] for v in VARIANTS} for s in SETTINGS}

    global max_colors_for_run
    for setting_label, max_stitches, max_colors in SETTINGS:
        max_colors_for_run = max_colors
        for img_path in images:
            image = Image.open(img_path)
            cells = downscale(image, max_stitches)
            previews = [cells]
            for variant_label, algorithm, clean in VARIANTS:
                pattern, elapsed = run_variant(cells, algorithm, clean)
                m = score(pattern, cells)
                m["seconds"] = elapsed
                results[setting_label][variant_label].append(m)
                previews.append(pattern.to_rgb())
            # side-by-side preview strip: original + each variant, upscaled 4x
            strip = np.concatenate(previews, axis=1)
            Image.fromarray(strip).resize(
                (strip.shape[1] * 4, strip.shape[0] * 4), Image.Resampling.NEAREST
            ).save(OUT_DIR / f"{setting_label}_{img_path.stem}.png")
            print(f"{setting_label:14} {img_path.stem}")

    write_report(results, len(images))


def write_report(results, n_images):
    lines = [
        "# Algorithm evaluation results",
        "",
        f"Dataset: {n_images} images (see `eval/images/`, `eval/ATTRIBUTION.md`).",
        "Each pattern is rendered back to an image and compared with the",
        "box-downscaled original. Lower ΔE (CIEDE2000) is better; higher SSIM is",
        "better; `isolated%` is the share of stitches with no same-color",
        "4-neighbor (lower = easier to stitch). Values are means over the dataset.",
        "",
    ]
    for setting_label, per_variant in results.items():
        lines += [f"## Setting: {setting_label}", ""]
        lines.append("| variant | ΔE mean | ΔE p95 | SSIM | colors | isolated% | sec/img |")
        lines.append("|---|---|---|---|---|---|---|")
        for variant_label, ms in per_variant.items():
            agg = {k: np.mean([m[k] for m in ms]) for k in ms[0]}
            lines.append(
                f"| {variant_label} | {agg['de_mean']:.2f} | {agg['de_p95']:.2f} "
                f"| {agg['ssim']:.3f} | {agg['colors']:.1f} | {agg['isolated_pct']:.1f} "
                f"| {agg['seconds']:.2f} |"
            )
        lines.append("")
    report = "\n".join(lines)
    (EVAL_DIR / "RESULTS.md").write_text(report)
    print("\n" + report)


if __name__ == "__main__":
    main()
