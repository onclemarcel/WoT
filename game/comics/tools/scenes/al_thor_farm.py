"""The al'Thor farm in the Westwood, blocked out from EotW Ch. 5 (layout) and Ch. 1 and 6 (the roads).
Run with ComfyUI's venv python: python -I al_thor_farm.py <out_dir> [view ...]
Views: plan (top-down, labelled), eagle (beat 1: high above the Westwood, looking north),
travellers (the eagle view zoomed 21x on Rand, Tam, Bela and the cart, for their region repaint),
road (panel 3: a few metres up, looking east along the Quarry Road), roadtrav (that view zoomed 8x on the travellers),
front (panel 4: eye level, ahead of the group, looking back west; with the rider far behind),
back (panel 6: over Rand's shoulder, looking back west down the road at the rider some 30 m behind),
obj (the scene as OBJ + cameras.json, for Blender: tools/blender/blockout_to_blend.py).
Everything the text leaves open (sizes, distances, the lane) is a game choice; see locations/al-thor-farm/look.md."""
import math, os, sys
import numpy as np
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from blockout import Scene, render, plan, MATS, NAMES
import westwood
from westwood import Westwood

OUT = sys.argv[1]; VIEWS = sys.argv[2:] or ["plan", "eagle"]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
W = Westwood(seed=22)   # which kind of tree stands where (locations/westwood/look.md). Seed 22: pines on 25% of the
                        # land and 24% along the road in the road view, none within 20 m of the road camera (some
                        # seeds gave 40-50% there: a pine forest)

# --- the land -----------------------------------------------------------------------------------
QUARRY_ROAD = [(-900, -110), (-400, -95), (-200, -80), (-60, -78), (26, -72), (120, -62), (260, -70), (500, -50), (1200, -30)]
LANE = [(4, -6), (8, -30), (18, -52), (26, -72)]           # the text never shows it: Rand cuts through the woods in Ch. 6
CLEARING = dict(cx=14, cy=0, rx=78, ry=56)

def seg_dist(px, py, pts):
    d = np.inf
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        vx, vy = bx - ax, by - ay
        t = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.minimum(d, np.hypot(px - ax - t * vx, py - ay - t * vy))
    return d

NOISE = rng.random((500, 500))                              # canopy bumps: one value per 5 m, about a crown
def canopy_noise(x, y):
    return map_coordinates(NOISE, [[(y + 1250) / 5.0], [(x + 1250) / 5.0]], order=1, mode="wrap")[0]

def in_clearing(x, y):
    a = math.atan2(y - CLEARING["cy"], x - CLEARING["cx"])
    wob = 1 + 0.08 * math.sin(3 * a) + 0.05 * math.sin(7 * a + 1)
    return ((x - CLEARING["cx"]) / CLEARING["rx"]) ** 2 + ((y - CLEARING["cy"]) / CLEARING["ry"]) ** 2 < wob ** 2

def open_ground(x, y):
    return in_clearing(x, y) or seg_dist(x, y, QUARRY_ROAD) < 7.0 or seg_dist(x, y, LANE) < 1.6   # track plus brambly verges; the lane is a thin path, almost hidden

def terrain(x, y):
    return -0.008 * x + 1.5 * math.sin(x / 140) * math.cos(y / 110)   # the land slopes gently down to the east

# Road views stand among the trees: there the canopy surface would be a cliff, so near the road east of the lane it
# gives way to real trunks (planted below). Other views keep the surface: their guides do not change.
SEQ7 = [v for v in ("p7a", "p7b", "p7c") if v in VIEWS]    # panels 7A-7C: the moments after panel 6, same scene
assert len(SEQ7) + ("back" in VIEWS) <= 1, "render back, p7a, p7b and p7c in separate runs"
ROAD_VIEW = any(v in VIEWS for v in ("road", "roadtrav", "front", "back")) or bool(SEQ7)
BACK_VIEW = "back" in VIEWS or bool(SEQ7)                    # panel 6: Rand looking back, the rider close; and 7A-7C
FRONT_VIEW = "front" in VIEWS or BACK_VIEW                  # panels 4 and 6 look back west: the wood west of x 20 too
def in_road_wood(x, y):
    return ROAD_VIEW and (-160 if FRONT_VIEW else 20) <= x <= 420 and seg_dist(x, y, QUARRY_ROAD) < 48

def height(x, y):
    z = terrain(x, y)
    if open_ground(x, y) or in_road_wood(x, y): return z
    return z + 11 + 7 * canopy_noise(x, y)   # the Westwood as a canopy surface

FIELDS = [(30, 86, -42, -6), (30, 86, 0, 38)]
def material(x, y):
    if seg_dist(x, y, QUARRY_ROAD) < 3.0: return "road"
    if in_road_wood(x, y) and not open_ground(x, y):                     # the forest floor under the trunks,
        return "snow" if W.snow(x, y) else "ground"                      # old snow only deep in the pine clumps
    if seg_dist(x, y, LANE) < 0.9: return "lane"
    if not open_ground(x, y): return W.canopy(x, y)                     # bare crowns, pine clumps, pale dead crowns
    if any(a <= x <= b and c <= y <= d for a, b, c, d in FIELDS): return "field"
    if -19 <= x <= -1 and 9 <= y <= 18: return "garden"
    if -6 <= x <= 26 and -10 <= y <= 6: return "yard"
    return "ground"

s = Scene()
s.obj = "terrain"
s.ground(-160, 260, -180, 140, 3, height, material)         # fine grid around the farm
def ring(step, x0, x1, y0, y1, hole, drop):
    """Ground cells of one size over a rectangle, leaving a hole for the finer grid (overlapped by one cell)."""
    hx0, hx1, hy0, hy1 = hole
    fn = lambda x, y: height(x, y) - drop                   # a little lower, so it fills the seam from below
    for gx in np.arange(x0, x1, step):
        for gy in np.arange(y0, y1, step):
            if hx0 + step <= gx and gx + step <= hx1 - step and hy0 + step <= gy and gy + step <= hy1 - step: continue
            s.ground(gx, gx + step, gy, gy + step, step, fn, material)
ring(6, -400, 800, -420, 460, (-160, 260, -180, 140), 0.6)  # mid forest, still bumpy
ring(30, -1500, 1800, -1300, 1300, (-400, 800, -420, 460), 1.5)   # far forest, out at the haze

def z0(x, y): return terrain(x, y)

