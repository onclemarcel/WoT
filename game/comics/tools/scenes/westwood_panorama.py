"""The cold open (panel 1): the wind's path in EotW Ch. 1, first paragraph. Born below the cloud-capped Mountains of
Mist, it blows east over the Sand Hills (once the shore of a great ocean) and down into the Westwood.
Seen side-on from far to the south, looking north: west on the left, east on the right, so the wind crosses the
panel left to right. Distances are compressed for the picture (a game choice); the text gives none.
Run with ComfyUI's venv python: python -I westwood_panorama.py <out_dir> [view ...]   views: panorama, obj"""
import math, os, sys
import numpy as np
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from blockout import Scene, render, NAMES

OUT = sys.argv[1]; VIEWS = sys.argv[2:] or ["panorama"]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

# --- the land, in metres: x east, y north ------------------------------------------------------------
# Bands from west to east along the wind's path: the range (its axis slightly tilted, south-west to north-east, and
# only in the north: it ends before the camera), foothills, the Sand Hills, the Westwood (its edge nearly
# north-south). Seen from the south, they step left to right across the panel.
MOUNT_W = 3800           # half-width of the range
SAND_FROM = 2600         # the Sand Hills start this far east of the range's axis (m)

GRIDS = {k: rng.random((256, 256)) for k in (1, 2, 3, 4, 5)}
def noise(x, y, scale, k):
    """Smooth value noise, one random value per `scale` metres, wrapping."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); shape = x.shape
    v = map_coordinates(GRIDS[k], [y.ravel() / scale % 256, x.ravel() / scale % 256], order=3, mode="wrap")
    return v.reshape(shape) if shape else float(v[0])

def ridged(x, y):
    h = 0.0; amp = 1.0; tot = 0.0
    for scale, k in ((2600, 1), (1100, 2), (480, 3), (210, 4)):
        n = 1 - np.abs(2 * np.clip(noise(x, y, scale, k), 0, 1) - 1)      # sharp crests
        h = h + amp * n ** 2; tot += amp; amp *= 0.5
    return h / tot

def axis(y):              # the range's axis (x at a given y)
    y = np.asarray(y, float)
    return -9500 + (y - 20000) / 8.0 + 900 * np.sin(y / 5200)

def wood_x(y):            # where the Westwood begins (x at a given y): ragged
    y = np.asarray(y, float)
    return -3000 + (y - 8000) / 40.0 + 700 * noise(0.0, y, 1800, 5) - 350 + 250 * np.sin(y / 2300)

def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); u = x - axis(y)        # distance east of the axis
    base = 60 * np.sin(x / 2300) * np.cos(y / 3100) + 70 * noise(x, y, 1400, 1)
    north = np.clip((y + 2000) / 6000, 0, 1)                                  # the range ends before the camera
    mount = north * np.clip(1 - np.abs(u) / MOUNT_W, 0, 1) ** 1.3 * (900 + 3000 * ridged(x, y))
    foot = np.clip(1 - (u - MOUNT_W * 0.6) / 2600, 0, 1) * np.clip(u / 1000, 0, 1) * (150 + 350 * north) * noise(x, y, 900, 5)
    sand = np.clip(np.minimum(u - SAND_FROM, wood_x(y) - x) / 900, 0, 1)
    dunes = sand * (150 * noise(x, y, 1500, 2) + 60 * noise(x + 300, y, 600, 3))   # rolling bare hills
    wood = np.clip((x - wood_x(y)) / 300, 0, 1)
    canopy = wood * (16 + 5 * noise(x, y, 40, 3) + 8 * noise(x, y, 400, 4))     # the Westwood as a canopy surface
    return base + mount + foot + dunes + canopy

def material(x, y, z):
    u = x - axis(y)
    if x > wood_x(y) + 120: return "crown"
    if u > SAND_FROM: return "sand"
    if z > 2600: return "mountsnow"                                            # snow only on the high peaks
    if z > 800: return "rock"
    return "ground"

def grid(s, x0, x1, y0, y1, step, drop=0.0):
    xs = np.arange(x0, x1 + 1e-6, step); ys = np.arange(y0, y1 + 1e-6, step)
    X, Y = np.meshgrid(xs, ys); Z = height(X, Y) - drop
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            v = [(X[j, i], Y[j, i], Z[j, i]), (X[j, i + 1], Y[j, i + 1], Z[j, i + 1]),
                 (X[j + 1, i + 1], Y[j + 1, i + 1], Z[j + 1, i + 1]), (X[j + 1, i], Y[j + 1, i], Z[j + 1, i])]
            mat = material(X[j, i] + step / 2, Y[j, i] + step / 2, (Z[j, i] + Z[j + 1, i + 1]) / 2)
            s._add([(v[0], v[1], v[2]), (v[0], v[2], v[3])], mat)

s = Scene()
s.obj = "land near"; grid(s, -7000, 1000, -3600, 6000, 30)             # fine where the camera is close
s.obj = "land mid"; grid(s, -19000, 13000, -6000, 14000, 150, drop=8.0)  # lowered: hidden under the fine grid
s.obj = "land far"; grid(s, -25000, 16000, 13850, 45000, 500, drop=20.0)
print("triangles:", len(s.tris), flush=True)

# The camera hangs about 400 m above the Sand Hills, just west of the Westwood's edge: the nearest crowns are a few
# kilometres off and big enough to draw; the range stands 25-40 km away.
CAMERAS = {"panorama": dict(pos=(-3200, -6000, 500), target=(-3200, 20000, 250), fov=38, size=(1536, 640))}

# tree crowns over the near forest, for the edge map (as in the farm's eagle view)
CROWNS = []
for gy in np.arange(-3600, 2500, 6.0):
    xr = -3200 + 0.36 * (gy + 6000) + 150                                   # the frame's right edge at that distance
    xs = np.arange(float(wood_x(gy)) + 120, xr, 6.0)
    if len(xs) == 0: continue
    xs = xs + rng.uniform(-2, 2, len(xs)); ys = gy + rng.uniform(-2, 2, len(xs))
    for x, y, z in zip(xs, ys, height(xs, ys)):
        CROWNS.append((x, y, z + 0.5, rng.uniform(2.6, 4.2)))

def thin_crowns(crowns, cam, fov, W, H):
    """Keep crowns that would read on screen: nearest first, each only where its spot is still free. A kept crown
    blocks the lower 60% of its outline, so the tops of farther crowns can still show above it, as in a real forest."""
    from blockout import look_at
    C = np.asarray(crowns, float); pos, R = look_at(*cam); P = (C[:, :3] - pos) @ R.T
    f = (W / 2) / math.tan(math.radians(fov) / 2)
    u = W / 2 + f * P[:, 0] / P[:, 2]; v = H / 2 - f * P[:, 1] / P[:, 2]; rad = f * C[:, 3] / P[:, 2]
    ok = (P[:, 2] > 1) & (u > -20) & (u < W + 20) & (v > -20) & (v < H + 20) & (rad >= 1.5)
    taken = np.zeros((H + 40, W + 40), bool); keep = []
    for i in np.argsort(P[:, 2]):
        if not ok[i]: continue
        x, y, r = int(u[i]) + 20, int(v[i]) + 20, rad[i]
        if taken[y, x]: continue
        keep.append(crowns[i])
        x0, x1 = int(x - r * 0.9), int(x + r * 0.9) + 1
        taken[max(int(y - r * 0.1), 0):int(y + r * 0.8) + 1, max(x0, 0):x1] = True
    return keep

c0 = CAMERAS["panorama"]
CROWNS = thin_crowns(CROWNS, (c0["pos"], c0["target"]), c0["fov"], *c0["size"])
print("crowns kept:", len(CROWNS), flush=True)
SUN = (0.75, 0.05, 0.3)          # a pale sun low in the east (right)

if "panorama" in VIEWS:
    c = CAMERAS["panorama"]
    out = render(s, *c["size"], cam=(c["pos"], c["target"]), fov=c["fov"], sun=SUN, near=5, crowns=CROWNS)
    for k in ("clay", "depth", "edges"):
        out[k].save(os.path.join(OUT, f"panorama-{k}.png"))
    from PIL import Image
    Image.fromarray(out["mats"].astype(np.uint8)).save(os.path.join(OUT, "panorama-mats.png"))
    print("saved panorama-clay/depth/edges/mats.png", flush=True)
    # a rough colour painting for img2img: what the depth map cannot say (a forest is not sand; clouds sit on the peaks)
    from PIL import ImageDraw, ImageFilter
    W, H = c["size"]; M = out["mats"]; Z = out["zbuf"]; r = np.random.default_rng(3)
    COL = {"sky": (196, 196, 190), "crown": (74, 68, 62), "sand": (184, 160, 118), "ground": (120, 102, 80),
           "rock": (70, 70, 74), "mountsnow": (214, 216, 218)}
    img = np.zeros((H, W, 3))
    for k, col in COL.items(): img[M == NAMES.index(k)] = col
    sky = ~np.isfinite(Z)
    fz = np.where(sky, np.nan, Z); far = np.clip((np.nan_to_num(fz, nan=60000) - 3000) / 40000, 0, 1)[..., None]
    img = img * (1 - 0.55 * far) + np.array(COL["sky"]) * 0.55 * far                 # haze with distance
    wood = (M == NAMES.index("crown"))
    sp = r.random((H, W)); img[wood & (sp < 0.18)] *= 0.62; img[wood & (sp > 0.9)] *= 1.25   # a speckle of crowns
    base = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    cl = Image.new("L", (W, H), 0); d = ImageDraw.Draw(cl)
    peaks = [(x, int(np.argmax(~sky[:, x]))) for x in range(0, W, 6)]
    for x, y in peaks:                                                            # cloud caps on the range
        if y < H * 0.45 and M[y + 2, x] in (NAMES.index("rock"), NAMES.index("mountsnow")) and r.random() < 0.5:
            rx, ry = r.uniform(30, 80), r.uniform(10, 26); d.ellipse([x - rx, y - ry * 1.2, x + rx, y + ry * 0.6], fill=int(r.uniform(150, 230)))
    for _ in range(26):                                                           # wind streaks: long, thin, left to right
        y = r.uniform(0, H * 0.32); x = r.uniform(-200, W); L = r.uniform(250, 700)
        d.ellipse([x, y - r.uniform(3, 9), x + L, y + r.uniform(3, 9)], fill=int(r.uniform(90, 170)))
    cl = cl.filter(ImageFilter.GaussianBlur(9))
    cloud = Image.new("RGB", (W, H), (150, 150, 148))
    base.paste(cloud, (0, 0), cl)
    base.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(OUT, "panorama-paint.png"))
    print("saved panorama-paint.png", flush=True)
if "obj" in VIEWS:
    import json
    s.to_obj(os.path.join(OUT, "westwood-panorama.obj"))
    json.dump(dict(cameras=CAMERAS, sun=SUN), open(os.path.join(OUT, "cameras.json"), "w"), indent=1)
    print("saved westwood-panorama.obj/.mtl, cameras.json", flush=True)
