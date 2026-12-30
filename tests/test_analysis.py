"""Analytical checks and full reproduction of the published results."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from analyze import ROOT, luminance, render, run, sobel, summarize


class FilterTests(unittest.TestCase):
    def test_integer_weights(self):
        colors = np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255], [255, 255, 255]]], dtype=np.uint8)
        np.testing.assert_array_equal(luminance(colors), [[76, 149, 28, 255]])

    def test_uniform_patch(self):
        response = sobel(np.full((5, 7), 231, dtype=np.uint8))
        np.testing.assert_array_equal(response, np.zeros((3, 5)))

    def test_steps_and_polarity(self):
        step = np.tile([0, 0, 255, 255], (4, 1)).astype(np.uint8)
        for image in [step, step.T, 255 - step, 255 - step.T]:
            np.testing.assert_array_equal(sobel(image), np.full((2, 2), 1020))

    def test_against_explicit_kernels(self):
        gray = np.random.default_rng(17).integers(0, 256, (17, 13), dtype=np.uint8)
        kernel = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
        windows = np.lib.stride_tricks.sliding_window_view(gray, (3, 3))
        gx = (windows * kernel).sum(axis=(-2, -1))
        gy = (windows * kernel.T).sum(axis=(-2, -1))
        np.testing.assert_allclose(sobel(gray), np.hypot(gx, gy), atol=1e-10, rtol=0)

    def test_display_clips_but_preserves_border(self):
        rgb = np.full((3, 5, 3), [42, 8, 2], dtype=np.uint8)
        shown = render(rgb, np.array([[1.6, 2.2, 1020.0]]))
        expected = rgb.copy()
        expected[1, 1:-1] = [[2, 2, 2], [2, 2, 2], [255, 255, 255]]
        np.testing.assert_array_equal(shown, expected)

    def test_threshold_is_inclusive_and_uses_raw_values(self):
        row = summarize({"id": "test", "sol": 0}, np.array([[63.9, 64, 255, 260]]))
        self.assertEqual(row["ge_64_px"], 3)
        self.assertEqual(row["ge_64_pct"], "75.0000")
        self.assertEqual(row["gt_255_pct"], "25.0000")

    def test_small_images_are_rejected(self):
        with self.assertRaises(ValueError):
            sobel(np.zeros((2, 4)))

    def test_reproduce_published_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            run(out)
            reference = ROOT / "results"
            self.assertEqual((out / "metrics.csv").read_text(), (reference / "metrics.csv").read_text())
            for name in ["PIA20171-sobel.png", "PIA20170-sobel.png"]:
                with Image.open(out / name) as actual, Image.open(reference / name) as expected:
                    np.testing.assert_array_equal(np.asarray(actual), np.asarray(expected))