# trees along the edges of the clearing and the roads, for real silhouettes
s.obj = "edge trees"
for _ in range(2600):
    x, y = rng.uniform(-160, 260), rng.uniform(-180, 140)
    if open_ground(x, y) or in_road_wood(x, y): continue     # (road views plant their own trees there)
    near_road = min(seg_dist(x, y, QUARRY_ROAD) - 7.0, seg_dist(x, y, LANE) - 1.6) < 5
    near_clearing = in_clearing((x - CLEARING["cx"]) * 0.88 + CLEARING["cx"], (y - CLEARING["cy"]) * 0.86 + CLEARING["cy"])
    if not (near_road or near_clearing): continue             # deeper in, the canopy surface stands for the trees
    g = z0(x, y); hgt, u, r, cx, cy = rng.uniform(9, 16), rng.random(), rng.uniform(0.3, 0.5), rng.uniform(3.5, 5.5), rng.uniform(3.5, 5.5)
    k = W.kind(x, y, u)
    if k == "pine": westwood.pine(s, x, y, g, hgt)
    elif k == "snag":                                         # dead: pale trunk, a thin pale crown of dead branches
        westwood.snag(s, x, y, g, hgt, r); s.blob((x, y, g + hgt * 0.5), cx * 0.5, cy * 0.5, hgt * 0.15, "snag", n=6, m=3)
    else:
        s.cylinder((x, y, g), r, hgt * 0.6, "trunk", n=5, top=False)
        s.blob((x, y, g + hgt * 0.7), cx, cy, hgt * 0.35, "crown", n=6, m=4)

# the Quarry Road's own dressing (Ch. 1: a "rock-strewn track"; bare trees close on both sides), east of the lane,
# for the road views. Kept off the travellers' footprint, so their eagle-view guides stay as they were.
s.obj = "road verge trees"
rr = np.random.default_rng(21)
def road_at(x):
    i = max(k for k in range(len(QUARRY_ROAD) - 1) if QUARRY_ROAD[k][0] <= x)
    (ax, ay), (bx, by) = QUARRY_ROAD[i], QUARRY_ROAD[i + 1]
    nx, ny = -(by - ay), (bx - ax); nl = math.hypot(nx, ny)
    return ay + (x - ax) / (bx - ax) * (by - ay), nx / nl, ny / nl
def tree(px, py, hgt, u, g=None):                    # the kind comes from the Westwood's clumps
    westwood.tree(s, W.kind(px, py, u), px, py, terrain(px, py), hgt, (g or rr).uniform(0.18, 0.4))
for x in np.arange(28, 420 if ROAD_VIEW else 262, 2.2):   # the verges (also in the eagle view, to x 262)
    for side in (-1, 1):
        if rr.random() < 0.45: continue
        cy, nx, ny = road_at(x); off = side * rr.uniform(4.3, 6.8)
        tree(x + off * nx + rr.uniform(-0.8, 0.8), cy + off * ny, rr.uniform(8, 15), rr.random())
if ROAD_VIEW:                                        # the wood behind them, for road views only
    n = 0
    while n < 1700:
        x = rr.uniform(20, 420); cy, nx, ny = road_at(min(max(x, 26.01), 1199))
        off = rr.choice((-1, 1)) * rr.uniform(7.2, 46); px, py = x + off * nx, cy + off * ny
        if not W.is_clump(px, py) and rr.random() < 0.35: continue   # the clumps stand tighter than the bare wood
        tree(px, py, rr.uniform(9, 17), rr.random()); n += 1
    s.obj = "outcrops"                               # Ch. 1: brown webs of last year's bramble over stone outcrops
    for _ in range(80):
        x = rr.uniform(24, 262); cy, nx, ny = road_at(x)
        off = rr.choice((-1, 1)) * rr.uniform(6.5, 40); px, py = x + off * nx, cy + off * ny
        r = rr.uniform(0.8, 2.2); g = terrain(px, py)
        s.blob((px, py, g), r * 1.3, r, r * 0.55, "stone", n=8, m=4)
        if rr.random() < 0.6:
            s.blob((px + rr.uniform(-0.4, 0.4), py + rr.uniform(-0.4, 0.4), g + r * 0.15), r * 1.25, r * 1.05, r * 0.5, "bramble", n=8, m=4)
if FRONT_VIEW:   # west of x 20, for panel 4 only, with its own generator: the trees east of it stay as they were
    rw = np.random.default_rng(23)
    for x in np.arange(-160, 28, 2.2):
        for side in (-1, 1):
            if rw.random() < 0.45: continue
            cy, nx, ny = road_at(max(x, -899)); off = side * rw.uniform(4.3, 6.8)
            px, py = x + off * nx + rw.uniform(-0.8, 0.8), cy + off * ny
            if seg_dist(px, py, LANE) > 2.5: tree(px, py, rw.uniform(8, 15), rw.random(), rw)
    n = 0
    while n < 1300:
        x = rw.uniform(-160, 20); cy, nx, ny = road_at(max(x, -899))
        off = rw.choice((-1, 1)) * rw.uniform(7.2, 46); px, py = x + off * nx, cy + off * ny
        if open_ground(px, py) or (not W.is_clump(px, py) and rw.random() < 0.35): continue
        tree(px, py, rw.uniform(9, 17), rw.random(), rw); n += 1
    for _ in range(60):
        x = rw.uniform(-160, 26); y = road_at(max(x, -899))[0] + rw.uniform(-3.2, 3.2)
        r = rw.uniform(0.12, 0.45); s.blob((x, y, terrain(x, y) + r * 0.3), r * 1.3, r, r * 0.6, "stone", n=6, m=3)
s.obj = "road stones"
for _ in range(140):
    x = rr.uniform(28, 262); y = road_at(x)[0] + rr.uniform(-3.2, 3.2)
    if abs(x - 75) < 9 and abs(y + 65) < 6: continue                                        # the travellers' spot
    r = rr.uniform(0.12, 0.45); s.blob((x, y, terrain(x, y) + r * 0.3), r * 1.3, r, r * 0.6, "stone", n=6, m=3)

# --- the farm (Ch. 5) -----------------------------------------------------------------------------
def at(x, y): return (x, y, z0(x, y))
s.obj = "house"
s.house(at(-10, 4), (13, 7), 2.7, 4.6)                       # one floor, a neat rectangle; steep thatch over an attic
s.label("house", (-8, 7, 0))
s.obj = "woodpiles"
s.box(at(-17.1, 4), (1.2, 6.5, 2.7), mat="wood")             # woodpiles to the eaves against the side of the house
s.label("woodpiles", (-17.5, 4, 0))
s.label("vegetable garden", (-10, 14, 0))
s.obj = "barn"
s.house(at(18, 11), (18, 9), 4.2, 4.6)                       # barn: Bela's stall, the cow
s.label("barn", (18, 11, 0))
s.obj = "sheep pen"
for c, sz in (((12, -9), (14, 0.6, 1.3)), ((12, -19), (14, 0.6, 1.3)), ((5.3, -14), (0.6, 10, 1.3)), ((18.7, -14), (0.6, 10, 1.3))):
    s.box(at(*c), sz, mat="stone")                           # the stone sheep pen
s.label("stone sheep pen", (12, -14, 0))
s.obj = "shearing shed"
for px, py in ((22.5, -12), (27.5, -12), (22.5, -16), (27.5, -16)):
    s.cylinder(at(px, py), 0.15, 2.5, "wood", n=5)           # open shearing shed: posts and a roof
