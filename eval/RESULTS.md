# Algorithm evaluation results

Dataset: 19 images (see `eval/images/`, `eval/ATTRIBUTION.md`).
Each pattern is rendered back to an image and compared with the
box-downscaled original. Lower ΔE (CIEDE2000) is better; higher SSIM is
better; `isolated%` is the share of stitches with no same-color
4-neighbor (lower = easier to stitch). Values are means over the dataset.

## Setting: medium-normal

| variant | ΔE mean | ΔE p95 | SSIM | colors | isolated% | sec/img |
|---|---|---|---|---|---|---|
| direct | 4.26 | 7.88 | 0.849 | 83.5 | 13.6 | 0.38 |
| kmeans | 4.51 | 8.24 | 0.840 | 25.5 | 9.4 | 0.12 |
| kmeans+clean | 5.16 | 10.33 | 0.792 | 23.8 | 0.7 | 0.13 |
| mediancut | 4.73 | 9.14 | 0.834 | 24.2 | 9.4 | 0.03 |
| mediancut+clean | 5.34 | 11.41 | 0.787 | 22.2 | 0.8 | 0.03 |
| dither | 5.96 | 12.30 | 0.658 | 27.4 | 31.7 | 0.55 |

## Setting: small-few

| variant | ΔE mean | ΔE p95 | SSIM | colors | isolated% | sec/img |
|---|---|---|---|---|---|---|
| direct | 4.25 | 7.80 | 0.874 | 69.3 | 17.3 | 0.13 |
| kmeans | 4.92 | 8.91 | 0.849 | 14.3 | 8.4 | 0.02 |
| kmeans+clean | 5.55 | 10.95 | 0.797 | 13.1 | 0.8 | 0.02 |
| mediancut | 5.16 | 9.94 | 0.840 | 13.9 | 8.8 | 0.01 |
| mediancut+clean | 5.76 | 12.07 | 0.793 | 12.8 | 0.8 | 0.01 |
| dither | 6.63 | 14.48 | 0.696 | 14.3 | 26.6 | 0.18 |
## Conclusion (2026-07-15)

**Chosen default: `kmeans` + `merge_isolated` cleanup** (`kmeans+clean`).

- `direct` has the best fidelity but ignores the color budget (~84 colors on
  average) — unusable as a real shopping list of floss.
- `kmeans` beats `mediancut` on ΔE and SSIM at every setting.
- The cleanup pass cuts isolated stitches from ~9% to <1% for a small
  fidelity cost — a good trade for the target audience.
- `dither` is confirmed worst on both fidelity (ΔE 5.96/6.63) and
  stitchability (~30% isolated stitches); rejected.
- ML approaches (style transfer / segmentation) were rejected without
  implementation: no training data, heavy dependencies incompatible with
  free serverless hosting, non-deterministic output.

Visual side-by-side previews for every image are in `eval/out/`
(order: original, direct, kmeans, kmeans+clean, mediancut, mediancut+clean, dither).
