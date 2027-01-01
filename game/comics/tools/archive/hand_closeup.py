"""Panel 5: close-up, low angle, Rand's right hand on the nock of the arrow (Ch. 1: he touches the nock without thinking,
the arrow ready to draw; the hairs on his arms stir). He wears a coat: the bare wrist and the back of the hand show
below the sleeve's cuff. A bow at brace (string about 18 cm from the grip), the arrow on the string, his left hand on
the grip. Prompt only gave portraits of an archer: the hands, bow and arrow need a block-out like everything else.
Units: metres; x to Rand's right (toward the camera), y forward (the arrow's way), z up; the nock at the origin.
Run with ComfyUI's venv python: python -I hand_closeup.py <out_dir> [camera]   (cameras in CAMS)
Archived Dec 31: the panel was redone as a medium close-up (scenes/rand_ready.py); copy it back to scenes/ to run it."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from blockout import Scene, render, NAMES, MATS
import westwood

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
s = Scene()
CANT = math.radians(12)                       # the bow canted a little, top to the left: a hunter's carry, not a target


def P(x, y, z):                               # cant about the arrow's axis (y), then to an array
    c, k = math.cos(CANT), math.sin(CANT)
    return np.array([x * c - z * k, y, x * k + z * c], float)


def rod(pts, r, mat, n=8):
    """A tube through points (in bow coordinates), radius r (or one radius per point)."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    fine, frs = [], []   # in pieces of at most 2 cm: the renderer drops a triangle with any corner behind the camera
    for (A, ra), (B, rb_) in zip(zip(pts, rs), zip(pts[1:], rs[1:])):
        k = max(1, int(np.ceil(np.linalg.norm(np.subtract(B, A)) / 0.02)))
        for t in np.linspace(0, 1, k, endpoint=False):
            fine.append(tuple(np.add(A, t * np.subtract(B, A)))); frs.append(ra + t * (rb_ - ra))
    fine.append(tuple(pts[-1])); frs.append(rs[-1]); pts, rs = fine, frs
    for (A, ra), (B, rb) in zip(zip(pts, rs), zip(pts[1:], rs[1:])):
        A, B = P(*A), P(*B); d = (B - A) / np.linalg.norm(B - A)
        u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
        ring = lambda C, rr: [C + rr * (math.cos(t) * u + math.sin(t) * v) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        a, b = ring(A, ra), ring(B, rb)
        for i in range(n):
            j = (i + 1) % n
            s._add([(a[i], b[i], b[j]), (a[i], b[j], a[j])], mat)


def ball(c, rx, ry, rz, mat):
    s.blob(tuple(P(*c)), rx, ry, rz, mat, n=12, m=8)


# the bow at brace: a longbow stave, grip 18 cm ahead of the string, tips back on the string's line
zs = np.linspace(-0.85, 0.95, 19)
stave = [(0.0, 0.18 * (1 - (z / (0.9 if z > 0 else 0.85)) ** 2) + 0.004, z) for z in zs]
rod(stave, [0.008 + 0.009 * (1 - abs(z) / 0.95) for z in zs], "wood")
rod([(0, 0, -0.85), (0, 0, 0.95)], 0.0011, "string", n=5)   # thin and pale: thick and dark, it was drawn as a second arrow
# the arrow, nocked, resting over the left hand; three grey vanes near the nock
rod([(0, -0.004, 0), (0, 0.78, 0.035)], 0.0035, "shaft", n=6)
rod([(0, -0.006, 0), (0, 0.006, 0)], 0.0055, "nock", n=6)
for t in (math.pi / 2, math.pi / 2 + 2.09, math.pi / 2 + 4.19):
    o = np.array([math.cos(t), 0, math.sin(t)]) * 0.008    # small and tight to the shaft: wide vanes were drawn as a
    a, b = P(0, 0.02, 0.001), P(0, 0.11, 0.005)              # sheaf of extra arrows
    s._add([(a, b, b + P(*o) * 0.6), (a, b + P(*o) * 0.6, a + P(*o))], "fletch")
# the left hand closed round the grip (the arrow rests on it); the left sleeve going back and down
ball((0.0, 0.18, -0.03), 0.045, 0.04, 0.055, "skin")
rod([(-0.03, 0.15, -0.07), (-0.12, -0.02, -0.32)], [0.035, 0.045], "sleeve")
# the right hand behind the string, its back toward the camera; three fingers resting on the nock (one above, two
# below), not drawing; thumb relaxed, little finger folded
ball((0.018, -0.062, -0.012), 0.022, 0.042, 0.048, "skin")                   # palm and back of the hand
for z in (0.019, -0.012, -0.04):   # each finger hooked round the string, its tip curled in behind it
    rod([(0.018, -0.036, z), (0.014, -0.012, z), (0.003, 0.004, z - 0.003), (-0.008, -0.002, z - 0.006)],
        [0.0088, 0.0082, 0.0075, 0.007], "skin")
ball((0.016, -0.04, -0.064), 0.011, 0.016, 0.01, "skin")                    # the little finger, folded
rod([(0.03, -0.07, -0.035), (0.032, -0.045, -0.06), (0.026, -0.028, -0.07)], [0.011, 0.009, 0.008], "skin")   # thumb
rod([(0.022, -0.1, -0.02), (0.04, -0.165, -0.055)], [0.026, 0.027], "skin")  # the bare wrist, where the hairs stand
rod([(0.044, -0.175, -0.06), (0.05, -0.19, -0.068)], 0.047, "sleeve")       # the cuff
rod([(0.05, -0.19, -0.068), (0.16, -0.5, -0.3)], [0.043, 0.05], "sleeve")   # the coat sleeve, out of frame

CAMS = {  # low and to his right, the forearm across the frame (from behind the hand, the sleeve ran into the lens)
 "a": ((0.36, -0.06, -0.24), (0.0, -0.04, 0.0), 40),
 "b": ((0.30, 0.10, -0.26), (0.0, -0.03, 0.0), 40),
 "c": ((0.38, -0.18, -0.20), (0.0, -0.02, 0.01), 38),
 "c2": ((0.34, -0.15, -0.21), (0.0, -0.03, 0.0), 34),
 "c3": ((0.35, -0.2, -0.21), (0.0, -0.065, 0.0), 36),   # chosen: the cuff and the bare wrist in frame
 "d": ((0.26, 0.02, -0.32), (0.0, -0.03, 0.02), 44),
}
which = sys.argv[2] if len(sys.argv) > 2 else "c3"
cp, ct, fov = CAMS[which]
out = render(s, 832, 1216, cam=(cp, ct), fov=fov, sun=(0.5, -0.6, 0.6), near=0.03)
for k in ("clay", "depth", "edges"):
    out[k].save(os.path.join(OUT, f"hand-{k}.png"))
from PIL import Image
Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "hand-mats.png"))
# colour guide: his card's colours (fair skin, the earth-brown coat as in panel 4), and behind, out of focus, the
# Westwood's bare branches and a dark pine painted into the sky (they are too far to model at this scale)
from PIL import ImageDraw, ImageFilter
cols = {"skin": (200, 160, 132), "sleeve": (112, 80, 56), "wood": (118, 84, 52), "string": (150, 140, 120),
        "shaft": (160, 128, 86), "nock": (40, 36, 32), "fletch": (160, 158, 152)}
