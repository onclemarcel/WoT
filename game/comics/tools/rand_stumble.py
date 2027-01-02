"""Rand stumbling, for panel 7C (Jan 1, user): "Rand's foot hitting the rock and hand almost grabbing Bela's harness".
The frame of rand_figure.py: Rand at the origin, y forward (east, his way along the road), x to his right (south), z up.

    build_stumble(s, head=None, hand_npz=None, reach_to=(-0.95, 1.2, 1.05)) -> dict of joints (with "centre", for a camera)

Still looking back at the rider a moment ago, he has lagged behind his place by Bela's shoulder; his right toe (the
camera's side) caught on a rock, he is already falling: the caught leg straight out behind, the body pitched 62
degrees forward and dropping to his left, toward the mare, the left leg swinging forward to catch him, the foot off
the road; his left arm outstretched for the trace of her harness (reach_to, in his frame), the fingertips a few
centimetres short of it; the right arm flung up and back with the bow; the cloak lifted off his back. His head is
up, looking at the harness, the frightened face of 7B (head: an npz from blender/mpfb_head.py).
"""
import math
import numpy as np

V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def build_stumble(s, head=None, hand_npz=None, reach_to=(-0.95, 1.2, 1.05), wind=(1.0, 0.0, 0.0)):
    def rod(pts, r, mat, n=10):
        rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        fine, frs = [], []
        for (A, ra), (B, rb) in zip(zip(pts, rs), zip(pts[1:], rs[1:])):
            A, B = V(*A), V(*B); k = max(1, int(np.ceil(np.linalg.norm(B - A) / 0.03)))
            for t in np.linspace(0, 1, k, endpoint=False):
                fine.append(A + t * (B - A)); frs.append(ra + t * (rb - ra))
        fine.append(V(*pts[-1])); frs.append(rs[-1])
        for (A, ra), (B, rb) in zip(zip(fine, frs), zip(fine[1:], frs[1:])):
            d = unit(B - A); u = unit(np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0, 0))); v = np.cross(d, u)
            ring = lambda C, rr: [C + rr * (math.cos(t) * u + math.sin(t) * v) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
            a, b = ring(A, ra), ring(B, rb)
            for i in range(n):
                j = (i + 1) % n
                s._add([(a[i], b[i], b[j]), (a[i], b[j], a[j])], mat)

    def ob(a, b, r, mat, n=12, m=8):
        """An ellipsoid from point a to point b, radius r across (or (r1, r2): r1 along x-ish, r2 the other way)."""
        a, b = np.asarray(a, float), np.asarray(b, float); c = (a + b) / 2; ax = (b - a) / 2; L_ = np.linalg.norm(ax)
        r1, r2 = r if isinstance(r, (tuple, list)) else (r, r)
        e1 = ax / L_; e2 = unit(np.cross(e1, (0, 0, 1.0) if abs(e1[2]) < 0.9 else (0, 1.0, 0))); e3 = np.cross(e1, e2)
        P = {}
        for i in range(m + 1):
            th = math.pi * i / m
            for j in range(n):
                ph = 2 * math.pi * j / n
                P[i, j] = c + L_ * math.cos(th) * e1 + math.sin(th) * (r1 * math.cos(ph) * e2 + r2 * math.sin(ph) * e3)
        s._add([t for i in range(m) for j in range(n) for t in ((P[i, j], P[i, (j + 1) % n], P[i + 1, (j + 1) % n]),
                                                              (P[i, j], P[i + 1, (j + 1) % n], P[i + 1, j]))], mat)

    J = {}
    # (Jan 1, user, on the first 7C: tighter, and more in the fall, Rand already falling.) The body pitched 62 degrees
    # forward (first tried at 50: from the low camera he seemed to reach up) and rolled to his left, the hips carried past the caught foot; the pelvis is the pivot
    Pv = V(-0.05, 0.27, 0.8)
    d = unit(V(-0.2, 0.86, 0.47))                                  # up the spine (62 degrees from upright)
    bk = unit(np.cross(V(1.0, 0, 0), d))                           # his back (up and behind, square to the spine)
    NB = Pv + 0.6 * d                                              # the neck's base
    SL, SR = NB + V(-0.2, -0.03, -0.07), NB + V(0.2, 0.0, 0.05)    # the left shoulder lower: dropping to his left
    ob(Pv - 0.06 * d, Pv + 0.14 * d, (0.17, 0.12), "tunic")                             # hips
    ob(Pv + 0.1 * d, NB - 0.03 * d, (0.18, 0.12), "tunic")                             # chest
    rod([Pv + 0.08 * d, Pv + 0.12 * d], 0.175, "wood", n=16)                           # the belt
    rod([SL, SR], 0.075, "tunic")                                                       # the shoulder line
    NT = NB + 0.08 * d + V(0, 0.02, 0.06)                                               # the neck, lifting the head
    rod([NB, NT], 0.058, "skin")
    # the head up, looking ahead and to his left at the harness he reaches for: the frightened face of 7B
    if head:
        from head_place import place_head
        HJ = place_head(s, head, yaw=-30, pitch=-22, neck=tuple(NT + V(0, 0.01, 0.02)), wind=wind)
        J["eye_mid"] = HJ["eye_mid"]
    # the right leg caught: straight out behind, the heel lifted, the toe stopped against the rock
    HR, KR, AR = Pv + V(0.1, 0.0, -0.05), V(0.1, 0.0, 0.48), V(0.13, -0.25, 0.16)
    rod([HR, KR, AR], [0.075, 0.06, 0.048], "tunic")
    rod([AR + 0.2 * unit(KR - AR), AR], [0.055, 0.05], "boot")                          # the boot's shaft
    ob(V(0.13, -0.33, 0.15), V(0.13, -0.08, 0.06), (0.055, 0.05), "boot")              # the foot, the toe on the rock
    ob(V(0.12, -0.14, -0.01), V(0.15, 0.07, 0.03), (0.11, 0.12), "rock")              # the rock, half sunk, against the toe
    J["toe"] = V(0.13, -0.08, 0.06)
    # the left leg swinging forward to catch him, the knee high, the foot off the road
    HL, KL, AL = Pv + V(-0.1, 0.0, -0.05), V(-0.18, 0.66, 0.8), V(-0.18, 0.78, 0.42)
    rod([HL, KL, AL], [0.075, 0.06, 0.048], "tunic")
    rod([AL + 0.2 * unit(KL - AL), AL], [0.055, 0.05], "boot")
    ob(AL + V(0, -0.06, -0.01), AL + V(0, 0.19, -0.08), (0.055, 0.05), "boot")
    # the left arm outstretched for the trace; the hand open, the fingertips a few centimetres short of it
    T = V(*reach_to)
    WL = T + 0.2 * unit(SL - T) + V(0, 0, 0.02)
    EL = (SL + WL) / 2 + V(0, 0, 0.04)                                                  # nearly straight
    rod([SL, EL, WL], [0.052, 0.045, 0.036], "tunic")
    if hand_npz:
        from hand_place import place
        f = unit(T - WL)
        n = V(-0.55, 0.0, -0.8); n = unit(n - np.dot(n, f) * f)                      # the palm toward the strap, down
        a = np.cross(n, f)
        J["JL"] = place(s, hand_npz, f=f, a=a, n=n, anchor="wrist.head", to=WL, hand_min=0.5)
    else:
        ob(WL, WL + 0.15 * unit(T - WL), 0.045, "skin")
    J["reach"] = T
    # the right arm flung up and back for balance, the bow in the fist
    ER, HRd = SR + V(0.22, -0.22, 0.08), SR + V(0.3, -0.5, 0.12)
    rod([SR, ER, HRd], [0.052, 0.045, 0.036], "tunic")
    ob(HRd - V(0, 0, 0.045), HRd + V(0, 0, 0.045), (0.045, 0.04), "skin")
    B = unit(V(0.35, -0.5, 1.0)); A = unit(np.cross(B, V(1, 0, 0)))
    zs = np.linspace(-0.85, 0.95, 21)
    rod([HRd + B * z + A * (0.12 * (1 - (z / (0.95 if z > 0 else 0.85)) ** 2)) for z in zs],
        [0.008 + 0.007 * (1 - abs(z) / 0.95) for z in zs], "wood")
    rod([HRd + B * -0.85, HRd + B * 0.95], 0.0022, "string", n=5)
    # the quiver on his back at the right hip, along the spine
    q0 = Pv + V(0.2, 0, 0) + 0.13 * bk
    rod([q0, q0 + 0.5 * d + 0.05 * bk], 0.045, "wood")
    # the cloak: from the shoulders, lifted off his back and streaming behind (his fall and the north wind)
    ob(NB + 0.08 * bk + V(0, 0, 0.02), NB + 0.1 * bk + V(0, -0.03, 0.08), (0.12, 0.07), "cloak")
    w = unit(V(*wind) * 0.6 + V(0, -0.8, 0.35))
    nu, nv = 12, 10
    Pm = []
    for v in np.linspace(0, 1, nv):
        row = []
        for u in np.linspace(0, 1, nu):
            base = SL + (SR - SL) * u + 0.07 * bk
            rip = (0.09 * math.sin(2 * math.pi * (2.2 * u + 1.3 * v)) + 0.12 * math.sin(math.pi * u) * v) * v
            row.append(base + 1.1 * v * w + V(0, 0, -0.3 * v * v) + rip * V(0, 0.5, 0.8) + V(0.3 * v * (u - 0.5), 0, 0))
        Pm.append(row)
    for i in range(nv - 1):
        for j in range(nu - 1):
            s._add([(Pm[i][j], Pm[i][j + 1], Pm[i + 1][j + 1]), (Pm[i][j], Pm[i + 1][j + 1], Pm[i + 1][j])], "cloak")
    J["centre"] = Pv + 0.3 * d
    return J
