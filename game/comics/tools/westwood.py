"""The Westwood's trees, the same in every scene script: which kind of tree stands where, how each kind is built, and
the colours for the colour guides. The source is locations/westwood/look.md (the mix, the clumps, the colours).

Kinds: "bare" (grey-brown broadleaf, materials trunk and crown), "pine" (evergreens in tight clumps), "snag" (dead,
pale grey). A smooth noise field decides the clumps, so a clump stands in the same place in every view of a scene."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

SHARES = dict(bare=0.60, pine=0.25, snag=0.15)          # look.md, "The mix"
COLOURS = {                                             # look.md, "Colours for the colour guides"
    "trunk": (112, 98, 84), "crown": (112, 98, 84), "pine": (46, 58, 46), "snag": (170, 164, 154),
    "ground": (118, 92, 64), "bramble": (104, 70, 48), "stone": (128, 124, 116), "snow": (206, 206, 200),
    "road": (150, 126, 96), "sky": (196, 192, 184),
}


class Westwood:
    def __init__(self, seed=11, x0=-2000.0, y0=-2000.0, size=4000.0, cell=4.0):
        r = np.random.default_rng(seed); n = int(size / cell)
        f = gaussian_filter(r.random((n, n)), sigma=1.5, mode="wrap")     # blobs some 10-25 m across: a clump
        rank = np.empty(f.size); rank[np.argsort(f, axis=None)] = np.arange(f.size)
        self.F = (rank / f.size).reshape(n, n)                            # uniform 0..1: a share is a threshold
        self.H = r.random((n, n))                                         # one random value per cell
        self.x0, self.y0, self.cell = x0, y0, cell

    def _at(self, A, x, y, order=1):
        return float(map_coordinates(A, [[(y - self.y0) / self.cell], [(x - self.x0) / self.cell]], order=order, mode="wrap")[0])

    def field(self, x, y):
        return self._at(self.F, x, y)

    def is_clump(self, x, y):
        return self.field(x, y) > 1 - SHARES["pine"]

    def kind(self, x, y, u):
        """Kind of a tree at (x, y); u is a uniform number from the caller's own generator (its sequence is kept)."""
        if self.is_clump(x, y): return "pine" if u < 0.9 else "bare"
        return "snag" if u < SHARES["snag"] / (1 - SHARES["pine"]) else "bare"

    def canopy(self, x, y):
        """Material of the canopy surface seen from above: dark clumps, a pale dead crown here and there."""
        if self.is_clump(x, y): return "pine"
        return "snag" if self._at(self.H, x, y, order=0) < 0.12 else "crown"

    def snow(self, x, y):
        """Old snow lies only in the deep shade inside the clumps (Ch. 1)."""
        return self.field(x, y) > 0.86 and self._at(self.H, x * 1.7, y * 1.7, order=0) < 0.5   # patches, not a sheet


# --- builders (s is a blockout.Scene; g is the ground height at the foot of the tree) --------------------------------
def pine(s, x, y, g, hgt):
    """A trunk and three tiers: a single cone low down reads as a rock spire."""
    r = hgt * 0.12                                          # narrow: they stand crowded in their clumps
    s.cylinder((x, y, g), 0.22, hgt * 0.3, "trunk", n=5, top=False)
    for z, h, k in ((0.15, 0.45, 1.0), (0.38, 0.4, 0.74), (0.6, 0.4, 0.5)):
        s.cone((x, y, g + hgt * z), r * k, hgt * h, "pine", n=7)


def bare(s, x, y, g, hgt, r=0.3):
    """A tapering trunk: the bare branches come from the prompt."""
    s.cone((x, y, g), r, hgt, "trunk", n=6)


def snag(s, x, y, g, hgt, r=0.3):
    """A dead tree: pale, barkless, its top broken off."""
    s.cone((x, y, g), r * 0.7, hgt * 0.7, "snag", n=6)                    # thinner than a live trunk, tapering


def tree(s, kind, x, y, g, hgt, r=0.3):
    {"pine": lambda: pine(s, x, y, g, hgt), "bare": lambda: bare(s, x, y, g, hgt, r),
     "snag": lambda: snag(s, x, y, g, hgt, r)}[kind]()


# --- colour guide ------------------------------------------------------------------------------------------------------
def paint(out, names, clay_cols, extra=None, haze=0.65, seed=3, haze_by=None):
    """A rough colour painting from a render (blockout.render's dict): each material in the card's colour, shaded like
    the clay render, hazed toward the fog with distance. extra maps other materials to colours (e.g. the travellers to
    the road colour, so the base does not draw figures). haze_by scales the haze of some materials (e.g. {"rider": 0.2}:
    a black figure 10 m off stays black, not fog-blue). Returns a PIL image."""
    from PIL import Image, ImageFilter
    cols = dict(COLOURS, **(extra or {}))
    m = np.asarray(out["mats"]).astype(int); clay = np.asarray(out["clay"], np.float32)
    pal = np.array([cols.get(nm, clay_cols[nm]) for nm in names], np.float32)
    base = np.array([clay_cols[nm] for nm in names], np.float32)
    shade = clay.mean(2) / np.maximum(base[m].mean(-1), 1)                # the clay render's light and shadow
    a = pal[m] * np.clip(shade, 0.35, 1.15)[..., None]   # never brighter than the card colour by much
    d = np.asarray(out["depth"], np.float32)                              # 30 far .. 255 near, 0 sky
    t = np.clip(1 - (d - 30) / 225, 0, 1) ** 1.6 * haze
    if haze_by:
        hm = np.ones(len(names), np.float32)
        for k, v in haze_by.items(): hm[names.index(k)] = v
        t = t * hm[m]
    fog = np.array(COLOURS["sky"], np.float32)
    a = a * (1 - t[..., None]) + fog * t[..., None]
    a[m == names.index("sky")] = fog
    a += np.random.default_rng(seed).normal(0, 6, a.shape)                # a little grain for img2img to work on
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
