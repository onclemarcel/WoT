"""Paint block-out materials onto a finished panel as a flat colour guide for a region repaint, and write its mask.

Each listed material is painted in its colour, shaded by the view's clay render (each material's mean shade = 1), over
the panel. The mask is the union of the "--mask-mats" materials (grown) and hand-placed ellipses (e.g. where the old
painted hands were and must be painted over). Where an ellipse lies outside the "--mask-mats", the "--fill" materials
(the sleeve, the torso behind) are painted too, so the old shapes do not show through.

python -I paint_mats_guide.py <panel.png> <blockout_dir> <view> <out_guide.png> <out_mask.png>
    --col MAT R G B ...  --mask-mats MAT ... [--grow 15] [--ellipse x y rx ry ...] [--fill MAT ...] [--clip x0 y0 x1 y1]
    [--exclude-mats MAT ... --exclude-grow 7]: these materials (grown) are taken out of the mask (the hands and the bow
    out of a clothing repaint); with no --col the guide is the panel itself
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blockout import NAMES

ap = argparse.ArgumentParser()
ap.add_argument("panel"); ap.add_argument("bdir"); ap.add_argument("view"); ap.add_argument("guide"); ap.add_argument("mask")
ap.add_argument("--col", nargs=4, action="append", default=[], metavar=("MAT", "R", "G", "B"))
ap.add_argument("--mask-mats", nargs="+", default=["skin"])
ap.add_argument("--grow", type=int, default=15)
ap.add_argument("--ellipse", nargs=4, type=float, action="append", default=[])
ap.add_argument("--fill", nargs="+", default=[], help="materials painted only inside the ellipses")
ap.add_argument("--clip", nargs=4, type=int, default=None, help="x0 y0 x1 y1: nothing painted or masked outside this box")
ap.add_argument("--exclude-mats", nargs="+", default=[])
ap.add_argument("--exclude-grow", type=int, default=7)
a = ap.parse_args()

pan = Image.open(a.panel).convert("RGB"); W, H = pan.size
g = lambda k: os.path.join(a.bdir, f"{a.view}-{k}.png")
mats = np.array(Image.open(g("mats"))); clay = np.asarray(Image.open(g("clay")).convert("L"), np.float32)
sel = lambda ks: np.isin(mats, [NAMES.index(k) for k in ks])
L = lambda b: Image.fromarray((b * 255).astype(np.uint8))

el = Image.new("L", (W, H), 0); de = ImageDraw.Draw(el)
for cx, cy, rx, ry in a.ellipse: de.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
inside_el = np.asarray(el) > 127
m = np.maximum(np.asarray(L(sel(a.mask_mats)).filter(ImageFilter.MaxFilter(a.grow))), np.asarray(el)) > 127
if a.exclude_mats:
    m &= ~(np.asarray(L(sel(a.exclude_mats)).filter(ImageFilter.MaxFilter(a.exclude_grow))) > 127)
if a.clip:
    cb = np.zeros_like(m); cb[a.clip[1]:a.clip[3], a.clip[0]:a.clip[2]] = True; m &= cb
cols = {k: np.array([float(r), float(gg), float(b)]) for k, r, gg, b in a.col}
out = np.asarray(pan, np.float32).copy()
for k, col in cols.items():
    b = sel([k]) & m                                     # painted only where the repaint will reach
    if k in a.fill: b = b & inside_el
    elif k not in a.mask_mats and k not in ("string", "shaft", "fletch", "wood"): continue
    if not b.any(): continue
    sh = clay / max(clay[b].mean(), 1e-3); sh = np.clip(sh, 0.6, 1.3)[..., None]
    mk = np.asarray(L(b).filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
    out = out * (1 - mk) + np.clip(col * sh, 0, 255) * mk
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(a.guide)
L(m).filter(ImageFilter.GaussianBlur(6)).save(a.mask)
print("guide and mask written", flush=True)