s.gable((25, -14, z0(25, -14) + 2.5), (5, 4), 1.2, mat="thatch")
s.label("shearing shed", (25, -14, 0))
s.obj = "dipping trough"
s.box(at(25, -20), (3, 0.9, 0.7), mat="stone")               # stone dipping trough
s.label("dipping trough", (25, -20, 0))
s.obj = "curing shed"
s.cylinder(at(40, 44), 3.0, 1.5, "wall", n=12)               # curing shed: a tall tight-walled cone, by the fields
s.cone((40, 44, z0(40, 44) + 1.5), 3.2, 9.5, "thatch", n=12)
s.label("curing shed (tabac)", (40, 44, 0))
s.obj = "smokehouse"
s.house(at(-24, -8), (3.2, 3.2), 2.2, 1.6)                   # smokehouse
s.label("smokehouse", (-24, -8, 0))
s.obj = "well"
s.cylinder(at(4, -2), 0.8, 0.9, "stone")                     # well
s.label("well", (4, -2, 0))
s.label("farmyard", (8, 0, 0))
s.obj = "hedges"
for (a, b, c, d) in FIELDS:                                  # hedges round the fields (a choice: the text is silent)
    for p, sz in ((((a + b) / 2, c), (b - a, 1.0, 1.2)), (((a + b) / 2, d), (b - a, 1.0, 1.2)), ((a, (c + d) / 2), (1.0, d - c, 1.2)), ((b, (c + d) / 2), (1.0, d - c, 1.2))):
        s.box(at(*p), sz, mat="hedge")
s.label("fields", (58, 16, 0)); s.label("fields", (58, -24, 0))
s.label("lane to the Quarry Road", (12, -40, 0))
s.label("Quarry Road (to Emond's Field, east)", (110, -76, 0))

# --- the travellers, walking east on the Quarry Road (Ch. 1) ---------------------------------------
# Tam walks on the far (north) side of Bela, Rand on the near side; the cold wind comes from the north.
SUN = (0.7, -0.4, 0.35)                                       # towards the sun: low in the south-east, morning
X, Y = 75.0, -65.0; yaw = 6                                  # road heading near there, degrees from east
# (Dec 31, user: the cart follows the road in every view.) In panel 3 the painted road (p03-road-s1) leans left where
# they walk, so the group follows that lean: turned 10 degrees left of the block-out road, seen from behind and a little
# from the right. Straight from behind, Bela's rump between the two men was painted as a third man, every time
if "roadtrav" in VIEWS: yaw = 16
def local(dx, dy):
    a = math.radians(yaw); return X + dx * math.cos(a) - dy * math.sin(a), Y + dx * math.sin(a) + dy * math.cos(a)
def put(dx, dy, z, size, mat):                               # a box at local (dx, dy), base z above the road
    x, y = local(dx, dy); s.box((x, y, z0(x, y) + z), size, yaw, mat)
def wheel(dx, dy, r=0.55, n=12):                             # a disc in the vertical plane along the road
    x, y = local(dx, dy); g = z0(x, y); a = math.radians(yaw)
    ring = [(x + r * math.cos(t) * math.cos(a), y + r * math.cos(t) * math.sin(a), g + r + r * math.sin(t))
            for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    s._add([((x, y, g + r), ring[i], ring[(i + 1) % n]) for i in range(n)], "wood")
def ell(dx, dy, z, rx, ry, rz, mat, n=12, m=8):              # an ellipsoid centred at local (dx, dy), z above the road
    x, y = local(dx, dy); s.blob((x, y, z0(x, y) + z), rx, ry, rz, mat, n=n, m=m)
def stick(pts, w, mat):                                      # a thin square rod through local (dx, dy, z) points
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        (gx, gy), (hx, hy) = local(ax, ay), local(bx, by)
        A = np.array([gx, gy, z0(gx, gy) + az]); B = np.array([hx, hy, z0(hx, hy) + bz])
        d = (B - A) / np.linalg.norm(B - A); u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0, 0))
        u = u / np.linalg.norm(u) * w / 2; v = np.cross(d, u)
        c = [u + v, -u + v, -u - v, u - v]
        for i in range(4):
            j = (i + 1) % 4
            s._add([(A + c[i], B + c[i], B + c[j]), (A + c[i], B + c[j], A + c[j])], mat)
first = len(s.tris)
# Bela: plain, stout, shaggy brown, smaller than a riding horse; head carried low, she plods.
# Round shapes, not boxes: from above a box reads as a cart.
s.obj = "Bela"
ell(0, 0, 1.12, 0.95, 0.36, 0.36, "bela")                               # barrel of the body
ell(0.95, 0, 1.24, 0.38, 0.16, 0.24, "bela")                            # neck, sloping down, no higher than her back
                                                                         # (above it, from behind, it was read as a head)
for ly in (-0.16, 0.16): ell(-0.68, ly, 1.16, 0.32, 0.2, 0.31, "bela")   # the two haunches: from behind, a horse's rump
                                                                         # is split by the tail, not one round dome
ell(1.38, 0, 1.08, 0.3, 0.12, 0.14, "bela")                             # head, low
ell(-1.0, 0, 1.0, 0.1, 0.08, 0.4, "bela_dark")                         # tail, dark: from behind, the tail between the
                                                                         # shafts says "horse" (Dec 31: her plain rump
                                                                         # was painted as a man sitting on the cart)
for ly in (-0.07, 0.07):                                                 # ears
    ex, ey = local(1.22, ly); s.cone((ex, ey, z0(ex, ey) + 1.18), 0.04, 0.14, "bela", n=5)
for lx in ((-0.62, 0.62) if not BACK_VIEW else ()):           # (the back views give her round legs, with the harness)
    for ly in (-0.2, 0.2): put(lx, ly, 0, (0.13, 0.13, 0.85), "bela")
s.obj = "cart"
for ly in (-0.46, 0.46): put(-0.2, ly, 0.9, (2.3, 0.06, 0.06), "wood")  # shafts
put(-2.6, 0, 0.62, (2.0, 1.4, 0.12), "cart")                            # cart bed
for ly in (-0.72, 0.72): put(-2.6, ly, 0.7, (2.0, 0.06, 0.35), "cart")   # low sides
for ly in (-0.78, 0.78): wheel(-2.6, ly)
# the load (objects/tam-cart/look.md, Ch. 1): eight cider barrels lying on their sides across the bed, four rows of two,
# and the two small brandy casks lying low in the groove between the middle rows (on the front corners, from behind
# they read as two heads; in the middle they hid Bela's rump).
# Lying, the load stays below Bela's back (Dec 31: standing, it hid her from behind)
for i in range(4):
    for ly in (-0.33, 0.33): ell(-3.35 + i * 0.47, ly, 0.97, 0.22, 0.3, 0.22, "barrel", n=10, m=6)
