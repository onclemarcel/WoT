"""Erase a stray stroke from a painted panel: mask a polyline of the given width and fill it from the paint around it
(a normalised blur of the unmasked pixels, plus the fine paper grain copied from a strip beside the stroke). For thin
lines over smooth wash, such as a stray arrow drawn across the sky; no diffusion pass needed.

Usage (ComfyUI venv python, -I):
  python erase_line.py <in.png> <out.png> --line x0 y0 x1 y1 [x2 y2 ...] [--line ...] [--width W] [--blob x y r ...]
  Panel 5 (Dec 31): p05-hand-s3.png --line 146 213 462 425 --width 7 --blob 152 218 10
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--line", type=float, nargs="+", action="append", default=[], help="polyline x0 y0 x1 y1 ...")
ap.add_argument("--blob", type=float, nargs=3, action="append", default=[], help="extra disc x y r (an arrowhead)")
ap.add_argument("--width", type=float, default=7)
ap.add_argument("--sigma", type=float, default=6, help="blur of the fill")
ap.add_argument("--grain", type=float, default=14, help="offset (px) of the strip the grain is copied from")
a = ap.parse_args()

im = Image.open(a.src).convert("RGB"); px = np.asarray(im, np.float32)
m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
off = np.array([a.grain * 1.5, 0.0])   # (blobs only: grain from beside them; from the spot itself it redrew its ring)
for pl in a.line:
    pts = [(pl[i], pl[i + 1]) for i in range(0, len(pl) - 1, 2)]
    d.line(pts, fill=255, width=int(round(a.width)), joint="curve")
    v = np.subtract(pts[-1], pts[0]); n = np.array([-v[1], v[0]]) / (np.hypot(*v) or 1); off = n * a.grain
for x, y, r in a.blob:
    d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    if not a.line: off = np.maximum(off, [2.2 * r + 4, 0.0])   # beyond the widest spot
mask = np.asarray(m) > 0
keep = (~ndimage.binary_dilation(mask, iterations=2)).astype(np.float32)
num = np.stack([ndimage.gaussian_filter(px[..., c] * keep, a.sigma) for c in range(3)], -1)
den = ndimage.gaussian_filter(keep, a.sigma)[..., None]
fill = num / np.maximum(den, 1e-3)
# fine grain: the high-pass of a strip beside the stroke, shifted onto it
hp = px - np.stack([ndimage.gaussian_filter(px[..., c], 2) for c in range(3)], -1)
hp = ndimage.shift(hp, (off[1], off[0], 0), order=0, mode="nearest")
fill = fill + hp
soft = ndimage.gaussian_filter(ndimage.binary_dilation(mask, iterations=1).astype(np.float32), 1.2)[..., None]
out = px * (1 - soft) + fill * soft
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(a.dst)
print("erased", int(mask.sum()), "px")
