"""Darken a block-out colour guide (the init of a base) around a figure, so the painting starts from gloom.

Every pixel outside the "--keep" materials is desaturated, tinted and darkened; the darkening is strongest near a
centre point (the figure seems to drain the light round him) and weaker far from it. Made for panel 7A (the rider's
close-up): "a darker sky, as if the rider were absorbing all the rest" (user, Jan 2).

python -I grade_init.py <paint.png> <blockout_dir> <view> <out.png> [--keep MAT ...] [--centre x y r]
    [--dark NEAR FAR] [--sat S] [--tint R G B A] [--keep-dark K]
  --dark: lightness factors at the centre and beyond r (e.g. 0.35 0.6)
  --keep-dark: a factor for the kept materials too (1 = unchanged)
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blockout import NAMES

ap = argparse.ArgumentParser()
ap.add_argument("paint"); ap.add_argument("bdir"); ap.add_argument("view"); ap.add_argument("out")
ap.add_argument("--keep", nargs="+", default=[])
ap.add_argument("--centre", nargs=3, type=float, default=None)
ap.add_argument("--dark", nargs=2, type=float, default=(0.4, 0.65))
ap.add_argument("--sat", type=float, default=0.5)
ap.add_argument("--tint", nargs=4, type=float, default=(70, 74, 82, 0.25))
ap.add_argument("--keep-dark", type=float, default=1.0)
a = ap.parse_args()

p = np.asarray(Image.open(a.paint).convert("RGB"), np.float32)
H, W = p.shape[:2]
mats = np.array(Image.open(os.path.join(a.bdir, f"{a.view}-mats.png")))
keep = np.isin(mats, [NAMES.index(k) for k in a.keep]).astype(np.float32)
keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255

near, far = a.dark
if a.centre:
    cx, cy, r = a.centre
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1) ** 1.5      # 0 at the centre, 1 beyond r
    f = (near + (far - near) * t)[..., None]
else:
    f = far
L = p.mean(-1, keepdims=True)
g = L + (p - L) * a.sat                                          # desaturate
tr, tg, tb, ta = a.tint
g = g * (1 - ta) + np.array([tr, tg, tb], np.float32) * (g / 255) * 255 / max(tr, tg, tb) * ta   # cold tint, lightness kept
g = g * f
out = g * (1 - keep) + p * a.keep_dark * keep
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(a.out)
print("graded", a.out)
