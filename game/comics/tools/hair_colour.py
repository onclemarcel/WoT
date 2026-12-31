"""Recolour a figure's hair by hand, shading and strands kept: the hair pixels (dark and brownish) inside an ellipse,
minus any face boxes, are either turned warm light grey, or shifted to the mean colour of the same hair in a reference
image (e.g. the 1x panel, when a 2x tile pass browned the hair).

Usage (ComfyUI venv python, -I):
  python hair_colour.py <in.png> <out.png> --ellipse cx cy rx ry [--exclude x0 y0 x1 y1 ...] (--grey | --like ref.png)
  Panel 3, Tam (Dec 31): road-travellers-s4.png --ellipse 300 308 30 30 --grey
  Panel 4, Rand (Dec 31): p04-front-best-2x.png --ellipse 382 1068 92 82 --exclude 335 1055 432 1180 --light 180 --sat 0.2 --like p04-front-best.png
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--ellipse", type=int, nargs=4, required=True, metavar=("CX", "CY", "RX", "RY"))
ap.add_argument("--exclude", type=int, nargs=4, action="append", default=[], metavar=("X0", "Y0", "X1", "Y1"))
ap.add_argument("--light", type=float, default=150, help="brightest pixel counted as hair (mean RGB)")
ap.add_argument("--sat", type=float, default=0.12, help="least saturation counted as hair (the pale ground is below)")
g = ap.add_mutually_exclusive_group(required=True)
g.add_argument("--grey", action="store_true"); g.add_argument("--like")
a = ap.parse_args()

im = Image.open(a.src).convert("RGB"); px = np.asarray(im, np.float32)


def hair_mask(arr):
    """Dark, brownish pixels inside the ellipse and outside the face boxes: the hair, not the pale ground or the skin."""
    L = arr.mean(-1); sat = (arr.max(-1) - arr.min(-1)) / np.maximum(arr.max(-1), 1)
    el = Image.new("L", im.size, 0); d = ImageDraw.Draw(el)
    cx, cy, rx, ry = a.ellipse; d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    for box in a.exclude: d.rectangle(box, fill=0)
    return (np.asarray(el) > 0) & (L < a.light) & (sat > a.sat)


hard = hair_mask(px)
m = np.asarray(Image.fromarray((hard * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
if a.grey:
    L = px.mean(-1)
    new = np.clip(62 + 1.1 * L, 0, 225)[..., None] * np.array([1.0, 0.98, 0.94])   # warm light grey (cool read as a blue cap)
else:
    ref = np.asarray(Image.open(a.like).convert("RGB").resize(im.size, Image.LANCZOS), np.float32)
    rm = hair_mask(ref)
    gain = ref[rm].mean(0) / np.maximum(px[hard].mean(0), 1)   # per channel: the reference hair's colour, these strands
    new = np.clip(px * gain, 0, 255)
    print("hair pixels %d, reference %d, gain %s" % (hard.sum(), rm.sum(), np.round(gain, 3)))
Image.fromarray((px * (1 - m) + new * m).clip(0, 255).astype(np.uint8)).save(a.dst)
