# Measuring brightness gradients in MAHLI close-ups

## Question and sampling

How sensitive is the fraction of high-gradient pixels to a change in the threshold? The unit of comparison is one photograph. Each pixel contributes to a descriptive count, and neighboring pixels share overlapping windows. Treating those pixels as independent replicates would overstate the evidence.

The [catalog](data/catalog.json) identifies the two source JPEGs and their fields of view. Each run verifies both file digests before analyzing the corresponding image. Pillow decodes each full frame to RGB at native resolution. The pipeline applies no resizing, denoising, contrast stretching or per-image normalization.

| Image | Source dimensions | Valid interior | Pixels measured |
| --- | ---: | ---: | ---: |
| PIA20171 | 1280 × 941 | 1278 × 939 | 1,200,042 |
| PIA20170 | 1280 × 956 | 1278 × 954 | 1,219,212 |

## Calculation

1. Convert each RGB triplet to grayscale with the same integer operation as the [interactive demo](https://luanalmeidabarbosa.com/#mars). The weights sum to 256. This is a brightness proxy in the decoded image, with no radiometric calibration.

   `Y = floor((77 R + 150 G + 29 B) / 256)`

2. Correlate each complete 3 × 3 neighborhood with the two Sobel kernels below. Use signed 32-bit arithmetic for differences and squares. The vertical coordinate increases down the image.

   ```text
   Kx = [ [-1, 0, 1], [-2, 0, 2], [-1, 0, 1] ]
   Ky = [ [-1,-2,-1], [ 0, 0, 0], [ 1, 2, 1] ]
   ```

3. Compute the Euclidean magnitude `M = sqrt(Gx² + Gy²)` in double precision. Discard the outermost row and column on each side from all statistics. No padding is used.
4. For each threshold `T` in 32, 64 and 128, report `100 × count(M ≥ T) / ((width − 2) × (height − 2))`. These three doubling thresholds show sensitivity to the cutoff. There are no labeled boundaries from which to estimate an optimal threshold.
5. For display only, round to the nearest integer, clamp to the range 0–255 and copy the value to all three color channels. Preserve the original one-pixel rim to match the website. Browser JPEG decoding and color conversion can introduce small differences. The reference values come from the pinned Python environment.

## Reading the output

The [CSV](results/metrics.csv) reports dimensions, valid pixel counts, raw mean, median, 90th percentile, counts and percentages for each threshold. The final column measures the fraction strictly above 255 before clipping. A value of 255 itself is representable. For example, the High Dune image has 940,347 of 1,200,042 interior pixels at or above 64.

The output is a continuous edge-strength map. Strong responses can trace shadows, cracks, highlights or grain boundaries. No pixels are classified by mineral, terrain class or biological suitability. The reported percentages describe these two frames only.

## What to test next

Use more MAHLI scenes with matched spatial sampling and illumination. Annotate individual grain contours on a held-out subset, split by site, and compare the detector against those contours with a declared spatial tolerance. Keep all images from one location in the same split.
