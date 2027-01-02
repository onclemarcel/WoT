"""Match the colour of one part of a panel to the same part in another panel (e.g. Rand's face and hair, or the sky,
to the approved panel 5), keeping each pixel's lightness, shading and wash texture.

The pixels taken are those inside the boxes (or ellipses) that pass a colour test ("--sel"); in the panel they may be
limited further to block-out materials (grown). Their colour is moved in CIE Lab: a and b (hue and saturation) take
the reference's mean and spread; lightness moves by "--light" times the difference of the means. The change fades in
over a soft mask, so there is no edge.

Usage (ComfyUI venv python, -I):
  python match_colour.py <in.png> <out.png> --ref ref.png --box x0 y0 x1 y1 ... [--ellipse cx cy rx ry ...]
         --ref-box x0 y0 x1 y1 ... --sel hair|skin|pale|all [--mats bdir view MAT ... --grow 9] [--not-mats ...]
         [--light 0.5] [--strength 1.0] [--feather 6]
  --sel: hair (saturated red-brown, not pale), skin (warm, lighter than hair), pale (sky and mist: light pixels), mid
  (the mid-tones: trees in the haze), all
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--ref", required=True)
ap.add_argument("--box", type=int, nargs=4, action="append", default=[])
ap.add_argument("--ellipse", type=int, nargs=4, action="append", default=[])
ap.add_argument("--ref-box", type=int, nargs=4, action="append", required=True)
ap.add_argument("--sel", choices=["hair", "skin", "pale", "mid", "all"], required=True)
ap.add_argument("--mats", nargs="+", help="bdir view MAT ...: keep only these block-out materials (grown)")
ap.add_argument("--not-mats", nargs="+", default=[], help="MAT ...: leave these block-out materials (grown) alone")
ap.add_argument("--grow", type=int, default=9)
ap.add_argument("--light", type=float, default=0.5)
ap.add_argument("--strength", type=float, default=1.0)
ap.add_argument("--feather", type=float, default=6)
a = ap.parse_args()

# sRGB <-> Lab (D65)
M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]); WH = M.sum(1)
def to_lab(rgb):
    c = rgb / 255.0; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ M.T / WH; f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def to_rgb(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1); xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * WH
    c = xyz @ np.linalg.inv(M).T; c = np.where(c > 0.0031308, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055, 12.92 * c)
    return np.clip(c * 255, 0, 255)

def test(px):
    R, G, B = px[..., 0], px[..., 1], px[..., 2]; L = px.mean(-1); s = (px.max(-1) - px.min(-1)) / np.maximum(px.max(-1), 1)
    if a.sel == "hair": return (R - B > 45) & (L < 165) & (s > 0.3)
    if a.sel == "skin": return (R - B > 15) & (L >= 150) & (R > G)
    if a.sel == "pale": return L > 140
    if a.sel == "mid": return (L <= 140) & (L > 40)
    return np.ones(L.shape, bool)

def region(size, boxes, ellipses):
    im = Image.new("L", size, 0); d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in boxes: d.rectangle([x0, y0, x1, y1], fill=255)
    for cx, cy, rx, ry in ellipses: d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    return np.asarray(im) > 127

src = np.asarray(Image.open(a.src).convert("RGB"), np.float32); H, W = src.shape[:2]
ref = np.asarray(Image.open(a.ref).convert("RGB"), np.float32)
sel = region((W, H), a.box, a.ellipse) & test(src)
if a.mats or a.not_mats:
    from blockout import NAMES
    bdir, view = (a.mats[0], a.mats[1]) if a.mats else (None, None)
    if a.mats:
        mats = np.array(Image.open(os.path.join(bdir, f"{view}-mats.png")))
        grow = lambda ks: np.asarray(Image.fromarray((np.isin(mats, [NAMES.index(k) for k in ks]) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(a.grow))) > 127
        if a.mats[2:]: sel &= grow(a.mats[2:])
        if a.not_mats: sel &= ~grow(a.not_mats)
rsel = region(ref.shape[1::-1], a.ref_box, []) & test(ref)
if sel.sum() < 50 or rsel.sum() < 50: sys.exit(f"too few pixels: {sel.sum()} in the panel, {rsel.sum()} in the reference")
S, R_ = to_lab(src), to_lab(ref)
ms, ss = S[sel].mean(0), S[sel].std(0) + 1e-3; mr, sr = R_[rsel].mean(0), R_[rsel].std(0) + 1e-3
out = S.copy()
out[..., 1:] = (S[..., 1:] - ms[1:]) * (sr[1:] / ss[1:]) + mr[1:]
out[..., 0] = S[..., 0] + a.light * (mr[0] - ms[0])
m = np.asarray(Image.fromarray((sel * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(a.feather)), np.float32)[..., None] / 255 * a.strength
res = src * (1 - m) + to_rgb(out) * m
Image.fromarray(res.clip(0, 255).astype(np.uint8)).save(a.dst)
print(f"{a.sel}: {sel.sum()} px; Lab mean {ms.round(1)} -> {mr.round(1)}", flush=True)
