"""Measure Sobel responses in two Curiosity MAHLI images, offline."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
THRESHOLDS = (32, 64, 128)


def luminance(rgb):
    """Use the portfolio's integer grayscale conversion on decoded RGB bytes."""
    if rgb.dtype != np.uint8 or rgb.ndim != 3 or rgb.shape[2] != 3:
        raise ValueError("Expected an H x W x 3 uint8 image")
    r, g, b = rgb.astype(np.int32).transpose(2, 0, 1)
    return (77 * r + 150 * g + 29 * b) >> 8


def sobel(gray):
    """Return the raw magnitude where the entire 3 x 3 window fits."""
    if gray.ndim != 2 or min(gray.shape) < 3:
        raise ValueError("Expected a grayscale image of at least 3 x 3 pixels")
    # Signed arithmetic is essential for steps from light to dark.
    a = gray.astype(np.int32, copy=False)
    left, right = a[:, :-2], a[:, 2:]
    top, bottom = a[:-2], a[2:]
    dx = right - left
    dy = bottom - top
    gx = dx[:-2] + 2 * dx[1:-1] + dx[2:]
    gy = dy[:, :-2] + 2 * dy[:, 1:-1] + dy[:, 2:]
    return np.sqrt((gx * gx + gy * gy).astype(np.float64))


def render(rgb, magnitude):
    """Match the browser's clamped byte output and original one-pixel rim."""
    output = rgb.copy()
    display = np.rint(magnitude).clip(0, 255).astype(np.uint8)
    output[1:-1, 1:-1, :] = display[:, :, None]
    return output


def summarize(sample, magnitude):
    """All statistics use the interior, before display clipping or rounding."""
    height, width = magnitude.shape
    row = {
        "id": sample["id"],
        "sol": sample["sol"],
        "width_px": width + 2,
        "height_px": height + 2,
        "interior_px": magnitude.size,
        "mean": f"{magnitude.mean():.4f}",
        "median": f"{np.median(magnitude):.4f}",
        "p90": f"{np.percentile(magnitude, 90):.4f}",
    }
    for level in THRESHOLDS:
        count = int(np.count_nonzero(magnitude >= level))
        row[f"ge_{level}_px"] = count
        row[f"ge_{level}_pct"] = f"{100 * count / magnitude.size:.4f}"
    row["gt_255_pct"] = f"{100 * np.mean(magnitude > 255):.4f}"
    return row


def run(output):
    samples = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for sample in samples:
        path = DATA / (sample["id"] + ".jpg")
        if hashlib.sha256(path.read_bytes()).hexdigest() != sample["sha256"]:
            raise ValueError(f"Input checksum mismatch: {path.name}")
        with Image.open(path) as image:
            rgb = np.asarray(image.convert("RGB"))
        magnitude = sobel(luminance(rgb))
        rows.append(summarize(sample, magnitude))
        Image.fromarray(render(rgb, magnitude)).save(output / (path.stem + "-sobel.png"))
    with (output / "metrics.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    run(parser.parse_args().output)
