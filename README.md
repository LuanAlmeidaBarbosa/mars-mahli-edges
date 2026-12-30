# Martian sand under a Sobel filter

**How much does the choice of threshold change what we see?** I compared two close-ups taken by the Mars Hand Lens Imager (MAHLI) on NASA’s Curiosity rover. At a Sobel magnitude of 64, the two images differ by just 0.04 percentage points in the fraction of pixels above or at the threshold. At 128, the gap grows to 3.19 points.

[Try the interactive demo](https://luanalmeidabarbosa.com/#mars) · [Read the method](METHODS.md) · [View the measurements](results/metrics.csv) · [Run the code](analyze.py)

| Scene | Original MAHLI image | Sobel magnitude, 8-bit display |
| --- | --- | --- |
| **High Dune**<br>Sol 1184<br>36 × 27 mm | ![Coarse sand at High Dune](data/PIA20171.jpg) | ![A dense network of contours across the dune](results/PIA20171-sobel.png) |
| **Wheel-disturbed sand**<br>Sol 1182<br>33 × 25 mm | ![Sand exposed by a rover wheel](data/PIA20170.jpg) | ![Strong responses in bright granular patches separated by darker bands](results/PIA20170-sobel.png) |

Original images courtesy of **NASA/JPL-Caltech/MSSS**. I generated the right column from the original JPEGs with [analyze.py](analyze.py). Open an image at full resolution to inspect the texture. The two fields of view have different physical scales.

## Results

I measured the percentage of interior pixels whose raw gradient magnitude reached each threshold. The thresholds are illustrative, in unnormalized Sobel units.

| Scene | Median magnitude | ≥ 32 | ≥ 64 | ≥ 128 | > 255 |
| --- | ---: | ---: | ---: | ---: | ---: |
| High Dune | 135.57 | 91.74% | 78.36% | 52.70% | 19.35% |
| Wheel-disturbed sand | 150.57 | 92.48% | 78.40% | 55.89% | 28.65% |

The wheel scene has the higher median and a larger share of strong gradients. The last column explains why measuring from the displayed PNG would lose information. In the wheel scene, 28.65% of interior pixels exceed the maximum display value and render as white.

Lighting, shadows, camera scale and focus processing all affect these measurements. Two separate locations cannot isolate the effect of the wheel. Estimating grain sizes would require calibrated images, grain annotations and a segmentation method validated against those annotations.

## Reproduce the experiment

Use Python 3.9–3.12. The reference run used Python 3.9.6. Both inputs are included, so only the initial dependency installation needs network access.

```bash
git clone https://github.com/LuanAlmeidaBarbosa/mars-mahli-edges.git
cd mars-mahli-edges
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python analyze.py --output reproduced
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell. The last command writes two PNGs and a CSV to `reproduced/`. Running `python analyze.py` without arguments regenerates the tracked [results](results/).

The tests check the filter against explicit 3 × 3 kernels, verify synthetic patterns, and reproduce the published CSV and decoded PNG pixels in a temporary directory.

## Sources

- [PIA20171 · High Dune surface](https://science.nasa.gov/resource/surface-close-up-of-a-martian-sand-dune/) — December 5, 2015.
- [PIA20170 · Sand disturbed by a rover wheel](https://science.nasa.gov/resource/martian-sand-disturbed-by-rover-wheel/) — December 3, 2015. NASA describes this image as a focus merge.

The [input catalog](data/catalog.json) records the sources, image URLs, credits, dimensions of the photographed areas and SHA-256 checksums. This independent project uses NASA imagery and carries no NASA endorsement.

**Luan Almeida Barbosa** · [Portfolio](https://luanalmeidabarbosa.com/) · [Interactive demo in Portuguese](https://luanalmeidabarbosa.com/pt/#mars)