for ly in (-0.33, 0.33): ell(-2.65, ly, 1.22, 0.15, 0.2, 0.15, "barrel", n=8, m=5)
if BACK_VIEW:
    # Bela's harness (panel 7C: Rand's hand reaches for it; seen in 6 too): a collar round the base of her neck; the
    # traces from the collar back along her flanks, over the barrel's curve, to the shafts; a backband over her back
    # holding the shafts up, and a girth under her belly. Leather, dark brown
    def lrod(pts, r, mat, n=8):                                  # a round tube through local (dx, dy, z) points
        W_ = [np.array([*local(a, b), z0(*local(a, b)) + c]) for a, b, c in pts]
        for A, B in zip(W_, W_[1:]):
            d = (B - A) / np.linalg.norm(B - A); u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0, 0))
            u /= np.linalg.norm(u); v = np.cross(d, u)
            ring = lambda C: [C + r * (math.cos(q) * u + math.sin(q) * v) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
            a_, b_ = ring(A), ring(B)
            s._add([tri for i in range(n) for tri in ((a_[i], b_[i], b_[(i + 1) % n]), (a_[i], b_[(i + 1) % n], a_[(i + 1) % n]))], mat)
    s.obj = "harness"
    th = np.linspace(0, 2 * math.pi, 19)
    lrod([(0.66 + 0.09 * math.sin(q), 0.21 * math.cos(q), 1.24 + 0.27 * math.sin(q)) for q in th], 0.045, "harness")   # collar
    for sg in (-1, 1):
        lrod([(0.6, sg * 0.23, 1.1), (0.3, sg * 0.37, 1.05), (-0.2, sg * 0.42, 0.98), (-0.6, sg * 0.46, 0.92)], 0.018, "harness")
    lrod([(-0.1, sg * 0.4, 0.92) for sg in (-1,)] + [(-0.1, -0.36, 1.2), (-0.1, 0.0, 1.5), (-0.1, 0.36, 1.2), (-0.1, 0.4, 0.92)], 0.03, "harness")
    lrod([(-0.1, -0.36, 1.05), (-0.1, -0.2, 0.8), (-0.1, 0.2, 0.8), (-0.1, 0.36, 1.05)], 0.025, "harness")   # girth
    # her legs, round and tapered, with knees, fetlocks and dark hooves (seen close in 7C, the boxes read as posts);
    # walking: the near fore leg forward, the far one back, the hind legs the other way
    s.obj = "Bela"
    for lx, ly, st in ((0.62, -0.2, 0.12), (0.62, 0.2, -0.08), (-0.62, -0.2, -0.1), (-0.62, 0.2, 0.1)):
        hind = lx < 0
        lrod([(lx, ly, 0.98), (lx + (-0.06 if hind else 0.02) + 0.3 * st, ly, 0.52), (lx + 0.8 * st, ly, 0.2), (lx + st, ly, 0.06)],
             0.07 if not hind else 0.08, "bela")
        ell(lx + st, ly, 0.05, 0.065, 0.06, 0.06, "bela_dark", n=8, m=5)
# Rand, a head taller, hunched, clutching his cloak closed; Tam upright, his cloak flapping "like a banner"
# (Ch. 1), blown south over Bela's back by the north wind
def sheet(fn, nu, nv, mat):                                   # a surface through local (dx, dy, z) = fn(u, v)
    P = [[fn(u, v) for u in np.linspace(0, 1, nu)] for v in np.linspace(0, 1, nv)]
    W_ = [[(lambda q: np.array([*local(q[0], q[1]), z0(*local(q[0], q[1])) + q[2]]))(q) for q in row] for row in P]
    for a in range(nv - 1):
        for b in range(nu - 1):
            s._add([(W_[a][b], W_[a][b + 1], W_[a + 1][b + 1]), (W_[a][b], W_[a + 1][b + 1], W_[a + 1][b])], mat)
s.obj = "Rand"
if BACK_VIEW:
    # panel 6 (Jan 1, user, second notes): Rand keeps panel 5's pose, the same figure (rand_figure.py: the bow at
    # brace in his right hand, held low across his body, his left fingers on the string at the nock, the arrow nocked);
    # only his head turns, to his left, toward the rider behind the cart: not too far, the nose inside the shoulder's
    # outline. He faces the camera (east, the way they walk), on the image left. The north wind blows his cloak round
    # his right side and out to the south (the image left)
    from rand_figure import build
    RX, RY = 0.6, -1.1
    CH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    HEADS = os.path.join(CH, "characters", "rand")
    HEAD_YAW, HEAD_PITCH = -70, 6                                 # to his left; up a little, toward the rider's hood
    # (Jan 1, user, third notes) the left hand from MPFB, as panel 5's last version (hands2 had three fingers and no
    # hand), and the MPFB head, with eyes, brows, mouth and ears (panel 5's egg head was misread)
    # 7B: the same figure, the face frightened (MPFB lids wide open, the jaw dropped a little: poses/head-rand-fear.json).
    # The north wind blows his hair to his right (south), as it blows the cloak
    fig = Scene(); J = build(fig, head_yaw=HEAD_YAW, head_pitch=HEAD_PITCH, hands="hands3", cloak="shoulders",
                             hand_npz=os.path.join(HEADS, "hand-hook-draw.npz"),   # (the bow centred: poses/hand-hook-draw.json)
                             head=os.path.join(HEADS, "head-rand-fear.npz" if "p7b" in VIEWS else "head-rand.npz"),
                             wind=(1.0, 0.0, 0.0), bow="centred")
    if "p7c" in VIEWS:
        # 7C: a moment later, he has lagged a step (he was looking back) and stumbles (rand_stumble.py): his right foot
        # strikes a rock, his left hand reaches for the trace of Bela's harness on her south flank and stops short
        from rand_stumble import build_stumble
        RX, RY = -0.9, -1.32                                       # (the fall: the trace 1.2 m ahead, 0.95 m to his left)
        # a fine patch of road round him: the renderer drops any triangle with a corner behind the camera, and under
        # this low camera whole 3 m ground cells went, leaving sky below the rock
        _g = local(RX, RY); _so = s.obj; s.obj = "terrain"
        s.ground(_g[0] - 3, _g[0] + 3, _g[1] - 3, _g[1] + 3, 0.25, lambda x, y: height(x, y) + 0.02, material)
        s.obj = _so
        TRACE = (0.3, -0.37, 1.05)                                 # a point of the trace (local dx, dy, z), below
        fig = Scene(); J = build_stumble(fig, head=os.path.join(HEADS, "head-rand-fear.npz"),
                                         hand_npz=os.path.join(HEADS, "hand-reach.npz"),
                                         reach_to=(RY - TRACE[1], TRACE[0] - RX, TRACE[2]))
    rz0 = z0(*local(RX, RY))
    fw = lambda q: np.array([*local(RX + q[1], RY - q[0]), rz0 + q[2]])   # his frame (x his right, y forward) to the world
    if "p7a" not in VIEWS:                                         # (7A is seen from his eyes: no Rand in it)
        for tri, m in zip(fig.tris, fig.mats):
            s.tris.append(np.array([fw(q) for q in tri])); s.mats.append(m); s.objs.append(s.obj)
    if not SEQ7:
        for ly, lx in ((-0.1, 0.12), (0.1, -0.1)): ell(RX + lx, RY + ly, 0.44, 0.09, 0.09, 0.46, "tunic")   # legs, mid-stride
    def cloak(u, v):                                              # in his frame: from behind the shoulders, blown to
        xr = -0.22 + 0.44 * u                                     # his right (south), wrapping forward, lifted
        sway = (0.85 + 0.15 * u) * v ** 0.9
        rip = (0.05 * math.sin(2 * math.pi * 2.5 * u) + 0.1 * math.sin(2 * math.pi * (1.4 * v + 0.2 * u))) * v
        x = xr + 0.3 * sway + 0.45 * sway ** 2
        y = -0.12 + 0.55 * sway * (1 - 0.5 * sway) - rip
        z = 1.6 - 1.05 * v + 0.85 * sway - 0.03 * abs(u - 0.5)
        if os.environ.get("CLOAK_WIND") == "1":
            # (Jan 2, user on the painted 6: the cloak blowing in the wind, the wind stressed.) The camera sees only some
            # 40 cm beside his right side: the cloak rises above his right shoulder and flaps out there, a wide band,
            # its upper edge (from the right shoulder) high, its lower edge from behind his left side, waves along it
            flap = (0.07 * math.sin(2 * math.pi * (1.7 * v - 0.35 * u)) + 0.03 * math.sin(2 * math.pi * (3.1 * v + u))) * v
            x = xr + 0.6 * v                                      # (at 0.95 v it left the frame before it rose)
            y = -0.08 + 0.18 * v - 0.5 * flap
            z = 1.58 + (0.55 * u - 0.35 * (1 - u)) * math.sqrt(v) + flap - 0.05 * (1 - v) * abs(u - 0.5)
        return (RX + y, RY - x, z)
    if not SEQ7 or "p7b" in VIEWS: sheet(cloak, 14, 12, "cloak")
else:
    s.obj = "Rand"
    ell(0.6, -1.1, 0.95, 0.24, 0.22, 0.82, "rand"); ell(0.66, -1.08, 1.8, 0.12, 0.12, 0.14, "skin")
    ell(0.61, -1.08, 1.83, 0.125, 0.13, 0.14, "hair_rand")                  # hair over the crown and the back of the head:
                                                                             # the face shows from the front only (Dec 31:
                                                                             # plain spheres were drawn as backs of heads)
    ell(0.62, -1.1, 1.52, 0.17, 0.34, 0.13, "rand")                          # shoulders: a round outline alone reads as a wheel
    # his bow (characters/rand/look.md, "Seen small"): in his hand at an angle, an arrow nocked; not upright like a staff
    # (no arrow: at panel size it cannot show, and the crossed lines were painted as a crossbow)
    stick([(1.05, -1.55, 0.45), (0.86, -1.47, 1.1), (0.58, -1.38, 1.8)], 0.05, "wood")
    # his hands (Dec 31, panel 4: without them the figures held nothing): one on the bow, one at his chest on the cloak
    stick([(0.62, -1.4, 1.5), (0.8, -1.5, 1.25), (0.86, -1.47, 1.1)], 0.09, "rand"); ell(0.86, -1.47, 1.1, 0.05, 0.05, 0.06, "skin")
    stick([(0.62, -0.84, 1.5), (0.8, -0.9, 1.3), (0.87, -1.02, 1.42)], 0.09, "rand"); ell(0.88, -1.02, 1.42, 0.05, 0.05, 0.06, "skin")
    stick([(0.44, -1.36, 0.68), (0.36, -1.32, 1.28)], 0.12, "wood")              # the quiver at his hip: a slim rod (an
                                                                                   # ellipsoid was painted as a shield)
s.obj = "Tam"
# a head shorter than Rand, square and wide, upright (characters/tam/look.md)
ell(0.4, 1.1, 0.82, 0.27, 0.27, 0.7, "tam"); ell(0.42, 1.1, 1.6, 0.12, 0.12, 0.14, "skin")
ell(0.37, 1.1, 1.63, 0.125, 0.13, 0.13, "hair_tam")                     # short grey hair, no hood (his card)
ell(0.42, 1.1, 1.36, 0.18, 0.38, 0.13, "tam")                            # broad shoulders
ell(0.12, 0.7, 1.18, 0.07, 0.42, 0.26, "tam") if "roadtrav" not in VIEWS else ell(0.15, 0.85, 1.25, 0.07, 0.26, 0.2, "tam")  # (from behind, the big oval became a shield)
                         # the cloak streaming out downwind: a thin
                                                                         # sheet behind him (a fat disc was drawn as a barrel
                                                                         # head-on, Dec 31)
# his broad-bladed spear, held upright as a walking staff: the blade is what tells it from Rand's bow
stick([(0.6, 1.36, 0.0), (0.6, 1.36, 2.2)], 0.05, "wood")
stick([(0.42, 1.44, 1.38), (0.52, 1.44, 1.22), (0.6, 1.36, 1.25)], 0.09, "tam"); ell(0.6, 1.36, 1.25, 0.05, 0.05, 0.07, "skin")   # his hand on it
bx, by = local(0.6, 1.36); bz = z0(bx, by) + 2.36                             # the blade: two flat cones tip to tip, a
s.cone((bx, by, bz), 0.07, 0.4, "iron", n=4); s.cone((bx, by, bz), 0.07, -0.1, "iron", n=4)     # leaf-shaped point
                                                     # (a thin ellipsoid became tines, a wide one a broom; a short
                                                     # wide diamond seen large became a lamp post's lantern)
# cast shadows: each traveller triangle flattened onto the road along the sun, 3 cm up
sd = np.asarray(SUN, float) / np.linalg.norm(SUN); g0 = z0(X, Y)
s.obj = "travellers shadows"
for t in s.tris[first:]:
    s._add([np.array([q - (q[2] - g0) / sd[2] * sd + (0, 0, 0.03) for q in t])], "shadow")
s.label("Rand, Tam, Bela, cart", (X, Y + 6, 0))
# the road view is the base for panel 3: without the travellers, who come in their own zoomed repaint (roadtrav). Left
# in, even painted over in road colour, their outlines in the guides became two walkers
assert not ("road" in VIEWS and "roadtrav" in VIEWS), "render road and roadtrav in separate runs"
if "road" in VIEWS:
    del s.tris[first:], s.mats[first:], s.objs[first:]

# --- the rider, panel 4 only: far back down the road, very faint in the mist (storyboard; characters/rider/look.md).
# The text has him "not more than twenty spans back" when Rand looks (panel 6); in panel 4 he is further, about 80 m
if FRONT_VIEW and not BACK_VIEW:
    s.obj = "rider"
    rx_ = X - 80; ry_ = road_at(rx_)[0] + 0.6; rg = terrain(rx_, ry_)
    s.blob((rx_, ry_, rg + 1.35), 1.0, 0.33, 0.38, "rider", n=10, m=6)            # the horse's body, along the road
    s.blob((rx_ + 1.05, ry_, rg + 1.75), 0.32, 0.14, 0.3, "rider", n=8, m=5)        # neck and head, low
    for lx in (-0.65, 0.65):
        for ly in (-0.18, 0.18): s.cylinder((rx_ + lx, ry_ + ly, rg), 0.07, 1.05, "rider", n=5)
    s.cone((rx_ - 0.05, ry_, rg + 1.15), 0.42, 1.45, "rider", n=10)                 # the man: a cloak to the boots
    s.blob((rx_ - 0.05, ry_, rg + 2.45), 0.17, 0.17, 0.22, "rider", n=8, m=5)       # the deep hood

# panel 6: seen clearly, a tall heavy horse walking toward them, head low, the rider upright, the cloak falling
# straight to the boot tops over the horse's flanks, the hood far forward. The text has him "not more than twenty spans
# back"; the panel (Jan 1, user) brings him a few spans behind the tail of the cart. Third notes: a little further and a
# little to the image left, in the middle of the road: 6.4 m behind the tail, 1 m south of Bela's line. There his
# horse's legs come down to the road in the gap between Rand and the cart (straight behind the cart, the high camera
# put his hooves on the bed's edge line, and he seemed to ride on the cart). RIDER="dx,dy" in front moves him
if BACK_VIEW:
    s.obj = "rider"
    RIDER = [float(v) for v in os.environ.get("RIDER", "-10,-1.0").split(",")]
    rx_, ry_ = local(*RIDER); rg = terrain(rx_, ry_)
    ha = math.radians(yaw)                                   # (Jan 1, user) coming straight at them, seen from the
    def RL(dx, dy=0.0):                                      # front. Head-on, a horse under a man read as a post: the
        return rx_ + dx * math.cos(ha) - dy * math.sin(ha), ry_ + dx * math.sin(ha) + dy * math.cos(ha)   # long face,
    R = lambda dx, dz, dy=0.0: np.array([*RL(dx, dy), rg + dz])                  # the ears and the neck must show
    def oblob(a, b, r, mat, n=10, m=7):                      # an ellipsoid from point a to point b, radius r across
        a, b = np.asarray(a, float), np.asarray(b, float); c = (a + b) / 2; ax = (b - a) / 2; L_ = np.linalg.norm(ax)
        e1 = ax / L_; e2 = np.cross(e1, (0, 0, 1.0) if abs(e1[2]) < 0.9 else (1.0, 0, 0)); e2 /= np.linalg.norm(e2)
        e3 = np.cross(e1, e2); P = {}
        for i_ in range(m + 1):
            th_ = math.pi * i_ / m
            for j_ in range(n):
                ph = 2 * math.pi * j_ / n
                P[i_, j_] = c + L_ * math.cos(th_) * e1 + r * math.sin(th_) * (math.cos(ph) * e2 + math.sin(ph) * e3)
        s._add([tri for i_ in range(m) for j_ in range(n) for tri in ((P[i_, j_], P[i_, (j_ + 1) % n], P[i_ + 1, (j_ + 1) % n]),
                                                                          (P[i_, j_], P[i_ + 1, (j_ + 1) % n], P[i_ + 1, j_]))], mat)
    s.blob(tuple(R(0, 1.38)), 0.95, 0.34, 0.36, "rider_horse", n=12, m=8)                     # the horse's barrel
    s.blob(tuple(R(0.72, 1.45)), 0.36, 0.33, 0.4, "rider_horse", n=10, m=6)                   # chest and shoulders, broad
    s.blob(tuple(R(-0.72, 1.42)), 0.34, 0.32, 0.34, "rider_horse", n=10, m=6)                 # quarters
    oblob(R(0.55, 1.6), R(1.12, 2.02), 0.19, "rider_horse")                                   # the neck, rising to the poll
    oblob(R(1.12, 2.05), R(1.42, 1.42), 0.11, "rider_horse")                                  # the long face, pointing down
    for ly in (-0.07, 0.07): s.cone((*RL(1.06, ly), rg + 2.1), 0.035, 0.16, "rider_horse", n=5)        # ears, pricked
    for lx, ly in ((0.66, -0.2), (0.7, 0.2), (-0.62, -0.18), (-0.7, 0.18)):
        s.cylinder((*RL(lx, ly), rg), 0.08, 1.12, "rider_horse", n=6)                        # legs
    s.blob(tuple(R(-0.95, 1.1)), 0.08, 0.07, 0.42, "rider_horse", n=6, m=5)                   # tail
    # the man (third notes, for 7A's close view): one long cloak from the shoulders to the boot tops, spread over the
    # horse's shoulders and flanks, in still vertical folds (the wind moves none of them); closed in front, no arm shows
    NF, NR = 48, 16                                                  # around, down
    def cloak_pt(k, j):
        q = 2 * math.pi * k / NF; v = j / (NR - 1)
        z = 2.47 - 1.42 * v                                          # from the neck (2.47 m) to the hem (1.05 m)
        ZS = [1.05, 1.65, 2.0, 2.3, 2.4, 2.47]                       # round shoulders, the arms inside, then spread
        ra = np.interp(z, ZS, [0.56, 0.5, 0.2, 0.15, 0.12, 0.07])   # over the horse's shoulders and flanks: along it
        rc = np.interp(z, ZS, [0.56, 0.5, 0.31, 0.27, 0.22, 0.09])  # and across
        fold = 1 + (0.02 + 0.07 * v) * math.sin(9 * q + 0.6) + 0.025 * v * math.sin(23 * q)
        return R(-0.04 + ra * fold * math.cos(q), z, rc * fold * math.sin(q))
    CP = [[cloak_pt(k, j) for k in range(NF)] for j in range(NR)]
    for j in range(NR - 1):
        for k in range(NF):
            k2 = (k + 1) % NF
            s._add([(CP[j][k], CP[j][k2], CP[j + 1][k2]), (CP[j][k], CP[j + 1][k2], CP[j + 1][k])], "rider")
    s._add([(R(-0.04, 2.47), CP[0][k], CP[0][(k + 1) % NF]) for k in range(NF)], "rider")   # the neck's top
    # the hood: deep, pulled far forward past the face, with an opening on its front; inside, a recess of darkness
    HC = R(0.0, 2.6); fwd = np.array([math.cos(ha), math.sin(ha), 0.0]); acr = np.array([-math.sin(ha), math.cos(ha), 0.0])
    up_ = np.array([0.0, 0.0, 1.0]); NH, MH = 20, 14
    def hood_pt(i, k, sc=1.0, back=0.0):
        th = math.pi * i / MH; ph = 2 * math.pi * k / NH
        f_, a_, z_ = math.cos(th), math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph)
        peak = 0.07 * max(0.0, z_) * max(0.0, f_)                     # the cowl's brow juts forward
        return HC + sc * ((0.19 * f_ + peak - back) * fwd + 0.145 * a_ * acr + (0.23 * z_ - 0.02 * f_) * up_)
    HP = {(i, k): hood_pt(i, k) for i in range(MH + 1) for k in range(NH)}
    def opening(p):                                                  # the face opening: front, a little low
        d = p - HC; f_, a_, z_ = d @ fwd, d @ acr, d @ up_
        return f_ > 0.08 and (a_ / 0.065) ** 2 + ((z_ + 0.05) / 0.1) ** 2 < 1   # (a wide clean oval read as a mask)
    for i in range(MH):
        for k in range(NH):
            k2 = (k + 1) % NH
            for tri in ((HP[i, k], HP[i, k2], HP[i + 1, k2]), (HP[i, k], HP[i + 1, k2], HP[i + 1, k])):
                if not opening(sum(tri) / 3): s._add([tri], "rider")
    s.blob(tuple(HC - 0.02 * fwd - 0.05 * up_), 0.1, 0.09, 0.13, "hood_in", n=14, m=9)   # the darkness inside

