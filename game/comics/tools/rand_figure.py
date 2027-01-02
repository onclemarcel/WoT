"""Rand's figure as built for panel 5 (scenes/rand_ready.py), shared with panel 6 (scenes/al_thor_farm.py, view
"back"), so both panels keep one pose: the bow at brace in his right hand, held low across his body, the fingers of his
left hand on the string at the nock, the arrow nocked.
Units: metres; Rand at the origin, y forward (his way along the road), x to his right, z up; 1.95 m tall.

    build(s, head_yaw=62, head_pitch=None, hands="balls", hand_npz=None, cloak="full", head=None, wind=None, bow="low") -> dict of joints

head_yaw: degrees to his right (negative: to his left); head_pitch: degrees up, or None for the panel 5 base (a little
down, the hair lower). hands: "balls" (the first block-out), "hands2" (the user's second notes), "hands3" (the left
hand from MPFB, hand_npz its .npz). cloak: "full" (hanging behind him, as panel 5), "shoulders" (only over the
shoulders and the hood: the caller adds the rest, e.g. blown by the wind), or None. head: None (the egg head of the
first block-outs), or an .npz from blender/mpfb_head.py (characters/rand/head-rand.npz), placed by head_place.py. wind: a vector
in his frame: locks of hair blown that way (the MPFB head only). bow: "low" (panel 5), or "centred" (panel 6, with
hands3: the grip nearer his middle and the arrow along the left forearm, the wrist straight; use the hand
characters/rand/hand-hook-draw.npz).
"""
import math, os
import numpy as np

