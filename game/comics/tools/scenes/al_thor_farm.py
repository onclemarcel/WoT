"""The al'Thor farm in the Westwood, blocked out from EotW Ch. 5 (layout) and Ch. 1 and 6 (the roads).
Run with ComfyUI's venv python: python -I al_thor_farm.py <out_dir> [view ...]
Views: plan (top-down, labelled), eagle (beat 1: high above the Westwood, looking north),
travellers (the eagle view zoomed 21x on Rand, Tam, Bela and the cart, for their region repaint),
obj (the scene as OBJ + cameras.json, for Blender: tools/blender/blockout_to_blend.py).
Everything the text leaves open (sizes, distances, the lane) is a game choice; see locations/al-thor-farm/look.md."""
import math, os, sys
import numpy as np
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from blockout import Scene, render, plan

OUT = sys.argv[1]; VIEWS = sys.argv[2:] or ["plan", "eagle"]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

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

def height(x, y):
    z = terrain(x, y)
    return z if open_ground(x, y) else z + 11 + 7 * canopy_noise(x, y)   # the Westwood as a canopy surface

FIELDS = [(30, 86, -42, -6), (30, 86, 0, 38)]
def material(x, y):
    if seg_dist(x, y, QUARRY_ROAD) < 3.0: return "road"
    if seg_dist(x, y, LANE) < 0.9: return "lane"
    if not open_ground(x, y): return "crown"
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
    if open_ground(x, y): continue
    near_road = min(seg_dist(x, y, QUARRY_ROAD) - 7.0, seg_dist(x, y, LANE) - 1.6) < 5
    near_clearing = in_clearing((x - CLEARING["cx"]) * 0.88 + CLEARING["cx"], (y - CLEARING["cy"]) * 0.86 + CLEARING["cy"])
    if not (near_road or near_clearing): continue             # deeper in, the canopy surface stands for the trees
    g = z0(x, y); hgt = rng.uniform(9, 16)
    if rng.random() < 0.3:
        s.cylinder((x, y, g), 0.35, 3, "trunk", n=5, top=False); s.cone((x, y, g + 2), rng.uniform(2.5, 3.5), hgt, "pine", n=7)
    else:
        s.cylinder((x, y, g), rng.uniform(0.3, 0.5), hgt * 0.6, "trunk", n=5, top=False)
        s.blob((x, y, g + hgt * 0.7), rng.uniform(3.5, 5.5), rng.uniform(3.5, 5.5), hgt * 0.35, "crown", n=6, m=4)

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
first = len(s.tris)
# Bela: plain, stout, shaggy brown, smaller than a riding horse; head carried low, she plods.
# Round shapes, not boxes: from above a box reads as a cart.
s.obj = "Bela"
ell(0, 0, 1.12, 0.95, 0.36, 0.36, "bela")                               # barrel of the body
ell(0.95, 0, 1.3, 0.38, 0.16, 0.26, "bela")                             # neck, sloping down
ell(1.38, 0, 1.08, 0.3, 0.12, 0.14, "bela")                             # head, low
ell(-1.0, 0, 0.95, 0.12, 0.08, 0.35, "bela")                            # tail
for lx in (-0.62, 0.62):
    for ly in (-0.2, 0.2): put(lx, ly, 0, (0.13, 0.13, 0.85), "bela")
s.obj = "cart"
for ly in (-0.46, 0.46): put(-0.2, ly, 0.9, (2.3, 0.06, 0.06), "wood")  # shafts
put(-2.6, 0, 0.62, (2.0, 1.4, 0.12), "cart")                            # cart bed
for ly in (-0.72, 0.72): put(-2.6, ly, 0.7, (2.0, 0.06, 0.35), "cart")   # low sides
for ly in (-0.78, 0.78): wheel(-2.6, ly)
for i in range(3):
    for ly in (-0.34, 0.34):
        kx, ky = local(-3.25 + i * 0.65, ly); s.cylinder((kx, ky, z0(kx, ky) + 0.74), 0.3, 0.72, "barrel", n=10)
# Rand, a head taller, hunched, clutching his cloak closed; Tam upright, his cloak flapping "like a banner"
# (Ch. 1), blown south over Bela's back by the north wind
s.obj = "Rand"
ell(0.6, -1.1, 0.95, 0.24, 0.22, 0.82, "rand"); ell(0.66, -1.08, 1.8, 0.12, 0.12, 0.14, "rand")
ell(0.62, -1.1, 1.52, 0.17, 0.34, 0.13, "rand")                          # shoulders: a round outline alone reads as a wheel
put(0.75, -1.42, 0.15, (0.05, 0.05, 1.6), "wood")                       # his bow, held upright
s.obj = "Tam"
ell(0.4, 1.1, 0.9, 0.25, 0.25, 0.78, "tam"); ell(0.42, 1.1, 1.7, 0.12, 0.12, 0.14, "tam")
ell(0.2, 0.66, 1.25, 0.34, 0.42, 0.18, "tam")                           # the cloak streaming out downwind
# cast shadows: each traveller triangle flattened onto the road along the sun, 3 cm up
sd = np.asarray(SUN, float) / np.linalg.norm(SUN); g0 = z0(X, Y)
s.obj = "travellers shadows"
for t in s.tris[first:]:
    s._add([np.array([q - (q[2] - g0) / sd[2] * sd + (0, 0, 0.03) for q in t])], "shadow")
s.label("Rand, Tam, Bela, cart", (X, Y + 6, 0))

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
}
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
if "travellers" in VIEWS:   # pixel-exact 21x zoom of the eagle panel on the travellers (box 764,495 - 812,525)
    out = render(s, 1024, 640, cam=((44, -215, 330), (44, -26, 0)), fov=52, sun=SUN, crowns=CROWNS,
                 win=(764, 495, 812, 525, 1344, 768))
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"travellers-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "travellers-mats.png"))
    print("saved travellers-clay/depth/edges/mats.png", flush=True)