# tree crowns on the canopy surface, for the edge map (each about one crown across)
CROWNS = []
for gx in np.arange(-500, 900, 5.5):
    for gy in np.arange(-450, 520, 5.5):
        x, y = gx + rng.uniform(-2, 2), gy + rng.uniform(-2, 2)
        if not open_ground(x, y): CROWNS.append((x, y, height(x, y) + 0.5, rng.uniform(2.6, 4.2)))
print("triangles:", len(s.tris), "crowns:", len(CROWNS), flush=True)
CAMERAS = {   # pos, target, horizontal fov (degrees), frame size; win = a zoomed window of that frame
    "eagle": dict(pos=(44, -215, 330), target=(44, -26, 0), fov=52, size=(1344, 768)),
    "travellers": dict(pos=(44, -215, 330), target=(44, -26, 0), fov=52, size=(1344, 768), win=(764, 495, 812, 525), out=(1024, 640)),
    # panel 3: a few metres up, some 45 m behind the travellers, looking east along the Quarry Road
    "road": dict(pos=(30.3, -69.8, terrain(30.3, -69.8) + 7.0), target=(160, -56, terrain(160, -56) + 1.0), fov=55, size=(1216, 832)),
}
CAMERAS["roadtrav"] = dict(CAMERAS["road"], win=(540, 460, 680, 572), out=(1120, 896))   # the road view zoomed 8x on the travellers
# panel 4: eye level, 4.5 m ahead of the group, a little to Rand's (south) side, looking back west down the road. Nearly
# frontal, so the far rider shows in the gap between Rand and Bela, above the low load (further to the side, he hides
# behind Rand); the heads give the three-quarter view, each man watching his own side of the road (Ch. 1)
_c, _t = local(4.5, -0.6), local(-6.0, 0.45)
CAMERAS["front"] = dict(pos=(_c[0], _c[1], terrain(*_c) + 1.6), target=(_t[0], _t[1], terrain(*_t) + 1.45), fov=46, size=(832, 1216))
# panel 6 (Jan 1, user): 1.95 m in front of Rand, looking back west: Rand from the hip up on the image left, two thirds
# of the frame high; behind him on the right, the cart, and the rider over its tail, in the gap between Rand and Bela.
# A little north of Rand, so his face shows when he turns to look back. Second notes: the camera follows his gaze,
# higher up behind the cart: at 1.85 m, just above his eyes, tilted down 5 degrees, so the rider's hood rises above
# Rand's head; aimed 5.4 degrees south of the road
_c, _t = local(2.55, -0.75), local(-27.45, -3.59)
_h = terrain(*_c) + 1.85
CAMERAS["back"] = dict(pos=(_c[0], _c[1], _h), target=(_t[0], _t[1], _h - 30 * math.tan(math.radians(5.15))), fov=30, size=(832, 1216))
# panels 7A-7C (Jan 1, user: three quick action panels after 6)
if "p7a" in VIEWS:
    # 7A: Rand's view, from his eyes (panel 6's figure, head turned back), flat: a long lens on the rider's top half,
    # from the horse's face to the hood, filling the tall frame
    _e = fw(J["eye_mid"]); _t = R(0.12, 2.3); _d = np.linalg.norm(_t - _e)   # (aimed at 2.1 m, the horse's head
    _v = 2 * math.atan(0.7 / _d)                                              # filled half the frame)
    CAMERAS["p7a"] = dict(pos=tuple(_e), target=tuple(_t), fov=math.degrees(2 * math.atan(math.tan(_v / 2) * 608 / 1216)), size=(608, 1216))