V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def build(s, head_yaw=62, head_pitch=None, hands="balls", hand_npz=None, cloak="full", head=None, wind=None, bow="low"):
    def rod(pts, r, mat, n=10):
        """A tube through points, radius r (or one radius per point), in pieces of at most 3 cm: the renderer drops a
        triangle with any corner behind the camera."""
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

    def ball(c, rx, ry, rz, mat):
        s.blob(tuple(float(x) for x in c), rx, ry, rz, mat, n=14, m=9)

    UP_LOOK = head_pitch is not None
    HANDS3 = hands == "hands3"
    HANDS2 = hands in ("hands2", "hands3")
    J = {}
    # body: hips and tunic (gray-green, belted), chest, shoulders; long-limbed and lean
    ball((0, 0, 1.0), 0.17, 0.12, 0.14, "tunic")
    ball((0, 0.005, 1.34), 0.19, 0.12, 0.27, "tunic")
    rod([(0, 0, 1.06), (0, 0.0, 1.10)], 0.175, "wood", n=16)                      # the belt (leather)
    rod([(-0.2, -0.01, 1.59), (0.2, -0.01, 1.59)], 0.075, "tunic")               # the shoulder line (at 1.53 every seed had a long neck)
    # the cloak: fastened at the right shoulder, over both shoulders and hanging behind, the hood down at the nape
    if cloak == "full": ball((0, -0.09, 1.28), 0.25, 0.1, 0.46, "cloak")
    if cloak:
        ball((-0.2, -0.03, 1.56), 0.1, 0.11, 0.11, "cloak"); ball((0.2, -0.03, 1.56), 0.1, 0.11, 0.11, "cloak")
    if cloak == "full": rod([(-0.24, -0.02, 1.54), (-0.29, -0.06, 1.0), (-0.3, -0.08, 0.6)], [0.07, 0.1, 0.12], "cloak")   # falling past his left side
    if cloak: ball((0, -0.09, 1.67), 0.12, 0.07, 0.07, "cloak")                  # the hood, bunched at the nape
    # neck and head, turned toward his gaze
    YAW = math.radians(head_yaw)
    PITCH = math.radians(head_pitch if UP_LOOK else 0)
    g = V(math.sin(YAW) * math.cos(PITCH), math.cos(YAW) * math.cos(PITCH), math.sin(PITCH)) if UP_LOOK else \
        V(math.sin(YAW), math.cos(YAW), -0.05)                                   # (the base: a little down)
    gh = unit(g) if UP_LOOK else unit(g * [1, 1, 0])
    lift = 0.045 if UP_LOOK else 0.034                                          # (lower, the crown looked bald)
    rod([(0, 0.01, 1.62), (0.005, 0.02, 1.71)], 0.058, "skin")
    H = V(0.0, 0.025, 1.81)
    if head is None:
        ball(H, 0.085, 0.085, 0.112, "skin")                                         # the face side toward his gaze
        ball(H - (0.032 if UP_LOOK else 0.028) * gh + V(0, 0, lift), 0.092, 0.092, 0.1, "hair_rand")   # hair over crown and back
        ball(H + 0.083 * gh + V(0, 0, -0.012), 0.014, 0.014, 0.022, "skin")      # the nose
    else:
        # (Jan 1, user: panel 5's egg head was misread, the nose blob painted as an ear and the face turned the other
        # way.) A real head from MPFB, with eye sockets, brows, mouth and ears, and a hair cap over the skull
        from head_place import place_head
        HJ = place_head(s, head, yaw=head_yaw, pitch=head_pitch if UP_LOOK else -3, neck=(0.0, 0.02, 1.762), wind=wind)
        H = HJ["eye_mid"] - 0.08 * HJ["gaze"]; J["eye_mid"] = HJ["eye_mid"]
    J["head"], J["gaze"] = H, g
    # the bow at brace in his right hand, held low across his body, the upper limb out to his left and forward (out to his
    # right, it crossed his face), the arrow on the string pointing down at the road ahead
    G = V(0.06, 0.40, 1.13)                                                       # the grip
    A = unit((0.25, 1.0, -0.55))                                                  # the arrow's way
    CENTRED = bow == "centred" and HANDS3
    if CENTRED:
        # (Jan 1, user, on panel 6: the left wrist bent oddly; a pull on the string is a straight movement, so the bow
        # more centred, the wrist in line with the forearm.) The grip 7 cm to his left and 6 cm forward, the arrow along
        # the forearm's line: searched for a straight forearm with the elbow at his left side (upper arm 0.31 m), the
        # grip within the right arm's reach (0.66 m), the forearm clear of the body; the arrow still points down
        G = V(-0.01, 0.46, 1.15)
        A = unit((0.36, 0.9, -0.23))
    UP = (0.12, 0.0, 1.0)   # (-0.5: the upper limb left the frame and the bow was drawn as a club)
    B = unit(np.subtract(UP, np.dot(UP, A) * A))    # along the stave, upper limb
    N = G - 0.184 * A                                                             # the nock, on the string
    zs = np.linspace(-0.85, 0.95, 25)
    rod([N + B * z + A * (0.18 * (1 - (z / (0.95 if z > 0 else 0.85)) ** 2) + 0.004) for z in zs],
        [0.008 + 0.007 * (1 - abs(z) / 0.95) for z in zs], "wood")
    rod([N + B * -0.85, N + B * 0.95], 0.0022, "string", n=5)
    side = unit(np.cross(A, B))                                   # across the bow: Rand's right, the image left
    if not HANDS2:
        rod([N - 0.006 * A, N + 0.72 * A], 0.0045, "shaft", n=6)
    else:
        # "hands2", the user's notes on the first medium close-up: the left fingers held the string from the wrong side and
        # did not grip it; the arrow must show past the bow (a braced bow, not drawn: the arrow is much longer than the
        # 18 cm from string to grip); the right hand had three fingers (three knuckles). Here: the arrow rests on top of the
        # bow hand on the right of the stave and runs on 55 cm past it, out of the frame; the left hand hooks the string
        # with three fingers (index above the nock, two below), the string in the first joints, the fingertips curling
        # round to its far side; the right hand is a fist of four fingers round the stave, four knuckles toward the camera.
        stave = lambda z: N + B * z + A * (0.18 * (1 - (z / (0.95 if z > 0 else 0.85)) ** 2) + 0.004)
        REST = G + 0.02 * side + 0.004 * B
        A2 = unit(REST - N)
        rod([N - 0.006 * A2, N + 0.76 * A2], 0.0045, "shaft", n=6)
        for o in (0.007 * B,):   # one vane (three grey rods were painted as two or three arrows)
            rod([N + 0.035 * A2 + o, N + 0.105 * A2 + 1.25 * o], 0.0035, "fletch", n=5)
        ring = lambda z, th, rr: stave(z) + rr * (math.cos(math.radians(th)) * side + math.sin(math.radians(th)) * A)
        for i, z in enumerate((-0.021, -0.038, -0.055, -0.072)):         # index at the top, under the arrow (spaced
            fr = 0.0088 - 0.0005 * i                                         # 2.1 cm, the little finger was off the frame)
            rod([ring(z, 15, 0.044), ring(z, 75, 0.03), ring(z, 140, 0.026), ring(z, 200, 0.024)], fr, "skin")
            ball(ring(z, 15, 0.044), fr * 1.25, fr * 1.25, fr * 1.25, "skin")   # the knuckle
        ball(ring(-0.047, -55, 0.034), 0.034, 0.034, 0.044, "skin")                # the palm, against the belly of the grip
        ball(ring(-0.047, -18, 0.038), 0.03, 0.03, 0.042, "skin")                 # the back of the hand (the knuckles at 15 degrees,
        # left of the arrow in the image; at 40 the arrow, which comes toward the camera, hid them)
        rod([ring(-0.03, -60, 0.045), ring(-0.016, -110, 0.03), ring(-0.018, -160, 0.026)], 0.0108, "skin")   # the thumb
        WRIST_R = ring(-0.062, -25, 0.05) - 0.012 * B
        # left hand: three fingers hooked round the string
        Sz = lambda z: N + B * z
        for z in ((0.015, -0.009, -0.03) if not HANDS3 else ()):
            # the fingers lie across the string (along "side", flat in the image; along A they pointed at the camera and
            # read as stubs), pass in front of it and curl back
            rod([Sz(z) - 0.02 * A - 0.052 * side, Sz(z) - 0.008 * A - 0.017 * side, Sz(z) + 0.011 * A + 0.0 * side,
                 Sz(z) + 0.006 * A + 0.014 * side], [0.0095, 0.009, 0.0085, 0.008], "skin")
            # (no knuckle balls here: their outlines in the edges guide were painted as rings on the fingers)
        if not HANDS3:
            ball(Sz(-0.008) - 0.04 * A - 0.078 * side, 0.036, 0.04, 0.046, "skin")    # back of the hand, toward his left
            rod([Sz(-0.035) - 0.04 * A - 0.06 * side, Sz(-0.05) - 0.015 * A - 0.035 * side], 0.0105, "skin")   # the thumb, relaxed
            WRIST_L = Sz(-0.012) - 0.075 * A - 0.11 * side
        else:
            # "hands3", the user's notes on hands2: no knuckles, the thumb misplaced, the hand at a wrong angle. A real hand
            # from MPFB (blender/mpfb_hand.py, pose tools/poses/hand-hook-string.json), placed with its back toward the bow
            # and the camera (the knuckles show), the fingers across the string on the bow side, curling back round it:
            # the string in the last joints of the index (above the nock) and the middle finger (below)
            from hand_place import place, unit as _u
            # Its angle: searched for the least bend of the wrist toward an elbow at his left side, the back of the hand
            # still toward the camera. TH turns it about the string (+: the wrist back toward him, -: toward the bow); PH
            # tilts the fingers up across the string. At TH 0, PH 0 the wrist bent 80 degrees; here about 47.
            TH = math.radians(float(os.environ.get("HAND_THETA", "-90" if CENTRED else "-15")))   # (-90, 0: the fingers
            PH = math.radians(float(os.environ.get("HAND_PHI", "0" if CENTRED else "30")))        # along the arrow, palm in)
            f0 = math.cos(TH) * side - math.sin(TH) * A; n0 = np.cross(f0, B)
            fL = math.cos(PH) * f0 + math.sin(PH) * B; aL = np.cross(n0, fL)
            JL = place(s, hand_npz, f=fL, a=aL, n=np.cross(fL, aL), anchor=["finger2-3.head", "finger3-3.head"], push=0.009, to=N,
                       hand_min=0.5)        # (the forearm's end dropped: the sleeve joins the wrist to the elbow)
            fh = _u(JL["finger3-1.head"] - JL["wrist.head"])
            WRIST_L = JL["wrist.head"] - 0.03 * fh
            ELBOW_L = JL["wrist.head"] - 0.27 * fh if CENTRED else V(-0.25, 0.1, 1.2)   # centred: straight behind the wrist
            # not centred: at his left side, as before: seen from the camera the forearm
            # points away and hides behind the hand (at -0.30, 0.05, 1.16 the wrist bent less, but the sleeve showed right
            # of the bow and the painted wrist came out bare; in line with the hand the elbow stuck out into the trees)
            J["JL"] = JL
    # right hand: a fist round the grip; forearm and upper arm back to the shoulder (in the cloak's shadow: tunic sleeve)
    if not HANDS2: ball(G - 0.01 * B, 0.045, 0.05, 0.055, "skin")
    rod([(0.21, 0.0, 1.58), (0.25, 0.2, 1.3) if CENTRED else (0.29, 0.13, 1.24), WRIST_R if HANDS2 else G + V(0.03, -0.04, -0.01)], [0.052, 0.045, 0.036], "tunic")
    # left hand on the string at the nock, the back of the hand up, three fingers hooked lightly, not drawing
    if not HANDS2: ball(N - 0.055 * A - 0.012 * side, 0.04, 0.045, 0.05, "skin")
    for z in ((0.018, -0.008, -0.032) if not HANDS2 else ()):
        rod([N - 0.04 * A + B * z, N - 0.01 * A + B * z + 0.012 * side, N + 0.008 * A + B * z - 0.004 * side], [0.009, 0.0085, 0.008], "skin")
    rod([(-0.21, 0.0, 1.58), ELBOW_L if HANDS3 else (-0.25, 0.1, 1.2), WRIST_L if HANDS2 else N - 0.1 * A + V(-0.02, 0, 0)], [0.052, 0.045, 0.036], "tunic")
    # the quiver at his right hip, feathers up behind the elbow
    rod([(0.25, -0.08, 0.8), (0.28, -0.14, 1.32)], 0.045, "wood")
    for dx in (-0.015, 0.0, 0.016):
        rod([(0.28 + dx, -0.14, 1.32), (0.285 + dx, -0.15, 1.42)], 0.006, "fletch", n=5)
    return J
