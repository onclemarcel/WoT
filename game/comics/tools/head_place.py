"""Place an MPFB head (from blender/mpfb_head.py) on a block-out figure, with a hair cap and brows.

    from head_place import place_head
    J = place_head(scene, "head.npz", yaw=62, pitch=-3, neck=(0, 0.02, 1.762), hair="hair_rand")

The figure's frame is the one of rand_figure.py: x his right, y forward, z up, metres. yaw: degrees to his right (negative:
to his left); pitch: degrees up. neck: where the head's pivot (the base of MPFB's head bone, the top of the neck) goes.
Parts get their own materials: skin, "lips", "eye" (the eyeballs, dark, so the sockets read), "brow" (the skin just above
the eyes), and the hair: a shell over the skull, pushed out from it, from a fringe over the forehead down over the
ears' tops and to the nape. Returns the joints in scene space ("eye_mid", "nose", "gaze", ...).
"""
import math
import numpy as np

unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def _rot(yaw, pitch):
    """Yaw to his right about z, then pitch up about his x (in the yawed frame); the head's rest frame faces +y."""
    y, p = math.radians(yaw), math.radians(pitch)
    Rp = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    Ry = np.array([[math.cos(y), math.sin(y), 0], [-math.sin(y), math.cos(y), 0], [0, 0, 1]])
    return Ry @ Rp


def place_head(scene, npz, yaw=0.0, pitch=0.0, neck=(0.0, 0.02, 1.762), hair="hair_rand", fringe=0.035, wind=None, seed=3):
    """wind: a vector in the figure's frame (e.g. (1, 0, 0), toward his right): locks of hair blown that way."""
    d = np.load(npz)
    V, T, P = d["verts"], d["tris"], d["part"]
    J = dict(zip([str(x) for x in d["joints_names"]], d["joints"]))
    # MPFB faces -Y with its left at +X: turned 180 degrees about z, it faces +y with its right at +x (the figure's frame)
    flip = np.diag([-1.0, -1.0, 1.0])
    piv = J["head.head"]
    L = (V - piv) @ flip.T                                   # head-local, pivot at the origin, facing +y
    R = _rot(yaw, pitch); t = np.asarray(neck, float)
    W = L @ R.T + t
    EL, ER = (J["eye.L.head"] - piv) @ flip.T, (J["eye.R.head"] - piv) @ flip.T
    # brows: skin triangles just above each eye, in front (the brow ridge); the eye's own height is the reference
    def brow(q):
        for e in (EL, ER):
            dx = abs(q[0]) - abs(e[0]); dz = q[2] - e[2]
            if -0.022 < dx < 0.03 and 0.014 < dz < 0.03 - 0.006 * max(dx, 0) / 0.03 and q[1] > e[1] - 0.03: return True
        return False
    # hair region, around the skull's centre C: above a hairline that runs from the fringe at the forehead down to the
    # ears' tops at the sides and to the nape at the back
    C = np.array([0.0, 0.02, (EL[2] + 0.005)])               # level with the eyes, a little behind the pivot's front
    def hair_at(q):
        y_, z_ = q[1] - C[1], q[2] - C[2]
        zt = np.interp(y_, [-0.12, -0.05, 0.0, 0.05, 0.08, 0.2], [-0.12, -0.09, 0.0, 0.02, fringe, fringe])
        zt += 0.012 * math.sin(q[0] * 95 + 1.0) * min(1, max(0, y_ + 0.02) / 0.06)   # a ragged fringe, not a bowl cut
        return z_ > zt
    mats = {0: "skin", 1: "lips", 2: "eye", 3: "skin"}
    tri_mat = [mats[int(p)] for p in P]
    # the eyes: white, with a dark iris at the front (all dark, the wide-open eyes of fear read as holes)
    for side in ("L", "R"):
        c0, c1 = J[f"eye.{side}.head"], J[f"eye.{side}.tail"]; ax = unit(c1 - c0)
        for i, tri in enumerate(T):
            if P[i] == 2:
                m = V[tri].mean(0)
                if np.linalg.norm(m - c0) < 0.02:
                    tri_mat[i] = "eye" if np.dot(unit(m - c0), ax) > 0.87 else "eye_white"
    for i, tri in enumerate(T):
        if P[i] == 0 and all(brow(L[k]) for k in tri): tri_mat[i] = "brow"
    for i, tri in enumerate(T):
        scene._add([tuple(map(tuple, W[tri]))], tri_mat[i])
    if hair:
        keep = [i for i, tri in enumerate(T) if P[i] in (0, 3) and all(hair_at(L[k]) for k in tri)]
        Lc = L - C
        r = np.linalg.norm(Lc, axis=1, keepdims=True)
        up = np.clip((Lc[:, 2:3] + 0.06) / 0.16, 0, 1)        # thicker on top (volume), thin at the hairline
        H = C + Lc / r * (r + 0.008 + 0.02 * up)
        HW = H @ R.T + t
        scene._add([tuple(map(tuple, HW[T[i]])) for i in keep], hair)
        if wind is not None:                                  # locks streaming off the downwind side, close to the
            w = unit(wind); rng = np.random.default_rng(seed)  # head (from the upwind side, they stood up as spikes)
            ids = np.unique(T[keep]); ids = ids[(H[ids, 2] - C[2]) > -0.02]
            ids = [k for k in ids if np.dot(unit(HW[k] - (R @ C + t)), w) > 0.15]
            for k in rng.choice(ids, size=min(26, len(ids)), replace=False):
                p0 = HW[k]; nrm = unit(p0 - (R @ C + t))
                ln = rng.uniform(0.05, 0.1)
                tip = p0 + ln * unit(w + 0.15 * nrm + (0, 0, -0.2) + rng.normal(0, 0.12, 3))
                s1 = unit(np.cross(tip - p0, nrm)) * 0.011
                b0, b1 = p0 - 0.012 * nrm + s1, p0 - 0.012 * nrm - s1
                mid = (p0 + tip) / 2 + 0.01 * nrm
                scene._add([(b0, b1, mid), (b0, mid, tip), (b1, tip, mid)], hair)
    toW = lambda q: R @ ((np.asarray(q) - piv) @ flip.T) + t
    out = {k: toW(v) for k, v in J.items()}
    out["eye_mid"] = (toW(J["eye.L.head"]) + toW(J["eye.R.head"])) / 2
    out["gaze"] = R @ np.array([0.0, 1.0, 0.0])
    return out
