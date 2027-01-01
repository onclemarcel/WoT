"""Paste part of another version of a panel onto it, optionally shifted, through a soft hand-placed mask.

For putting back a piece that an earlier version painted better (a hand), moved a little so that it lines up with the
current picture. The shift can fade in along y (a sleeve stretched over a few pixels keeps the piece joined to the arm
above it). Masks are ellipses and polygons in the current picture's pixels; "--keep" polygons are left untouched
(the bow), even inside the mask.

python -I patch_from.py <base.png> <src.png> <out.png> [--shift dx dy] [--ramp y0 y1]
    [--ellipse cx cy rx ry] ... [--poly x0 y0 x1 y1 ...] ... [--keep x0 y0 ...] ... [--feather 6] [--scale 1]
--scale 2: every coordinate given at 1x, the pictures at 2x.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--shift", nargs=2, type=float, default=(0.0, 0.0))
ap.add_argument("--ramp", nargs=2, type=float, default=None, help="y0 y1: no shift above y0, the full shift below y1")
ap.add_argument("--ellipse", nargs=4, type=float, action="append", default=[])
ap.add_argument("--poly", nargs="+", type=float, action="append", default=[])
ap.add_argument("--keep", nargs="+", type=float, action="append", default=[])
ap.add_argument("--feather", type=float, default=6)
ap.add_argument("--scale", type=float, default=1)
a = ap.parse_args()
k = a.scale

base = Image.open(a.base).convert("RGB"); src = Image.open(a.src).convert("RGB").resize(base.size, Image.LANCZOS)
W, H = base.size
S = np.asarray(src, np.float32)
# shifted source: each output pixel (x, y) takes src(x - dx*t(y), y - dy*t(y)), t from the ramp
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.ones(H, np.float32)
if a.ramp:
    y0, y1 = a.ramp[0] * k, a.ramp[1] * k
    t = np.clip((np.arange(H) - y0) / max(y1 - y0, 1), 0, 1).astype(np.float32)
sx = xs - a.shift[0] * k * t[:, None]; sy = ys - a.shift[1] * k * t[:, None]
x0 = np.clip(np.floor(sx).astype(int), 0, W - 2); y0_ = np.clip(np.floor(sy).astype(int), 0, H - 2)
fx = np.clip(sx - x0, 0, 1)[..., None]; fy = np.clip(sy - y0_, 0, 1)[..., None]
Sh = (S[y0_, x0] * (1 - fx) * (1 - fy) + S[y0_, x0 + 1] * fx * (1 - fy) + S[y0_ + 1, x0] * (1 - fx) * fy + S[y0_ + 1, x0 + 1] * fx * fy)

m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
for cx, cy, rx, ry in a.ellipse: d.ellipse([k * (cx - rx), k * (cy - ry), k * (cx + rx), k * (cy + ry)], fill=255)
for p in a.poly: d.polygon([(k * p[i], k * p[i + 1]) for i in range(0, len(p) - 1, 2)], fill=255)
for p in a.keep: d.polygon([(k * p[i], k * p[i + 1]) for i in range(0, len(p) - 1, 2)], fill=0)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(a.feather * k)), np.float32)[..., None] / 255
out = np.asarray(base, np.float32) * (1 - m) + Sh * m
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(a.out)
print("patched", a.out, flush=True)
