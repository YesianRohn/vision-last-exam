"""Offline optical diagnostic. Reads only the sixteen PNGs and renders evidence, never text or labels.

python reveal.py /path/to/assets /path/to/new-figures
Requires Python, Pillow and NumPy. No models, training data or font files.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image

FFT = np.fft.rfft2


def load_image(folder, stem):
    with Image.open(folder / (stem + ".png")) as im:
        a = np.asarray(im, dtype=np.float64)
    assert a.shape == (730, 1180)
    # Second 2x2 binning on top of acquisition-preparation binning.
    return a.reshape(365, 2, 590, 2).mean(axis=(1, 3))


def spectral_power(a):
    u = np.fft.fftfreq(a.shape[0])[:, None]
    v = np.fft.rfftfreq(a.shape[1])[None, :]
    return (2 * np.pi) ** 2 * (u ** 2 + v ** 2)


def smooth(a, sigma):
    return np.fft.irfft2(FFT(a) * np.exp(-0.5 * sigma ** 2 * spectral_power(a)), s=a.shape)


def field_and_aperture(a):
    # Use the white part of the control to estimate illumination, rejecting the test spot.
    yy, xx = np.indices(a.shape)
    outside = (xx - 295) ** 2 + (yy - 182) ** 2 >= 32 ** 2
    field = smooth(outside * a, 12) / smooth(outside.astype(float), 12)
    field[~outside] = smooth(field, 8)[~outside]
    weights = (field - a) * (~outside)
    weights /= weights.sum()
    cy, cx = (weights * yy).sum(), (weights * xx).sum()
    # A uniform disk of radius R has second radial moment R^2 / 2.
    radius = np.sqrt(2 * (weights * ((xx - cx) ** 2 + (yy - cy) ** 2)).sum())
    return field, radius


def attenuation(a, field):
    # Power law for the grayscale camera response, with cosine-free edge rolloff to
    # suppress Fourier wrap-around. The unprinted boundary is outside the lines.
    y = (1 - (a / field) ** 2.5) / 0.86
    y = y[33:333, 45:545]
    u, v = np.indices(y.shape)
    return y * np.clip(np.minimum(u, 299 - u) / 25, 0, 1) * np.clip(np.minimum(v, 499 - v) / 25, 0, 1)


def aperture(shape, radius):
    u = np.fft.fftfreq(shape[0])[:, None] * shape[0]
    v = np.fft.fftfreq(shape[1])[None, :] * shape[1]
    disk = np.clip(radius + 0.5 - np.hypot(u, v), 0, 1)
    return FFT(disk / disk.sum())


def restore(y, k, steps=15, penalty=0.0003, roughness=0.00016):
    # ADMM: x is the relaxed ink density, v is its constrained [0, 1] copy.
    data_term = FFT(y) * k.conj()
    denom = np.abs(k) ** 2 + penalty + roughness * spectral_power(y)
    v = np.zeros_like(y)
    u = np.zeros_like(y)
    for _ in range(steps):
        x = np.fft.irfft2((data_term + penalty * FFT(v - u)) / denom, s=y.shape)
        v = np.clip(x + u, 0, 1)
        u += x - v
    return v


def calibrate(sharp, control, r0):
    # Compare reconstructions only against the known, separate control photograph.
    # Search the small scale mismatch of the cameras, using FFT correlation for
    # translation. This is calibration, not a query-character template bank.
    mask = (sharp[33:333, 45:545] < 30000).astype(float)
    reference = Image.fromarray(mask.astype(np.float32))
    spectra = []
    for scale in np.arange(0.905, 0.946, 0.005):
        s = np.asarray(reference.resize((round(500 * scale), round(300 * scale)), Image.Resampling.BILINEAR))
        a = np.zeros((300, 500))
        y, x = (300 - s.shape[0]) // 2, (500 - s.shape[1]) // 2
        a[y:y+s.shape[0], x:x+s.shape[1]] = s
        spectra.append((scale, FFT((a - a.mean()) / a.std()).conj()))
    results = []
    for radius in np.arange(round(r0 * 4) / 4 - 2, round(r0 * 4) / 4 + 2.01, 0.25):
        r = restore(control, aperture(control.shape, radius))
        projected = FFT((r - r.mean()) / r.std())
        for scale, ref in spectra:
            corr = np.fft.irfft2(projected * ref, s=r.shape).max() / r.size
            results.append((corr, radius, scale))
    return max(results)


def run(folder, out, rig):
    out = out / rig
    out.mkdir(parents=True, exist_ok=True)
    field, prior = field_and_aperture(load_image(folder, rig+"_point"))
    cal = attenuation(load_image(folder, rig+"_blurred"), field)
    score, radius, scale = calibrate(load_image(folder, rig+"_sharp"), cal, prior)
    print(f"Point-derived radius {prior:.3f} px, calibrated radius {radius:.2f} px")
    print(f"Control peak correlation {score:.4f}, camera scale {scale:.3f}, after 2x2 binning")
    k = aperture(cal.shape, radius)
    for key in [rig+"_blurred", *"ABCDEFGHIJ"]:
        a = attenuation(load_image(folder, key), field)
        ink = restore(a, k)
        result = 255 * (1.0 - np.clip(smooth(ink, 0.55) / 0.96, 0, 1))
        Image.fromarray(np.uint8(result)).resize((1000, 600), Image.Resampling.BICUBIC).save(out / (key + ".png"))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    for rig in "XY":
        print(rig)
        run(Path(sys.argv[1]), Path(sys.argv[2]), rig)
