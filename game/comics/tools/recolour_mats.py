"""Recolour one piece of clothing on a painted panel, keeping its light, shade and wash texture: the area comes from the
block-out's material map (grown, as the painting drifts), and only its cool or neutral pixels change (warm skin, a brown
cloak and hair are left alone). Each pixel takes the target colour scaled to its own lightness.

Usage (ComfyUI venv python, -I):
  python recolour_mats.py <in.png> <out.png> <blockout_dir> <view> --mats tunic [--grow 25] --target R G B
         [--max-warm 22] [--lmax 205] [--strength 0.85] [--exclude x0 y0 x1 y1 ...]
  Panel 5 (Dec 31): see panels/5-ready/README.md (two passes: grey-blue, then khaki with --gr)
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blockout import NAMES

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("bdir"); ap.add_argument("view")
ap.add_argument("--mats", nargs="+", required=True)
ap.add_argument("--grow", type=int, default=25, help="px the block-out mask is grown by")
ap.add_argument("--target", type=float, nargs=3, required=True)
ap.add_argument("--max-warm", type=float, default=22, help="pixels warmer than this (R-B) are left alone")
ap.add_argument("--lmax", type=float, default=205, help="pixels lighter than this (pale sky, paper) are left alone")
ap.add_argument("--strength", type=float, default=0.85)
ap.add_argument("--gr", type=float, help="also change pixels this green for their red (G/R above it: khaki, olive), if darker than --gr-lmax")
ap.add_argument("--gr-lmax", type=float, default=135, help="skin is lighter than khaki cloth: keep the G/R test below this lightness")
ap.add_argument("--scale", type=float, default=1, help="the image is this many times the block-out's size (a 2x): --grow and --exclude are in block-out px")
ap.add_argument("--exclude", type=int, nargs="+", default=[], help="boxes left alone, x0 y0 x1 y1 ...")
ap.add_argument("--save-mask", help="also save the mask, to check it")
a = ap.parse_args()

im = Image.open(a.src).convert("RGB"); px = np.asarray(im, np.float32)
mats = np.array(Image.open(os.path.join(a.bdir, f"{a.view}-mats.png")))
area = Image.fromarray((np.isin(mats, [NAMES.index(k) for k in a.mats]) * 255).astype(np.uint8))
area = area.resize(im.size, Image.NEAREST).filter(ImageFilter.MaxFilter(int(a.grow * a.scale) | 1))
d = ImageDraw.Draw(area)
for i in range(0, len(a.exclude) - 3, 4): d.rectangle([v * a.scale for v in a.exclude[i:i + 4]], fill=0)
L = px.mean(-1); warm = px[..., 0] - px[..., 2]
sel = (np.asarray(area) > 0) & (warm < a.max_warm) & (L < a.lmax) & (L > 25)
# soft edges: the warmth and lightness limits fade over a few levels, the mask over a few pixels
w = np.clip((a.max_warm - warm) / 8, 0, 1) * np.clip((a.lmax - L) / 12, 0, 1) * sel
if a.gr:   # khaki: warm enough to pass for brown, but too green for its red
    gr = px[..., 1] / np.maximum(px[..., 0], 1)
    wk = np.clip((gr - a.gr) / 0.03, 0, 1) * np.clip((a.gr_lmax - L) / 10, 0, 1) * (np.asarray(area) > 0) * (L > 25)
    w = np.maximum(w, wk)
w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
tgt = np.asarray(a.target, np.float32)
new = tgt[None, None, :] * (L / tgt.mean())[..., None]      # the target colour at the pixel's own lightness
out = px * (1 - a.strength * w) + new * (a.strength * w)
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(a.dst)
if a.save_mask: Image.fromarray((w[..., 0] * 255).astype(np.uint8)).save(a.save_mask)
print("recoloured %.0f px" % w.sum())