if "p7b" in VIEWS:
    # 7B: close on his face, the frightened eyes: 0.6 m from it, 38 degrees from his gaze toward his front (his face
    # in three-quarter view, looking past the camera's right, toward the rider as in panel 6)
    _E = J["eye_mid"]; _yc = math.radians(HEAD_YAW + 38)
    _dir = np.array([math.sin(_yc), math.cos(_yc), 0.06])
    CAMERAS["p7b"] = dict(pos=tuple(fw(_E + 0.6 * _dir)), target=tuple(fw(_E + np.array([0, 0, -0.03]))), fov=28, size=(1024, 1024))
if "p7c" in VIEWS:
    # 7C (user, on the first 7C: tighter, Rand already falling): low, 1.45 m out on his right (the camera's side,
    # south), square to the fall: from the caught boot and the rock (left) along the plunging body to the hand short of
    # the harness (right); the frame turned 16 degrees clockwise, the plunge steeper (rendered larger, turned, cropped).
    # (The first camera, in front of him, looked up at a man standing by the mare; 16 more tried)
    _p, _q = fw(np.array([1.5, 0.3, 0.5])), fw(np.array([-0.3, 0.38, 0.78]))
    CAMERAS["p7c"] = dict(pos=tuple(_p), target=tuple(_q), fov=60, size=(1024, 1024), tilt=-16)
