"""Hairs standing on end, drawn as fine ink strokes: short lines rising from the skin's outline where it meets a pale
background, plus a few faint ones on the skin. The watercolour style never draws fine hairs (a prompt and a region
repaint at 0.45 gave none, and spoiled the hand); comics show them as strokes against the light.

Usage (ComfyUI venv python, -I):
  python ink_hairs.py <in.png> <out.png> --box x0 y0 x1 y1 [--seed N] [--length L] [--every E]
  Panel 5 (Dec 31): p05-hand-2x.png --box 360 880 1000 1400 --every 4 --skin-warm 35 --pale-warm 34
"""
import argparse, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--box", type=int, nargs=4, required=True)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--length", type=float, default=11, help="stroke length in px")
ap.add_argument("--every", type=float, default=5, help="one stroke per this many px of outline")
ap.add_argument("--skin-warm", type=float, default=40, help="least R-B of skin (panel 5: skin 45-59, paper 25-33)")
ap.add_argument("--pale-warm", type=float, default=36, help="most R-B of the pale background")
a = ap.parse_args()

im = Image.open(a.src).convert("RGB"); px = np.asarray(im, np.float32)
x0, y0, x1, y1 = a.box
L = px.mean(-1); warm = px[..., 0] - px[..., 2]
skin = (warm > a.skin_warm) & (L > 95) & (L < 215)   # warmth, not lightness, tells skin from paper
pale = (warm < a.pale_warm) & (L > 185)                                # the pale sky and paper behind the hand
skin = ndimage.binary_opening(skin, iterations=2); skin = ndimage.binary_fill_holes(skin)
lab, nl = ndimage.label(skin); sizes = ndimage.sum(skin, lab, range(1, nl + 1))   # only large regions: warm specks in
skin = np.isin(lab, 1 + np.nonzero(sizes > 3000)[0])                            # the paper gave floating strokes
edge = skin & ndimage.binary_dilation(pale, iterations=3) & ~ndimage.binary_erosion(skin, iterations=1)
inbox = np.zeros_like(edge); inbox[y0:y1, x0:x1] = True; edge &= inbox
# outward direction: down the gradient of the blurred skin mask
sm = ndimage.gaussian_filter(skin.astype(float), 4); gy, gx = np.gradient(sm)
rng = np.random.default_rng(a.seed)
ys, xs = np.nonzero(edge)
lay = Image.new("L", im.size, 0); d = ImageDraw.Draw(lay)
for i in rng.permutation(len(xs))[: int(len(xs) / a.every)]:
    x, y = xs[i], ys[i]; nx, ny = -gx[y, x], -gy[y, x]; n = math.hypot(nx, ny)
    if n < 1e-4: continue
    nx, ny = nx / n, ny / n
    ang = math.atan2(ny, nx) + rng.normal(0, 0.35); ln = a.length * rng.uniform(0.6, 1.3)
    bend = rng.normal(0, 0.25)                                  # a slight curve: two segments
    xm, ym = x + math.cos(ang) * ln * 0.5, y + math.sin(ang) * ln * 0.5
    xe, ye = xm + math.cos(ang + bend) * ln * 0.5, ym + math.sin(ang + bend) * ln * 0.5
    d.line([(x - nx * 2, y - ny * 2), (xm, ym), (xe, ye)], fill=int(rng.uniform(150, 230)), width=1)
# a few faint strokes on the skin near the outline: the hair lying raised along the wrist
inner = skin & ~ndimage.binary_erosion(skin, iterations=26) & inbox & ~edge
ys, xs = np.nonzero(inner)
for i in rng.permutation(len(xs))[: int(len(xs) / 520)]:
    x, y = xs[i], ys[i]; ang = math.atan2(-gy[y, x], -gx[y, x]) + rng.normal(0, 0.5); ln = a.length * rng.uniform(0.4, 0.8)
    d.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=int(rng.uniform(60, 110)), width=1)
al = np.asarray(lay.filter(ImageFilter.GaussianBlur(0.4)), np.float32)[..., None] / 255
ink = np.array([92, 72, 60], np.float32)                        # warm dark brown-grey, like the drawing's own lines
Image.fromarray((px * (1 - al) + ink * al).clip(0, 255).astype(np.uint8)).save(a.dst)
print("strokes on %d outline px" % edge.sum())
