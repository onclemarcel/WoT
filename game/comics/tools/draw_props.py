"""Paint thin props the model loses (an arrow, a bowstring) roughly onto a painted panel before a region repaint, and
write a matching edge guide: the panel's own strong edges plus the drawn lines, so the union ControlNet keeps the hands
and the bow where they are and draws the props where the lines are. Also covers stray strokes with flat local colour.
Writes <out>.png (the guide painting) and, with --edges, an edge map at the same size (for a block-out view folder:
name it <view>-edges.png beside copies of the view's other guides).

Usage (ComfyUI venv python, -I):
  python draw_props.py <in.png> <out.png> [--edges e.png] [--line x0 y0 x1 y1 width R G B] ... [--cover x0 y0 x1 y1 width R G B] ...
         [--poly R G B x0 y0 x1 y1 x2 y2 ...] ... [--disc R G B x y r] ... [--iris R G B x y r x0 y0 ...] ...
  --line draws a prop (also into the edges); --cover paints over a stray stroke (removed from the edges); --poly fills a
  small shape (a feather) in the painting and the edges.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--edges")
ap.add_argument("--line", type=float, nargs=8, action="append", default=[])
ap.add_argument("--cover", type=float, nargs=8, action="append", default=[])
ap.add_argument("--poly", type=float, nargs="+", action="append", default=[])
ap.add_argument("--disc", type=float, nargs=6, action="append", default=[], help="R G B x y r: a filled disc (an iris), drawn in order")
ap.add_argument("--iris", type=float, nargs="+", action="append", default=[],
                help="R G B x y r x0 y0 x1 y1 ...: a disc clipped to a polygon (an iris inside the eye opening)")
ap.add_argument("--edge-thr", type=float, default=38, help="gradient above which the panel's own edges are kept")
a = ap.parse_args()

im = Image.open(a.src).convert("RGB"); d = ImageDraw.Draw(im)
for x0, y0, x1, y1, w, r, g, b in a.cover:
    d.line([(x0, y0), (x1, y1)], fill=(int(r), int(g), int(b)), width=int(w))
# soften the covers into the paint around them
if a.cover:
    m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
    for x0, y0, x1, y1, w, *_ in a.cover: dm.line([(x0, y0), (x1, y1)], fill=255, width=int(w) + 6)
    im = Image.composite(im.filter(ImageFilter.GaussianBlur(3)), im, m.filter(ImageFilter.GaussianBlur(3)))
# the panel's own strong edges (before the props are drawn, without the covered strokes)
gray = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(1.5)), np.float32)
gy, gx = np.gradient(gray); edges = (np.hypot(gx, gy) * 4 > a.edge_thr).astype(np.uint8) * 255
E = Image.fromarray(edges); de = ImageDraw.Draw(E); d = ImageDraw.Draw(im)
for x0, y0, x1, y1, w, r, g, b in a.line:
    d.line([(x0, y0), (x1, y1)], fill=(int(r), int(g), int(b)), width=int(w))
    de.line([(x0, y0), (x1, y1)], fill=255, width=max(1, int(w) // 2))
for p in a.poly:
    col = tuple(int(v) for v in p[:3]); pts = [(p[i], p[i + 1]) for i in range(3, len(p) - 1, 2)]
    d.polygon(pts, fill=col); de.polygon(pts, outline=255)
for r_, g_, b_, x, y, rad in a.disc:
    d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(int(r_), int(g_), int(b_)))
    de.ellipse([x - rad, y - rad, x + rad, y + rad], outline=255)
for p in a.iris:
    col = tuple(int(v) for v in p[:3]); x, y, rad = p[3:6]; pts = [(p[i], p[i + 1]) for i in range(6, len(p) - 1, 2)]
    cm = Image.new("L", im.size, 0); ImageDraw.Draw(cm).ellipse([x - rad, y - rad, x + rad, y + rad], fill=255)
    pm = Image.new("L", im.size, 0); ImageDraw.Draw(pm).polygon(pts, fill=255)
    clip = Image.fromarray(np.minimum(np.asarray(cm), np.asarray(pm)))
    im.paste(Image.new("RGB", im.size, col), (0, 0), clip)
    E.paste(255, (0, 0), clip.filter(ImageFilter.FIND_EDGES))
im.save(a.dst)
if a.edges: E.convert("RGB").save(a.edges)
print("props drawn:", len(a.line), "lines,", len(a.cover), "covers,", len(a.poly), "shapes")