if "obj" in VIEWS:   # for Blender: tools/blender/blockout_to_blend.py
    import json
    s.to_obj(os.path.join(OUT, "al-thor-farm.obj"))
    json.dump(dict(cameras=CAMERAS, sun=SUN), open(os.path.join(OUT, "cameras.json"), "w"), indent=1)
    print("saved al-thor-farm.obj/.mtl, cameras.json", flush=True)
if "plan" in VIEWS:
    plan(s, 1200, 900, 30, -20, 300, os.path.join(OUT, "farm-plan.png"), "al'Thor farm, top-down (block-out)")
    print("saved farm-plan.png", flush=True)
if "eagle" in VIEWS:
    out = render(s, 1344, 768, cam=((44, -215, 330), (44, -26, 0)), fov=52, sun=(0.7, -0.4, 0.35), crowns=CROWNS)   # looking north: west left, east right
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"eagle-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "eagle-mats.png"))   # material index per pixel
    print("saved eagle-clay/depth/edges.png", flush=True)
if "road" in VIEWS:
    c = CAMERAS["road"]
    out = render(s, *c["size"], cam=(c["pos"], c["target"]), fov=c["fov"], sun=SUN, near=0.3)
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"road-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "road-mats.png"))
    # the colour guide for img2img: the Westwood's colours per kind of tree; the travellers in road colour, so the base
    # does not draw figures (they come in their own repaint)
    trav = {k: westwood.COLOURS["road"] for k in ("rand", "tam", "bela", "cart", "barrel", "wood", "iron", "shadow")}
    westwood.paint(out, NAMES, MATS, extra=trav, haze=0.85).save(os.path.join(OUT, "road-paint.png"))
    print("saved road-clay/depth/edges/mats/paint.png", flush=True)
