"""Make a painted face look up (or down, or aside) by moving the irises inside the eye openings, on a zoomed repaint
where an iris is some 60 px across: each iris disc moves by (dx, dy), clipped by the lids (the opening polygon), and
the crescent it leaves is filled with the eye-white, a little shaded. A repaint at panel scale kept the irises centred
(pass 104); moving the whole opening left a hard white band.

Usage (ComfyUI venv python, -I):
  python shift_gaze.py <zoom.png> <out.png> --eye dx dy cx cy r x0 y0 x1 y1 x2 y2 ... [--eye ...]
  each --eye: the shift, the iris (centre, rough radius: the iris is found as the darker pixels there), then the eye opening as a polygon along the lids (zoom px)
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--eye", type=float, nargs="+", action="append", required=True)
ap.add_argument("--iris-pct", type=float, default=55, help="the iris: pixels in the opening darker than this percentile")
ap.add_argument("--shade", type=float, default=0.9, help="the eye-white in the crescent, relative to the lightest whites")
a = ap.parse_args()

im = Image.open(a.src).convert("RGB"); px = np.asarray(im, np.float32); out = px.copy()
H, W = px.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
for e in a.eye:
    dx, dy, cx, cy, r = e[:5]; pts = [(e[i], e[i + 1]) for i in range(5, len(e) - 1, 2)]
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255); opening = np.asarray(m) > 0
    # the iris itself: the darker pixels in the opening near (cx, cy), its largest piece, holes filled (a disc of
    # radius r carried lid shading along and left rings)
    L = px.mean(-1); near = (xx - cx) ** 2 + (yy - cy) ** 2 <= (r * 1.3) ** 2
    dark = opening & near & (L < np.percentile(L[opening], a.iris_pct))
    lab, n = ndimage.label(dark)
    if n: dark = lab == (1 + np.argmax(ndimage.sum(dark, lab, range(1, n + 1))))
    old = ndimage.binary_dilation(ndimage.binary_fill_holes(dark), iterations=2)
    new = ndimage.shift(old.astype(np.float32), (dy, dx), order=0) > 0.5
    whites = px[opening & ~old]
    white = whites[whites.mean(-1) >= np.percentile(whites.mean(-1), 75)].mean(0) * a.shade
    moved = ndimage.shift(px, (dy, dx, 0), order=1, mode="nearest")
    layer = out.copy()
    crescent = old & ~new & opening
    layer[crescent] = white
    layer[new & opening] = moved[new & opening]
    region = Image.fromarray(((old | new) & opening).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))
    soft = np.asarray(region.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    soft = soft * opening[..., None]                     # never past the lids
    blur = np.stack([ndimage.gaussian_filter(layer[..., c], 1.2) for c in range(3)], -1)
    out = out * (1 - soft) + blur * soft
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(a.dst)
print("moved", len(a.eye), "irises")
