#!/usr/bin/env python3
"""Seamless film grain tile (ISO 400-like), around a base colour.

usage: film-grain.py <out.png> [--base #EBE9DC] [--size 256] [--grain 1.3] [--amount 4.0] [--seed 400]

Model: silver-halide crystals as overlapping discs scattered at random over the film (a Boolean model),
rendered at 4x, with denser and sparser patches (grain clumping), then softened by the lens/scan MTF
and averaged down. Brightness follows the local density of crystals, like a developed negative.
Everything is computed on a torus (wrapped coordinates, FFT filtering), so the tile repeats without seams.
--grain   crystal radius in output pixels (ISO 100 ~0.4, ISO 400 ~0.6, ISO 1600 ~1.0)
--layers  emulsion layers stacked (colour film has several; each adds its own independent grain)
--amount  standard deviation of the grain in brightness levels (0-255)
"""
import argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--base", default="#EBE9DC")
ap.add_argument("--size", type=int, default=256)
ap.add_argument("--grain", type=float, default=0.6)
ap.add_argument("--layers", type=int, default=3)
ap.add_argument("--amount", type=float, default=4.0)
ap.add_argument("--seed", type=int, default=400)
ap.add_argument("--scale", type=int, default=1)
a = ap.parse_args()

SS = 4
N = a.size * a.scale
R = N * SS
rng = np.random.default_rng(a.seed)
f = np.fft.fftfreq(R) * R
FX, FY = np.meshgrid(f, f)


def blur(img, sigma_px):            # periodic gaussian blur, sigma in supersampled pixels
    return np.real(np.fft.ifft2(np.fft.fft2(img) * np.exp(-2 * (np.pi * sigma_px / R) ** 2 * (FX ** 2 + FY ** 2))))


# clumping: crystals are denser in some places (low-frequency density field)
clump = blur(rng.standard_normal((R, R)), 2.5 * SS * a.scale)
clump = (clump - clump.mean()) / clump.std()
density = np.clip(1 + 0.15 * clump, 0.2, None)

# Boolean model per emulsion layer: discs with varying radii, ~40% of the area covered,
# the layers add up (light passes through all of them)
r_mean = a.grain * SS * a.scale
area = np.pi * r_mean ** 2
p = density.ravel() / density.sum()
stack = np.zeros((R, R))
for layer in range(a.layers):
    count = int(0.5 * R * R / area)              # 1 - exp(-0.5) ~ 40% coverage
    idx = rng.choice(R * R, size=count, p=p)
    cy, cx = np.divmod(idx, R)
    radii = r_mean * rng.lognormal(0, 0.35, count)
    cover = np.zeros((R, R), bool)
    rmax = int(np.ceil(radii.max())) + 1
    oy, ox = np.mgrid[-rmax:rmax + 1, -rmax:rmax + 1]
    d2 = ox ** 2 + oy ** 2
    for y, x, r in zip(cy, cx, radii):
        m = d2 <= r * r
        cover[(y + oy[m]) % R, (x + ox[m]) % R] = True
    stack += cover

# MTF of lens / scanner, then average down to the output resolution
img = blur(stack, 0.35 * SS * a.scale)
img = img.reshape(N, SS, N, SS).mean(axis=(1, 3))
img = (img - img.mean()) / img.std()

base = np.array([int(a.base.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
# grain darkens a positive print where crystals are dense; a hint of warmth in the shadows of the grain
col = base[None, None, :] - a.amount * img[..., None] * np.array([1.0, 1.0, 1.08])[None, None, :]
Image.fromarray(np.clip(col, 0, 255).round().astype(np.uint8), "RGB").save(a.out)
print("saved", a.out, (N, N))
