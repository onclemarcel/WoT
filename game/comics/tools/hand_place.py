"""Place a posed MPFB hand (from blender/mpfb_hand.py) in a block-out scene.

The hand's own frame comes from its joints: f, from the wrist to the middle of the knuckles; a, from the little
finger's knuckle to the index's; n = f x a (the palm side, for a left hand; the back, for a right hand). place() turns
that frame onto the target directions and moves one anchor point (a joint, or the mean of several, pushed along n)
onto a target point; then adds the triangles to the scene in a material.

    from hand_place import place
    J = place(scene, "hand.npz", f=side, a=B, n=-A, anchor=["finger2-3.head", "finger3-3.head"], push=0.009,
              to=N, mat="skin")      # returns the joints in scene space (for the forearm, an OpenPose guide...)
"""
import numpy as np

unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def frame(J):
    w, k2, k5 = J["wrist.head"], J["finger2-1.head"], J["finger5-1.head"]
    f = unit((k2 + k5) / 2 - w)
    a = k2 - k5; a = unit(a - np.dot(a, f) * f)
    return np.stack([f, a, np.cross(f, a)], 1)          # columns f, a, n


def place(scene, npz, f, a, n, anchor, to, push=0.0, mat="skin", hand_min=0.0):
    """hand_min: drop triangles with a corner weighted less than this on the hand bones (the forearm's end)."""
    d = np.load(npz)
    V, T = d["verts"], d["tris"]
    if hand_min > 0:
        T = T[(d["handw"][T] >= hand_min).all(1)]
    J = dict(zip([str(x) for x in d["joints_names"]], d["joints"]))
    F0 = frame(J)
    f1 = unit(f); a1 = np.asarray(a, float); a1 = unit(a1 - np.dot(a1, f1) * f1)
    n1 = np.cross(f1, a1)
    if np.dot(n1, n) < 0:
        raise ValueError("target frame has the wrong handedness for this hand (f x a must point along n)")
    R = np.stack([f1, a1, n1], 1) @ F0.T
    names = [anchor] if isinstance(anchor, str) else list(anchor)
    P = np.mean([J[k] for k in names], 0) + push * F0[:, 2]
    t = np.asarray(to, float) - R @ P
    W = V @ R.T + t
    scene._add([tuple(map(tuple, W[tri])) for tri in T], mat)
    return {k: R @ v + t for k, v in J.items()}


# OpenPose hand: 21 points (wrist; thumb CMC, MCP, IP, tip; each finger MCP, PIP, DIP, tip), drawn as the OpenPose
# preprocessors draw them (one hue per bone on black, red dots), for the union ControlNet's "openpose" mode
def hand_points(J):
    pts = [J["wrist.head"]]
    for f in range(1, 6):
        pts += [J[f"finger{f}-1.head"], J[f"finger{f}-2.head"], J[f"finger{f}-3.head"], J[f"finger{f}-3.tail"]]
    return np.array(pts)


def openpose_hand(J, cam, fov, FW, FH, win=None, size=None, width=None):
    import colorsys, math
    from PIL import Image, ImageDraw
    pos, tgt = np.asarray(cam[0], float), np.asarray(cam[1], float)
    f = unit(tgt - pos); r = unit(np.cross(f, (0, 0, 1))); u = np.cross(r, f)
    fpx = (FW / 2) / math.tan(math.radians(fov) / 2)
    wx0, wy0, wx1, wy1 = win if win else (0, 0, FW, FH)
    w, h = size if size else (int(wx1 - wx0), int(wy1 - wy0)); kx, ky = w / (wx1 - wx0), h / (wy1 - wy0)
    P = hand_points(J) - pos
    xs = (FW / 2 + fpx * (P @ r) / (P @ f) - wx0) * kx; ys = (FH / 2 - fpx * (P @ u) / (P @ f) - wy0) * ky
    im = Image.new("RGB", (w, h), (0, 0, 0)); d = ImageDraw.Draw(im)
    lw = width or max(2, int(round(w / 160)))
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12),
             (0, 13), (13, 14), (14, 15), (15, 16), (0, 17), (17, 18), (18, 19), (19, 20)]
    for i, (a, b) in enumerate(edges):
        c = tuple(int(255 * v) for v in colorsys.hsv_to_rgb(i / len(edges), 1.0, 1.0))
        d.line([(xs[a], ys[a]), (xs[b], ys[b])], fill=c, width=lw)
    for x, y in zip(xs, ys):
        d.ellipse([x - lw, y - lw, x + lw, y + lw], fill=(255, 0, 0))
    return im
