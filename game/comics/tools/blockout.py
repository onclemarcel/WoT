"""A tiny 3D block-out renderer (numpy only), standing in for Blender.

A scene is a list of triangles built from simple shapes (boxes, gable roofs, cylinders, cones, blobs,
a ground grid), each with a material name. render() z-buffers them from a perspective or top-down camera and returns:
  - clay:  flat-shaded colour view, for checking the layout by eye
  - depth: inverse depth, light = near (what the depth ControlNet expects), sky black
  - edges: white outlines where depth jumps or the material changes (for the line-art ControlNet)
  - mats:  material index per pixel
Units are metres; x east, y north, z up. Scenes live in scenes/*.py and import this module.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MATS = {  # name: clay colour
    "sky": (205, 210, 214), "ground": (122, 104, 82), "field": (140, 118, 84), "garden": (98, 84, 66),
    "yard": (150, 136, 112), "road": (176, 160, 132), "lane": (166, 150, 124), "snow": (232, 234, 236),
    "wall": (214, 206, 188), "thatch": (150, 128, 88), "stone": (150, 148, 140), "wood": (120, 92, 64),
    "trunk": (84, 72, 62), "crown": (104, 96, 86), "pine": (64, 82, 70), "hedge": (88, 94, 70),
    "rand": (190, 70, 50), "tam": (70, 90, 170), "bela": (130, 84, 50), "cart": (150, 110, 60),
    "barrel": (110, 76, 46), "rider": (20, 20, 20), "water": (120, 140, 150), "shadow": (60, 54, 48),
    "sand": (196, 176, 138), "rock": (112, 108, 104), "mountsnow": (226, 228, 230),
    "snag": (176, 170, 160), "bramble": (110, 76, 54), "iron": (168, 170, 172),   # appended: indices stay stable
    "skin": (204, 164, 134), "hair_rand": (150, 70, 40), "hair_tam": (172, 170, 164), "bela_dark": (60, 40, 28),
    "sleeve": (150, 104, 72), "string": (44, 42, 40), "shaft": (196, 166, 116), "nock": (34, 32, 30), "fletch": (204, 202, 196),
    "tunic": (120, 132, 104), "cloak": (150, 108, 76),
    "rider_horse": (58, 56, 54),   # panel 6: the rider's black horse, a shade apart so its head shows against his cloak
    # the MPFB head (head_place.py): the face's features, so the painting finds eyes and mouth; the rider's hood
    # opening; Bela's harness; Rand's boots (panel 7C)
    "lips": (192, 138, 120), "eye": (58, 44, 38), "brow": (120, 64, 40),
    "eye_white": (226, 222, 212), "hood_in": (8, 8, 8), "harness": (74, 52, 36), "boot": (66, 50, 38),
}
NAMES = list(MATS)


class Scene:
    def __init__(self):
        self.tris = []    # (3, 3) arrays
        self.mats = []    # material index per triangle
        self.labels = []  # (name, (x, y, z)) for plans
        self.objs = []    # object name per triangle (set self.obj before adding shapes), for the OBJ export
        self.obj = "scene"

    def _add(self, tris, mat):
        i = NAMES.index(mat)
        for t in tris:
            self.tris.append(np.asarray(t, float)); self.mats.append(i); self.objs.append(self.obj)

    def to_obj(self, path):
        """Write the scene as a Wavefront OBJ (+ .mtl with the clay colours): one object per name in self.objs,
        x east, y north, z up, metres. Blender: import with forward axis Y, up axis Z."""
        T = np.stack(self.tris); M = np.asarray(self.mats); O = np.asarray(self.objs)
        V, idx = np.unique(np.round(T.reshape(-1, 3), 3), axis=0, return_inverse=True)
        F = idx.reshape(-1, 3) + 1
        base = os.path.splitext(os.path.basename(path))[0]
        with open(os.path.splitext(path)[0] + ".mtl", "w") as f:
            for nm, c in MATS.items():
                r, g, b = (v / 255 for v in c)
                f.write(f"newmtl {nm}\nKd {r:.4f} {g:.4f} {b:.4f}\n\n")
        with open(path, "w") as f:
            f.write(f"# block-out scene, written by blockout.py\nmtllib {base}.mtl\n")
            f.write("".join(f"v {x:.3f} {y:.3f} {z:.3f}\n" for x, y, z in V))
            for o in dict.fromkeys(O):                                   # first-seen order
                f.write(f"o {o}\n")
                sel = np.nonzero(O == o)[0]
                for m in np.unique(M[sel]):
                    f.write(f"usemtl {NAMES[m]}\n")
                    f.write("".join(f"f {a} {b} {c}\n" for a, b, c in F[sel[M[sel] == m]]))

    def label(self, name, p):
        self.labels.append((name, tuple(p)))

    @staticmethod
    def _xf(pts, c, yaw):
        """Rotate points about z by yaw degrees, then move to centre c."""
        a = math.radians(yaw); ca, sa = math.cos(a), math.sin(a)
        pts = np.asarray(pts, float)
        x = pts[:, 0] * ca - pts[:, 1] * sa; y = pts[:, 0] * sa + pts[:, 1] * ca
        return np.stack([x + c[0], y + c[1], pts[:, 2] + c[2]], 1)

    def _quads(self, v, quads, mat):
        tris = []
        for a, b, c, d in quads:
            tris += [(v[a], v[b], v[c]), (v[a], v[c], v[d])]
        self._add(tris, mat)

    def box(self, c, size, yaw=0, mat="wall"):
        """Box standing on c (c is the centre of its base)."""
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2]
        v = self._xf([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0),
                      (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)], c, yaw)
        self._quads(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], mat)

    def gable(self, c, size, ridge, yaw=0, mat="thatch", overhang=0.4):
        """Gable roof: eaves at c[2], ridge along the x axis, `ridge` metres above the eaves."""
        sx, sy = size[0] / 2 + overhang, size[1] / 2 + overhang
        v = self._xf([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0), (-sx, 0, ridge), (sx, 0, ridge)], c, yaw)
        self._quads(v, [(0, 1, 5, 4), (2, 3, 4, 5)], mat)
        self._add([(v[0], v[4], v[3]), (v[1], v[2], v[5])], "wall")     # gable ends

    def house(self, c, size, wall_h, ridge, yaw=0, wall="wall", roof="thatch"):
        self.box(c, (size[0], size[1], wall_h), yaw, wall)
        self.gable((c[0], c[1], c[2] + wall_h), size, ridge, yaw, roof)

    def cylinder(self, c, r, h, mat="stone", n=12, top=True):
        ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
        lo = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]) for a in ang]
        hi = [(x, y, z + h) for x, y, z in lo]
        tris = []
        for i in range(n):
            j = (i + 1) % n
            tris += [(lo[i], lo[j], hi[j]), (lo[i], hi[j], hi[i])]
            if top: tris.append(((c[0], c[1], c[2] + h), hi[i], hi[j]))
        self._add(tris, mat)

    def cone(self, c, r, h, mat="pine", n=10):
        ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
        lo = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]) for a in ang]
        tip = (c[0], c[1], c[2] + h)
        self._add([(lo[i], lo[(i + 1) % n], tip) for i in range(n)], mat)

    def blob(self, c, rx, ry, rz, mat="crown", n=8, m=5):
        """Low-poly ellipsoid centred on c."""
        verts = {}
        for i in range(m + 1):
            th = math.pi * i / m
            for j in range(n):
                ph = 2 * math.pi * j / n
                verts[i, j] = (c[0] + rx * math.sin(th) * math.cos(ph), c[1] + ry * math.sin(th) * math.sin(ph), c[2] + rz * math.cos(th))
        tris = []
        for i in range(m):
            for j in range(n):
                a, b, cc, d = verts[i, j], verts[i, (j + 1) % n], verts[i + 1, (j + 1) % n], verts[i + 1, j]
                tris += [(a, b, cc), (a, cc, d)]
        self._add(tris, mat)

    def ground(self, x0, x1, y0, y1, step, height, matfn):
        """Ground grid; height(x, y) -> z, matfn(x, y) -> material name (tested at each cell centre)."""
        xs = np.arange(x0, x1 + 1e-6, step); ys = np.arange(y0, y1 + 1e-6, step)
        for x in xs[:-1]:
            for y in ys[:-1]:
                p = [(x, y), (x + step, y), (x + step, y + step), (x, y + step)]
                v = [(a, b, height(a, b)) for a, b in p]
                mat = matfn(x + step / 2, y + step / 2)
                self._add([(v[0], v[1], v[2]), (v[0], v[2], v[3])], mat)


def look_at(pos, target, up=(0, 0, 1)):
    f = np.subtract(target, pos); f = f / np.linalg.norm(f)
    r = np.cross(f, up); r = r / np.linalg.norm(r)
    u = np.cross(r, f)
    return np.asarray(pos, float), np.stack([r, u, f])


def render(scene, w, h, cam=None, fov=50.0, ortho=None, sun=(0.6, -0.3, 0.5), near=0.5, crowns=None, win=None):
    """cam=(pos, target) for perspective (fov = horizontal degrees); ortho=(cx, cy, width) for a top-down plan.
    win=(x0, y0, x1, y1, W, H): draw only that window of a W x H frame, scaled to w x h (pixel-exact zoom of a panel)."""
    if win:
        wx0, wy0, wx1, wy1, FW, FH = win; kx, ky = w / (wx1 - wx0), h / (wy1 - wy0)
    else:
        wx0 = wy0 = 0; FW, FH = w, h; kx = ky = 1.0
    T = np.stack(scene.tris); M = np.asarray(scene.mats)
    if ortho:
        cx, cy, width = ortho; s = w / width
        sx = (T[..., 0] - cx) * s + w / 2; sy = h / 2 - (T[..., 1] - cy) * s
        z = 1000.0 - T[..., 2]                                         # looking straight down from z = 1000
    else:
        pos, R = look_at(*cam); fpx = (w / 2) / math.tan(math.radians(fov) / 2)
        P = (T - pos) @ R.T                                            # camera space: x right, y up, z forward
        z = P[..., 2]
        keep = (z > near).all(1); T, M, P, z = T[keep], M[keep], P[keep], z[keep]
        fpx = (FW / 2) / math.tan(math.radians(fov) / 2)
        sx = (FW / 2 + fpx * P[..., 0] / z - wx0) * kx; sy = (FH / 2 - fpx * P[..., 1] / z - wy0) * ky
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    sd = np.asarray(sun, float); sd /= np.linalg.norm(sd)
    shade = 0.45 + 0.55 * np.abs(n @ sd)                               # two-sided lambert

    zbuf = np.full((h, w), np.inf); mbuf = np.zeros((h, w), int); sbuf = np.zeros((h, w))
    iz = 1.0 / z
    for k in range(len(sx)):
        xa, ya = sx[k], sy[k]
        x0, x1 = max(int(xa.min()), 0), min(int(math.ceil(xa.max())), w - 1)
        y0, y1 = max(int(ya.min()), 0), min(int(math.ceil(ya.max())), h - 1)
        if x0 > x1 or y0 > y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, bx, cx_), (ay, by, cy_) = xa, ya
        den = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
        if abs(den) < 1e-9: continue
        l1 = ((by - cy_) * (gx - cx_) + (cx_ - bx) * (gy - cy_)) / den
        l2 = ((cy_ - ay) * (gx - cx_) + (ax - cx_) * (gy - cy_)) / den
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-4) & (l2 >= -1e-4) & (l3 >= -1e-4)
        if not inside.any(): continue
        zz = 1.0 / (l1 * iz[k, 0] + l2 * iz[k, 1] + l3 * iz[k, 2])   # perspective-correct depth
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = inside & (zz < sub)
        sub[upd] = zz[upd]
        mbuf[y0:y1 + 1, x0:x1 + 1][upd] = M[k]
        sbuf[y0:y1 + 1, x0:x1 + 1][upd] = shade[k]

    sky = ~np.isfinite(zbuf)
    pal = np.array([MATS[nm] for nm in NAMES], float)
    clay = pal[mbuf] * sbuf[..., None]
    clay[sky] = MATS["sky"]
    zf = np.where(sky, np.nan, zbuf)
    zn, zfar = np.nanmin(zf), np.nanmax(zf)
    disp = (1 / zf - 1 / zfar) / (1 / zn - 1 / zfar)                  # inverse depth, 1 = nearest
    depth = np.where(sky, 0, 30 + 225 * np.clip(disp, 0, 1) ** 0.6)
    # edges: depth jumps (relative) or material changes
    dz = np.zeros_like(zbuf); zc = np.where(sky, zfar * 4, zbuf)
    dz[:, 1:] = np.maximum(dz[:, 1:], np.abs(np.diff(zc, axis=1)) / zc[:, 1:])
    dz[1:, :] = np.maximum(dz[1:, :], np.abs(np.diff(zc, axis=0)) / zc[1:, :])
    dm = np.zeros_like(zbuf, bool)
    dm[:, 1:] |= np.diff(mbuf, axis=1) != 0; dm[1:, :] |= np.diff(mbuf, axis=0) != 0
    edges = ((dz > 0.04) | dm).astype(np.uint8) * 255
    eim = Image.fromarray(edges)
    if crowns is not None and not ortho:
        # tree crowns over the canopy surface: outlines only where the crown's centre is visible (depth test)
        C = np.asarray(crowns, float); Pc = (C[:, :3] - pos) @ R.T
        ok = Pc[:, 2] > near; C, Pc = C[ok], Pc[ok]
        u = (FW / 2 + fpx * Pc[:, 0] / Pc[:, 2] - wx0) * kx; v = (FH / 2 - fpx * Pc[:, 1] / Pc[:, 2] - wy0) * ky
        rad = fpx * C[:, 3] / Pc[:, 2] * kx
        ok = (u >= 0) & (u < w) & (v >= 0) & (v < h) & (rad >= 1.5)
        dd = ImageDraw.Draw(eim)
        for x, y, r, zc in zip(u[ok], v[ok], rad[ok], Pc[ok, 2]):
            zb = zbuf[int(y), int(x)]
            if np.isfinite(zb) and zc <= zb * 1.03 + 1.0:
                dd.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], outline=255, width=1)
    return dict(clay=Image.fromarray(clay.clip(0, 255).astype(np.uint8)),
                depth=Image.fromarray(depth.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)),
                edges=eim, mats=mbuf, zbuf=zbuf)


def plan(scene, w, h, cx, cy, width, path, title=""):
    """Top-down plan with labels, for checking the layout against the text."""
    out = render(scene, w, h, ortho=(cx, cy, width), sun=(0.3, -0.5, 0.8))
    im = out["clay"]; d = ImageDraw.Draw(im); s = w / width
    for name, (x, y, z) in scene.labels:
        px, py = (x - cx) * s + w / 2, h / 2 - (y - cy) * s
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 255, 255))
        d.text((px + 6, py - 7), name, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    bar = 20 * s                                                        # 20 m scale bar
    d.line([(20, h - 20), (20 + bar, h - 20)], fill=(255, 255, 255), width=3)
    d.text((20, h - 38), "20 m", fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((w - 30, 14), "N", fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    if title: d.text((20, 14), title, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(path)
