"""Panel 5: medium close-up of Rand from the waist up, uneasy (Ch. 1: he feels watched; without thinking he touches the
nock, the arrow ready to draw in one smooth movement; he sees nothing yet). The bow in his right hand, as in panel 4,
held low across his body; the fingers of his left hand on the string at the nock, not drawing; the arrow pointing down
at the road ahead. His head turned to his right, toward the trees on his side of the road. Three-quarter view from his
front right, a little low. The Westwood behind him is painted into the colour guide, out of focus.
Units: metres; Rand at the origin, y forward (east, his way along the road), x to his right, z up; 1.95 m tall.
Run with ComfyUI's venv python: python -I rand_ready.py <out_dir> [camera] [up]   (cameras in CAMS)
"up": his head tipped back, looking up into the trees (the user's note on the first face: he seemed to look sadly
straight ahead); written as view "readyup", for the face region only.
"hands2": the hands rebuilt after the user's second notes (view "readyhands2", for the hands region only).
"hands3 <hand.npz>": the left hand replaced by a posed MPFB hand (view "readyhands3")."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from blockout import Scene, render, NAMES, MATS
from rand_figure import build
import westwood

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
s = Scene()
V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


UP_LOOK = len(sys.argv) > 3 and sys.argv[3] == "up"
HANDS3 = len(sys.argv) > 3 and sys.argv[3] == "hands3"   # the left hand from MPFB (argv[4]: its .npz)
HANDS2 = HANDS3 or (len(sys.argv) > 3 and sys.argv[3] == "hands2")   # the user's notes on the hands (rand_figure.py)
VIEW = "readyup" if UP_LOOK else "readyhands3" if HANDS3 else "readyhands2" if HANDS2 else "ready"
# the figure (shared with panel 6): his head turned 62 degrees to his right, toward the trees on his side of the road;
# "up": tipped back 28 degrees, into the branches
# HEAD=<npz> in front (characters/rand/head-rand.npz): the MPFB head with eyes, brows, mouth and ears (Jan 1, user: the
# egg head was misread); the view's name gets "face" (readyhands3face...)
HEAD = os.environ.get("HEAD")
if HEAD: VIEW += "face"
J = build(s, head_yaw=62, head_pitch=28 if UP_LOOK else None,
          hands="hands3" if HANDS3 else "hands2" if HANDS2 else "balls", hand_npz=sys.argv[4] if HANDS3 else None, head=HEAD)
JL = J.get("JL")

CAMS = {  # from his front right, a little low; he looks past the camera toward the left of the frame
 "a": ((1.0, 1.6, 1.25), (0.04, 0.12, 1.47), 26),   # first try: too low, the head small, the bow across the face
 "d": ((1.2, 1.45, 1.45), (0.03, 0.15, 1.52), 23),   # chosen
 "e": ((1.0, 1.6, 1.42), (0.03, 0.15, 1.52), 23),
 "f": ((1.35, 1.25, 1.48), (0.03, 0.15, 1.52), 23),
}
which = sys.argv[2] if len(sys.argv) > 2 else "d"
cp, ct, fov = CAMS[which]
ZOOM = os.environ.get("ZOOM")   # "x0,y0,x1,y1,w,h": a window of the frame rendered at w x h (sharp guides for a zoomed region)
if ZOOM:
    zx0, zy0, zx1, zy1, zw, zh = (int(v) for v in ZOOM.split(","))
    VIEW += "z"
    out = render(s, zw, zh, cam=(cp, ct), fov=fov, sun=(-0.4, 0.5, 0.7), near=0.05, win=(zx0, zy0, zx1, zy1, 832, 1216))
else:
    out = render(s, 832, 1216, cam=(cp, ct), fov=fov, sun=(-0.4, 0.5, 0.7), near=0.05)
if HANDS3:   # the left hand's OpenPose guide (21 points from the MPFB joints)
    from hand_place import openpose_hand
    openpose_hand(JL, (cp, ct), fov, 832, 1216, win=(zx0, zy0, zx1, zy1) if ZOOM else None,
                  size=(zw, zh) if ZOOM else None).save(os.path.join(OUT, f"{VIEW}-pose.png"))
for k in ("clay", "depth", "edges"):
    out[k].save(os.path.join(OUT, f"{VIEW}-{k}.png"))
from PIL import Image, ImageDraw, ImageFilter
Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, f"{VIEW}-mats.png"))
if ZOOM:   # (no colour painting for a zoomed window)
    print(f"saved {VIEW}-clay/depth/edges/mats.png", flush=True); sys.exit(0)
# colour guide: the card's colours (cloak 112 80 56 as in panel 4, gray-green tunic, auburn hair), and behind him the
# Westwood out of focus: bare grey-brown trunks and branches, a dark pine, a pale grey sky
cols = {"skin": (196, 156, 128), "hair_rand": (122, 62, 36), "tunic": (104, 110, 90), "cloak": (112, 80, 56),
        "wood": (106, 76, 50), "string": (150, 140, 120), "shaft": (160, 128, 86), "fletch": (160, 158, 152),
        "lips": (186, 136, 114), "eye": (70, 60, 56), "brow": (104, 54, 32)}
pnt = westwood.paint(out, NAMES, MATS, extra=cols, haze=0.0)
sky = np.asarray(out["mats"]) == NAMES.index("sky")
bg = Image.new("RGB", (832, 1216), westwood.COLOURS["sky"]); d = ImageDraw.Draw(bg); rb = np.random.default_rng(7)
d.polygon([(560, 1216), (650, 260), (760, 1216)], fill=(62, 72, 62))          # a dark pine behind his right shoulder
def branch(x, y, ang, ln, wd, depth):
    if depth == 0 or wd < 1: return
    x2, y2 = x + ln * math.cos(ang), y - ln * math.sin(ang)
    d.line([(x, y), (x2, y2)], fill=(104, 92, 80), width=int(wd))
    for _ in range(2):
        branch(x2, y2, ang + rb.uniform(-0.6, 0.6), ln * rb.uniform(0.55, 0.8), wd * 0.6, depth - 1)
for x0 in (30, 200, 420, 800):                                                # bare trees rising from below
    branch(x0 + rb.uniform(-30, 30), 1216, math.pi / 2 + rb.uniform(-0.15, 0.15), rb.uniform(420, 560), 34, 6)
bg = bg.filter(ImageFilter.GaussianBlur(8))
pa = np.asarray(pnt).copy(); pa[sky] = np.asarray(bg)[sky]
Image.fromarray(pa).filter(ImageFilter.GaussianBlur(1.2)).save(os.path.join(OUT, f"{VIEW}-paint.png"))
print(f"saved {VIEW}-clay/depth/edges/mats/paint.png", flush=True)