if "front" in VIEWS:   # panel 4: the travellers in the base itself (a medium shot: big enough to be drawn as people)
    c = CAMERAS["front"]
    out = render(s, *c["size"], cam=(c["pos"], c["target"]), fov=c["fov"], sun=SUN, near=0.3)
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"front-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "front-mats.png"))
    # colour guide: the Westwood's colours, the travellers in their cards' "Seen small" colours, the rider black
    cols = {"rand": (128, 104, 76), "tam": (100, 78, 56), "bela": (104, 74, 50), "cart": (118, 104, 86),
            "barrel": (96, 70, 46), "wood": (92, 78, 62), "iron": (108, 110, 116), "rider": (26, 26, 28),
            "shadow": (104, 86, 66), "skin": (176, 136, 108), "hair_rand": (122, 62, 36), "hair_tam": (168, 166, 160),
            "bela_dark": (52, 38, 28)}
    westwood.paint(out, NAMES, MATS, extra=cols, haze=0.85).save(os.path.join(OUT, "front-paint.png"))
    print("saved front-clay/depth/edges/mats/paint.png", flush=True)
if "back" in VIEWS:   # panel 6: Rand from the hip up, looking back; the rider a few spans behind the cart
    c = CAMERAS["back"]
    out = render(s, *c["size"], cam=(c["pos"], c["target"]), fov=c["fov"], sun=SUN, near=0.3)
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"back-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "back-mats.png"))
    cols = {"rand": (128, 104, 76), "tam": (100, 78, 56), "bela": (104, 74, 50), "cart": (118, 104, 86),
            "barrel": (96, 70, 46), "wood": (92, 78, 62), "iron": (108, 110, 116), "rider": (22, 22, 24),
            "shadow": (104, 86, 66), "skin": (176, 136, 108), "hair_rand": (128, 70, 44), "hair_tam": (168, 166, 160),
            "bela_dark": (52, 38, 28), "tunic": (98, 70, 48), "cloak": (112, 80, 56), "rider_horse": (44, 42, 42)}
    # (Jan 2, painting version 2: the rider hazed like the trees came out pale grey-blue, his horse lost in the cloak;
    # he is dull black: a fifth of the haze, the horse a shade lighter than the cloak so its face and ears show)
    westwood.paint(out, NAMES, MATS, extra=cols, haze=0.5,                                  # clearer than panel 4
                   haze_by={"rider": 0.2, "rider_horse": 0.2, "hood_in": 0.1}).save(os.path.join(OUT, "back-paint.png"))
    print("saved back-clay/depth/edges/mats/paint.png", flush=True)
for v in SEQ7:   # panels 7A-7C
    c = CAMERAS[v]; w_, h_ = c["size"]; tilt = c.get("tilt", 0)
    if tilt:   # render a larger square with the same focal length, turn it, crop the middle
        big = int(math.ceil(w_ * 1.45)); fv = math.degrees(2 * math.atan(math.tan(math.radians(c["fov"]) / 2) * big / w_))
        out = render(s, big, big, cam=(c["pos"], c["target"]), fov=fv, sun=SUN, near=0.05)
        from PIL import Image
        box = ((big - w_) // 2, (big - h_) // 2, (big - w_) // 2 + w_, (big - h_) // 2 + h_)
        for k in ("clay", "depth", "edges"):
            out[k] = out[k].rotate(tilt, Image.BICUBIC).crop(box)
        out["mats"] = np.asarray(Image.fromarray(out["mats"].astype(np.uint8)).rotate(tilt, Image.NEAREST).crop(box))
    else:
        out = render(s, w_, h_, cam=(c["pos"], c["target"]), fov=c["fov"], sun=SUN, near=0.05)
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"{v}-{k}.png"))
    from PIL import Image
    Image.fromarray(np.asarray(out["mats"]).astype(np.uint8)).save(os.path.join(OUT, f"{v}-mats.png"))
    cols = {"rand": (128, 104, 76), "tam": (100, 78, 56), "bela": (104, 74, 50), "cart": (118, 104, 86),
            "barrel": (96, 70, 46), "wood": (92, 78, 62), "iron": (108, 110, 116), "rider": (22, 22, 24),
            "shadow": (104, 86, 66), "skin": (176, 136, 108), "hair_rand": (128, 70, 44), "hair_tam": (168, 166, 160),
            "bela_dark": (52, 38, 28), "tunic": (98, 70, 48), "cloak": (112, 80, 56), "rider_horse": (30, 30, 32),
            "lips": (170, 120, 100), "eye": (60, 52, 48), "brow": (104, 54, 32), "eye_white": (214, 208, 198),
            "hood_in": (8, 8, 9), "harness": (64, 44, 30), "boot": (58, 44, 32)}
    westwood.paint(out, NAMES, MATS, extra=cols, haze=0.5).save(os.path.join(OUT, f"{v}-paint.png"))
    print(f"saved {v}-clay/depth/edges/mats/paint.png", flush=True)
if "roadtrav" in VIEWS:   # pixel-exact 8x zoom of the road view on the travellers, for their region repaint
    c = CAMERAS["roadtrav"]
    out = render(s, *c["out"], cam=(c["pos"], c["target"]), fov=c["fov"], sun=SUN, near=0.3, win=(*c["win"], *c["size"]))
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"roadtrav-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "roadtrav-mats.png"))
    print("saved roadtrav-clay/depth/edges/mats.png", flush=True)
if "travellers" in VIEWS:   # pixel-exact 21x zoom of the eagle panel on the travellers (box 764,495 - 812,525)
    out = render(s, 1024, 640, cam=((44, -215, 330), (44, -26, 0)), fov=52, sun=SUN, crowns=CROWNS,
                 win=(764, 495, 812, 525, 1344, 768))
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"travellers-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "travellers-mats.png"))
    print("saved travellers-clay/depth/edges/mats.png", flush=True)
