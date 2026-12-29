"""Conditional image-space check of the two reported readings, using only input photographs.

Usage: python stroke_check.py environment/assets /tmp/readings
The hypotheses and search region were specified after the blind trials.
"""
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.fft import rfft2, irfft2

import fine_detail


def templates(sharp):
    # The first narrow glyph is the second letter of the control's middle line.
    # Its top tip touches the serif of the following glyph. Cut at the tip.
    lower = np.zeros((112, 84), np.float32)
    lower[10:101, 24:77] = sharp[312:403, 288:341]
    # The control has no capital I. Mirror the top half of its capital J
    # vertically to construct a serifed capital-stem proxy at the same scale.
    upper = np.zeros_like(lower)
    upper[10:55, 22:62] = sharp[312:357, 535:575]
    upper[55:100] = upper[10:55][::-1, :]
    # The control fit maps a query pixel to approximately 1.09 sharp pixels.
    def place(mask, x, y):
        mat = np.float32([[1 / 1.09, 0, x - 42 / 1.09], [0, 1 / 1.09, y - 100 / 1.09]])
        return cv.warpAffine(mask, mat, (960, 600))

    # Coordinates are measured on the enlarged inverse rendering.
    for y in range(438, 449, 2):
        left = place(lower, 667, y)
        for x in range(694, 711, 2):
            for kind, right in [('repeated f', lower), ('f + capital proxy', upper)]:
                pair = np.maximum(left, place(right, x, y))
                yield kind, x, y, cv.resize(pair, (384, 240), interpolation=cv.INTER_AREA)


def compare(sharp, obs, h, panel):
    base = np.clip(panel, 0, 1)
    yy, xx = np.mgrid[:240, :384]
    roi = (xx >= 239) & (xx < 311) & (yy > 118) & (yy < 201)
    candidates = list(templates(sharp))
    for edge in (288, 290, 292):
        keep = (xx >= 259) & (xx < edge) & (yy > 136) & (yy < 183)
        rest = (irfft2(rfft2(np.where(keep, 0, base)) * h) - obs)[roi]
        scores = {}
        for kind, x, y, pair in candidates:
            projected = irfft2(rfft2(np.where(keep, pair, 0)) * h)[roi]
            gain = np.clip(-np.dot(rest, projected) / np.dot(projected, projected), .75, 1.25)
            rmse = float(np.sqrt(np.mean((rest + gain * projected)**2)))
            scores[kind] = min(scores.get(kind, (np.inf,)), (rmse, x, y, gain))
        for kind, (err, x, y, gain) in scores.items():
            print(f'edge={edge}  {kind}  RMSE={err:.6f}  x={x} y={y} gain={gain:.3f}')


if __name__ == '__main__':
    folder, dest = map(Path, sys.argv[1:])
    dest.mkdir(parents=True, exist_ok=True)
    fine_detail.run(folder, dest, 'Y', 'F', inspect=compare)