pnt = westwood.paint(out, NAMES, MATS, extra=cols, haze=0.0)
sky = np.asarray(out["mats"]) == NAMES.index("sky")
bg = Image.new("RGB", (832, 1216), westwood.COLOURS["sky"]); d = ImageDraw.Draw(bg); rb = np.random.default_rng(5)
d.polygon([(600, 1216), (690, 330), (780, 1216)], fill=(70, 80, 72))                   # a dark pine, far right
def branch(x, y, ang, ln, wd, depth):
    if depth == 0 or wd < 1: return
    x2, y2 = x + ln * math.cos(ang), y - ln * math.sin(ang)
    d.line([(x, y), (x2, y2)], fill=(104, 92, 80), width=int(wd))
    for _ in range(2):
        branch(x2, y2, ang + rb.uniform(-0.7, 0.7), ln * rb.uniform(0.55, 0.8), wd * 0.6, depth - 1)
for x0 in (40, 260, 470, 720):                                                      # bare trees rising from below
    branch(x0 + rb.uniform(-30, 30), 1216, math.pi / 2 + rb.uniform(-0.25, 0.25), rb.uniform(300, 420), 26, 6)
bg = bg.filter(ImageFilter.GaussianBlur(9))
pa = np.asarray(pnt).copy(); pa[sky] = np.asarray(bg)[sky]
Image.fromarray(pa).filter(ImageFilter.GaussianBlur(1.2)).save(os.path.join(OUT, "hand-paint.png"))
print("saved hand-clay/depth/edges/mats/paint.png", flush=True)
