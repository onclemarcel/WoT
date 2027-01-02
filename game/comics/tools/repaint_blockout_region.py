"""Repaint one region of a panel at a larger scale, guided by the matching crop of its block-out (depth + edges),
with Cheyenne + c-mix. The mask comes from the block-out's material map, so it follows the real shapes.
Usage: python -I repaint_blockout_region.py <region> <base.png> <blockout_dir> <out_dir> [seed ...]   (ComfyUI venv python)"""
import json, sys, os, time, uuid, urllib.request, urllib.parse
import numpy as np
from PIL import Image, ImageFilter, ImageChops, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blockout import NAMES
from render_blockout import CKPT, INK, GRIM, CN, STYLE, NEG, upload, post
import cards

HOST = "http://127.0.0.1:8188"
REGIONS = {
 # panel 1: the right third becomes the Westwood; base: the panorama render
 "panorama-wood": dict(view="panorama", box=(700, 150, 1536, 640), size=(1024, 600), denoise=0.9, grim=0.3,
   mats=["crown"], grow=25, depth_cn=(0.3, 0.4), edges_cn=(0.0, 0.0),
   ref="locations/westwood-panorama/ref-westwood-canopy.png", ref_w=(0.7, "style transfer", 1.0),   # the eagle panel's forest
   # from far off a forest is a texture, not trees: describe the canopy, never single trunks
   pos=("seen from far away and above, (an endless sea of densely packed bare treetops covering rolling land:1.4), "
        "a vast tangled forest of leafless grey and brown trees, the canopy like grey-brown fur, a few dark pines, "
        "mist between the ridges, stretching to the horizon, early spring that feels like winter, pale weak light"),
   neg=("hills of sand, desert, bare hillside, burnt forest, dead trees in rows, single trees, tree trunks, snow, green "
        "leaves, autumn colours, people, animals, buildings, road, river, giant tree")),
 # panel 1: the "ever cloud-capped" peaks, and the wind: cloud banners streaming east (right) off the summits
 "panorama-peaks": dict(view="panorama", box=(0, 0, 1000, 400), size=(1024, 408), denoise=0.6, grim=0.3,
   mats=["sky"], grow=31, depth_cn=(0.0, 0.0), edges_cn=(0.0, 0.0),
   # caps placed on the peaks of p01a-panorama-s4-panorama-wood-s1 (panel px), each a little right of its summit:
   # blown east by the wind
   ellipses=[(60, 30, 95, 42), (150, 68, 85, 30), (300, 122, 115, 30), (425, 180, 70, 22), (610, 158, 115, 32), (705, 204, 80, 22)],
   ellipse_col=(200, 198, 192), ellipse_alpha=0.8,
   pos=("(heavy grey clouds clinging to the mountain peaks, the summits hidden in cloud:1.4), long cloud banners "
        "streaming to the right off the peaks in a strong wind, wind-torn mist, dark mountain slopes below the clouds, "
        "cold grey sky"),
   neg="clear peaks, sharp summits against the sky, blue sky, sun, sunset, birds, people, buildings, snowfield"),
 "eagle-clearing": dict(view="eagle", box=(260, 100, 900, 520), size=(1024, 672), denoise=0.8, grim=0.3,
   mats=["ground", "yard", "field", "garden", "lane", "wall", "thatch", "stone", "wood", "hedge"], grow=9,
   depth_cn=(0.7, 0.7), edges_cn=(0.6, 0.7),
   # never name animals or people here: at this scale the model draws every noun big
   pos=("aerial view from high above of a small lonely farm in a forest clearing, (two large brown bare fields bordered by "
        "low dark hedges:1.2), a few small thatched farm buildings, a bare earth farmyard, a tall conical thatched shed at "
        "the edge of the fields, bare brown ground, late winter, pale morning light, soft grey daylight"),
   neg="animals, sheep, horse, cattle, people, snow, swirls, concentric rings, giant"),
 # panel 2, Dec 31: the Westwood's mix (locations/westwood/look.md). The approved eagle panel drew one kind of tree;
 # the pine clumps and dead crowns come from tools/westwood.py through the new eagle-mats (canopy shape unchanged, so
 # they still sit on the painted canopy), painted in the card's colours and repainted lightly
 "eagle-kinds": dict(view="eagle", box=(0, 0, 1344, 768), size=(1344, 768), denoise=0.7, grim=0.3,
   mats=["pine", "snag"], grow=5, depth_cn=(0.5, 0.6), edges_cn=(0.3, 0.5),
   paint_dots={"pine": ((34, 44, 36), 7, 1.0), "snag": ((176, 170, 160), 6, 0.5)}, dot_cones=("pine",),
   ref="locations/westwood/ref-westwood-far.png", ref_w=(0.35, "style transfer", 1.0),
   # the eagle camera looks down at a slant: a pine shows as a small dark pointed tree, as in panel 1, not a disc
   pos=("aerial view from high above of a tangled winter forest, (tight clumps of small dark pointed fir and pine trees:1.3) "
        "among leafless grey-brown treetops, (a few pale silver-grey dead trees:1.1), drifting mist, late winter, pale "
        "morning light"),
   neg=("bright green, green leaves, grass, moss, lawn, bushes, snow, snowfield, white squares, people, animals, "
        "buildings, road, white trees, big trees")),
 # the same, 3x zoomed on one part of the panel: at panel scale a pine is a few pixels and came out as a grey crown.
 # Run over the whole panel in overlapping tiles with REGION_BOX=x0,y0,x1,y1 (tools/eagle_kinds_tiles.sh), each tile on
 # the previous composite
 "eagle-kinds-z": dict(view="eagle", box=(0, 0, 448, 256), size=(1344, 768), denoise=0.7, grim=0.3,
   mats=["pine", "snag"], grow=5, depth_cn=(0.5, 0.6), edges_cn=(0.0, 0.0),
   paint_dots={"pine": ((34, 44, 36), 4, 1.0), "snag": ((168, 162, 152), 4, 0.25)}, dot_cones=("pine",), dot_sticks=("snag",),
   pos=("aerial view from high above of a tangled winter forest, (tight clumps of dark pointed fir and pine trees:1.3) "
        "among leafless grey-brown treetops, (a few pale silver-grey dead trees with bare branches:1.1), late winter, "
        "pale morning light"),
   neg=("bright green, green leaves, grass, moss, lawn, bushes, snow, snowfield, white squares, people, animals, "
        "buildings, road, white trees, mist, clouds")),
 "eagle-yard": dict(view="eagle", box=(420, 220, 680, 382), size=(1024, 640), denoise=0.75, grim=0.3,
   mats=["yard", "garden", "wall", "thatch", "stone", "wood"], grow=13, tone=18,
   depth_cn=(0.7, 0.75), edges_cn=(0.8, 0.8),
   pos=("aerial view from high above of a small farmstead, a small thatched farmhouse with weathered whitewashed wooden "
        "walls and firewood stacked against its west wall, a larger thatched barn, a bare earth farmyard with a stone well "
        "between them, a square roofless stone pen, a small open-sided shed with a thatched roof, a long stone trough, a "
        "small smokehouse, bare vegetable beds behind the house, late winter, pale morning light"),
   neg="animals, sheep, horse, cattle, people, snow, giant, castle, church, tower"),
  # zoomed: the block-out view "travellers" is already rendered at crop size (render(win=box)), 21x the panel
 "eagle-travellers": dict(view="travellers", zoom=True, box=(764, 495, 812, 525), size=(1024, 640), denoise=0.75, grim=0.25,
   mats=["bela", "cart", "barrel", "rand", "tam", "wood", "shadow"], grow=31, tone=None, paste_grow=11,
   depth_cn=(0.55, 0.6), edges_cn=(0.75, 0.8),
   paint={"rand": (136, 110, 80), "tam": (118, 92, 64), "bela": (120, 80, 48), "cart": (140, 108, 70), "wood": (92, 70, 48),
          "barrel": (104, 72, 44)},
   # name the two men apart, and keep them in light earth colours: a dark hooded figure would read as the rider
   pos=("view from high above looking down on a dirt road, a small shaggy brown mare in harness pulling a wooden farm cart "
        "loaded with barrels, two men walking beside the mare, one on each side: on the near side, closest to the viewer, a "
        "tall young man with reddish hair and a longbow, in a light earth-brown wool cloak held tight around him; on the far "
        "side a grey-haired older man in a brown wool cloak flapping like a banner in the wind, long morning shadows across "
        "the road, pale morning light"),
   neg=("giant, crowd, car, modern, cobblestones, castle, snow, horse rider, man riding the horse, armor, black cloak, black "
        "robe, dark hooded figure, monk, second cart, wheel under the horse"),
  ),

 # panel 3: the travellers on the road, seen from behind some 45 m back; guides: view "roadtrav" (the road view zoomed
 # 8x, window 540,460-680,572), the group turned along the road's bend (yaw -16 in the road views) so the mare shows
 # beside the cart. Everything they are and carry comes from the cards (tools/cards.py): the far blocks for the
 # prompt, the "Seen small" colours for the guide. Hair colours are painted, not named: named, they swap. Pasted 48 px
 # right of the block-out spot, where the painted road of p03-road-s1 (Dec 31) runs
 "road-travellers": dict(view="roadtrav", zoom=True, box=(588, 460, 728, 572), size=(1120, 896), denoise=0.75, grim=0.3,
   # Dec 31, matched to panel 4: the cart along the road (yaw 6), the barrels lying, the hair in its own block-out
   # materials (no more "heads"), Rand's long cloak and Tam's light one in panel 4's colours (cards updated)
   mats=["bela", "bela_dark", "cart", "barrel", "rand", "tam", "wood", "iron", "skin", "hair_rand", "hair_tam", "shadow"], grow=17, tone=None, paste_grow=9,
   shadow_darken=0.35, haze=0.22, depth_cn=(0.55, 0.6), edges_cn=(0.45, 0.6), paint_norm=True,
   paint={"rand": (112, 80, 56), "tam": (140, 114, 86), "bela": (104, 74, 50), "cart": (118, 104, 86),
          "wood": (92, 78, 62), "barrel": (96, 70, 46), "iron": (108, 110, 116), "skin": (150, 116, 92),
          "hair_rand": (122, 62, 36), "hair_tam": (168, 166, 160), "bela_dark": (52, 38, 28)},
   # Bela first and weighted: led by the cart's wording ("spoked wheels"), her rump and Rand's quiver became wheels.
   # Dec 31: no wheel wording at all (the cart's wheels show edge-on from behind), and weaker edges: with the barrels'
   # rounds and Tam's cloak in the guide, every oval became a cartwheel
   pos=("seen from behind, walking away down a dirt road: (" + cards.block("bela", "Far block") + ", seen from behind, her broad brown "
        "hindquarters between the shafts:1.2), pulling a small wooden farm cart with low plank sides and an open back, "
        "weathered grey-brown wood, (" + cards.block("tam-cart", "Load, Ch. 1") + ":1.1); (on the right, walking beside "
        "the cart, " + cards.block("rand", "Far block") + ":1.1); (on the left, walking beside the cart, "
        + cards.block("tam", "Far block").replace(" grey-haired", "") + ":1.1), cold grey overcast morning, flat dull "
        "light, muted earth colours, faint shadows on the road"),
   neg=("faces, looking at the viewer, giant, crowd, car, modern, cobblestones, castle, snow, horse rider, man riding the "
        "horse, armor, black cloak, black robe, dark hooded figure, monk, glow, halo, rim light, golden light, warm "
        "light, sunset, orange, saturated colours, white outline, man shaped like a barrel, hood up, hooded head, third man, person sitting on the cart, upright barrels, extra wheels, wheel on the horse, cartwheel, wheel on a man, round shield, barrel ends like wheels, shield, crossbow, sword, trident, pitchfork, hayfork, fork, tines, broom, torch, brush, "
        + cards.avoid("tam-cart") + ", " + cards.avoid("bela", drop=("tall",)))),

 # panel 4: each man repainted at 2x over the base (p04-front-s14), with his card's identity and clothes and his body
 # reference through IP-Adapter. In the base both men came out young and red-haired: the right one is Tam. The face,
 # hair and cloak colours are painted from the block-out (skin and hair materials, Dec 31)
 # (box up to the spear's blade; the reference at 0.45 copied its vest and dropped the cloak)
 "front-tam": dict(view="front", box=(540, 330, 832, 1060), size=(448, 1120), denoise=0.8, grim=0.4,
   mats=["tam", "skin", "hair_tam", "iron"], grow=41, depth_cn=(0.45, 0.55), edges_cn=(0.3, 0.5),
   # his cloak a greyer, darker brown than the card's far colour: in Bela's brown it was drawn as a second horse
   paint={"tam": (78, 68, 58), "skin": (150, 116, 92), "hair_tam": (168, 166, 160), "wood": (84, 64, 44), "iron": (92, 94, 98)},
   ref="characters/tam/ref/tam-body.png", ref_w=(0.3, "linear", 0.6), neg_base=NEG.replace("horse, horses, cattle, animals, people, ", ""),
   pos=("eye-level front view, walking toward the viewer on a forest dirt road beside a brown mare, "
        "(" + cards.block("tam", "Identity") + ":1.2), "
        + cards.block("tam", "Clothes, Ch. 1–4") + ", (a long brown wool cloak over his shoulders flapping out to the "
        "side like a banner in the strong wind:1.3), (in his left hand a tall plain wooden spear held upright as a walking "
        "staff, taller than he is, a broad leaf-shaped iron blade at the top:1.2), his face toward the viewer, cold grey "
        "light, muted earth colours"),
   neg=("young man, youth, red hair, auburn hair, ginger, woman, fur, animal pelt, barrel, hood, vest without cloak, short stick, sword, second horse, horse behind him, glow, glowing, light, lantern, "
        + cards.avoid("tam"))),
 "front-rand": dict(view="front", box=(30, 470, 310, 1060), size=(528, 1112), denoise=0.8, grim=0.4,
   mats=["rand", "skin", "hair_rand", "wood"], grow=41, depth_cn=(0.45, 0.55), edges_cn=(0.25, 0.45),
   paint={"rand": (128, 104, 76), "skin": (160, 124, 98), "hair_rand": (122, 62, 36), "wood": (92, 70, 48)},
   ref="characters/rand/ref/rand-body.png", ref_w=(0.25, "linear", 0.6),   # (0.45 copied its vest and scarf, no cloak) neg_base=NEG.replace("horse, horses, cattle, animals, people, ", ""),
   pos=("eye-level front view, walking toward the viewer on a forest dirt road, "
        "(" + cards.block("rand", "Identity") + ":1.1), (hunched against the cold wind, one hand tugging at his chest a long "
        "heavy earth-brown hooded wool cloak that falls below his knees and wraps around him:1.35), " + cards.block("rand", "Clothes, Ch. 1–4")
        + ", (a long plain curved wooden longbow held low in his other hand:1.2), his face toward the viewer, cold grey "
        "light, muted earth colours"),
   neg=("grey hair, white hair, old man, forked stick, staff, walking stick, spear, short cape, capelet, scarf, vest, crossbow, white halo, glow, white background, pretty, delicate, feminine, "
        + cards.avoid("rand"))),

 # panel 4's hidden sign: the rider some 80 m back down the road, drawn 10x and pasted faint (haze toward the fog). The
 # block-out speck is the mask and the guide; his look from characters/rider/look.md, the still cloak above all
 "front-rider": dict(view="front", box=(274, 540, 374, 640), size=(1024, 1024), denoise=0.85, grim=0.4,
   mats=["rider"], grow=9, depth_cn=(0.4, 0.5), edges_cn=(0.0, 0.0), paste_grow=5, haze=0.45,
   paint={"rider": (26, 26, 28)},
   pos=("far away on a misty forest dirt road, (" + cards.block("rider", "Identity") + ":1.2), standing still, facing "
        "the viewer, half lost in thick grey fog, bare trees, cold flat grey light"),
   neg=("glowing eyes, face, red, light, white horse, two riders, people walking, cart, " + cards.avoid("rider"))),

 # panel 6: Rand from behind. The base painted his tunic and hood black (the rider's black spread to him): tunic and
 # hood painted brown into the init (his card: earth-brown hooded cloak, brown tunic), the streaming cloak left as it is.
 # (Ellipses replace the material mask: this pass repainted the hood ellipse only, and its raw zoom keeps the flat
 # guide elsewhere. The tunic is "back-tunic" below.)
 "back-rand": dict(view="back", box=(480, 560, 832, 1216), size=(576, 1072), denoise=0.6, grim=0.4,
   mats=["tunic", "hair_rand", "skin"], grow=15, depth_cn=(0.4, 0.55), edges_cn=(0.25, 0.45),
   paint={"tunic": (98, 70, 48), "hair_rand": (128, 70, 44), "skin": (170, 130, 104)},
   ellipses=[(718, 790, 78, 42)], ellipse_col=(112, 80, 56), ellipse_alpha=0.85,
   pos=("seen from behind, the back of a tall lean young man, short shaggy (warm chestnut-auburn hair:1.3), (the earth-brown "
        "wool hood of his cloak down on his shoulders:1.3), (a knee-length brown wool tunic belted at the waist:1.3), "
        "medieval peasant clothing, his long earth-brown cloak blowing to the left in the wind, cold grey light, muted earth colours"),
   neg=("black clothes, black tunic, black hood, dark blue, hood up, his face, looking at the viewer, satchel, bag, armor, "
        + cards.avoid("rand"))),

 # then the tunic alone, which stayed near black at 0.6 (and a recolour keeps a pixel's lightness, so black stays black)
 "back-tunic": dict(view="back", box=(480, 770, 832, 1216), size=(576, 728), denoise=0.78, grim=0.35,
   mats=["tunic"], grow=11, depth_cn=(0.4, 0.55), edges_cn=(0.25, 0.45),
   paint={"tunic": (124, 90, 62)},
   pos=("seen from behind, the back of a tall lean young man, (a knee-length mid-brown wool tunic belted at the waist:1.4), "
        "(earth-brown wool:1.2), medieval peasant clothing, the long sleeves of the tunic, folds of wool in soft grey daylight, "
        "his earth-brown cloak blowing to the left in the wind, muted earth colours"),
   neg=("(black clothes, black tunic, black coat, dark blue, navy:1.4), leather jacket, hood up, satchel, bag, armor, "
        + cards.avoid("rand"))),

 # then his left arm (panel left of the tunic), still a black sleeve: an ellipse on the painting, prefilled brown
 "back-arm": dict(view="back", box=(480, 900, 736, 1216), size=(512, 632), denoise=0.72, grim=0.35,
   mats=[], grow=1, depth_cn=(0.3, 0.5), edges_cn=(0.2, 0.4),
   ellipses=[(590, 1085, 42, 140)], ellipse_col=(112, 80, 56), ellipse_alpha=0.8,
   pos=("seen from behind, a young man's arm hanging at his side in the long sleeve of a (mid-brown wool tunic:1.4), his "
        "hand at his side, earth-brown wool, medieval peasant clothing, soft grey daylight, muted earth colours"),
   neg=("(black sleeve, black clothes, black coat, dark blue, navy:1.4), leather, glove, satchel, bag, weapon, " + cards.avoid("rand"))),

 # panel 6's rider, 4x: the base drew him riding away (the horse's rump and tail toward us); he follows them, so he
 # faces the viewer. The block-out's depth has the horse's head and chest nearest; the still cloak and the empty hood
 "back-rider": dict(view="back", box=(200, 470, 370, 720), size=(704, 1032), denoise=0.82, grim=0.4,
   mats=["rider"], grow=9, depth_cn=(0.55, 0.65), edges_cn=(0.3, 0.5), paste_grow=5,
   paint={"rider": (24, 24, 26)},
   pos=("on a forest dirt road, (a rider on a tall black horse coming toward the viewer, the horse's head and chest facing "
        "the viewer, walking slowly toward us:1.4), (" + cards.block("rider", "Identity") + ":1.2), (the rider upright and "
        "facing the viewer, the dark opening of his deep hood turned toward us, no face, only darkness:1.3), (one long heavy "
        "black wool cloak wrapping him from the hood down to his boots, hiding his arms and legs, draped over the horse's "
        "flanks and hanging perfectly still in straight vertical folds:1.35), medieval, bare trees, cold flat grey light"),
   neg=("(seen from behind, riding away, back view, the horse's rump, tail toward the viewer:1.4), (hoodie, sweatshirt, "
        "jacket, trousers, jeans, sleeves:1.3), white star, blaze, white markings, halo, glow, aura, bright haze behind him, "
        "glowing eyes, face, red, light, white horse, brown horse, two riders, people walking, cart, " + cards.avoid("rider"))),

 # his head at 4x, lightly, from the 1x: the source for the 2x re-paste (the tile pass tied his hair up like a woman's)
 "back-head": dict(view="back", box=(590, 560, 810, 800), size=(880, 960), denoise=0.35, grim=0.35,
   mats=["hair_rand", "skin"], grow=21, depth_cn=(0.3, 0.5), edges_cn=(0.2, 0.4),
   pos=("seen from behind, the back of a young man's head, (short shaggy boyish chestnut-auburn hair, tousled by the wind:1.3), "
        "the nape of his neck, his ear, the earth-brown wool hood of his cloak down on his shoulders, cold grey light"),
   neg=("(woman, girl, long hair, hair tied up, bun, ponytail:1.4), face, black hood, " + cards.avoid("rand"))),

 # panel 5 (the user's notes): ink splashes round the cloak at Rand's right shoulder (panel left), cleaned. Masks placed
 # by hand on the painting, prefilled with the sky's colour; no ControlNet (the block-out's cloak edge is elsewhere)
 "ready-splash": dict(view="ready", box=(0, 380, 240, 760), size=(768, 1216), denoise=0.6, grim=0.4,
   mats=["cloak"], grow=9, depth_cn=(0.0, 0.0), edges_cn=(0.0, 0.0),
   ellipses=[(50, 510, 42, 60), (30, 600, 25, 55), (18, 620, 9, 9), (20, 662, 7, 7)], ellipse_col=(214, 202, 182), ellipse_alpha=0.6,
   pos=("the rounded shoulder of a heavy earth-brown wool cloak with a clean soft edge, the cloak hanging down behind, "
        "pale grey misty sky and faint bare grey branches beside it, cold grey light"),
   neg=("ink splash, splatter, blot, drips, stains, fur, feathers, face, person, hand, birds")),

 # panel 5 (redone): Rand's face at 3x over p05-ready-s5, his face reference for panel 4's look; wary, not frightened
 # (the base gave a sleepy, pretty face with red lips)
 "ready-face": dict(view="ready", box=(200, 110, 520, 450), size=(1024, 1088), denoise=0.6, grim=0.4,
   mats=["skin", "hair_rand"], grow=41, depth_cn=(0.4, 0.5), edges_cn=(0.2, 0.4), neg_base=NEG.replace("people, ", ""),
   ref="characters/rand/ref/rand-face.png", ref_w=(0.4, "linear", 0.7),
   halo=(170, 0.16),   # a pale halo round the hair (tone=20 did not remove it): keep the base where the patch is pale
   pos=("close-up of a young man's face in three-quarter view, (looking warily off to the left, eyes narrowed and alert, "
        "brows drawn together, uneasy, as if he feels watched:1.3), (" + cards.block("rand", "Identity") + ":1.1), "
        "(a plain ordinary farm boy's face, wind-reddened:1.1), a brown wool hood around his neck, cold grey light, bare trees behind"),
   neg=("pretty, feminine, delicate, androgynous, model, makeup, lipstick, red lips, smiling, open mouth, wide eyes, "
        "frightened, looking at the viewer, closed eyes, sleepy, " + cards.avoid("rand"))),

 # (replaced panel 5, kept for the log; rejected: no hairs)
 # panel 5, the user's notes: the nocked arrow did not show (a stub ending at the bow), the string ran behind the left
 # hand, and the right hand had three fingers. The arrow, its feathers and the string are painted onto the panel first
 # (draw_props.py, which also writes the view "readyhands" edges: the panel's own edges plus those lines); masks by hand.
 # At 0.6 with long grey feathers the fletching spread down the shaft to the bow, or into a bundle of white strands
 "ready-hands": dict(view="readyhands", box=(380, 820, 740, 1216), size=(896, 984), denoise=0.5, grim=0.4,
   mats=["skin"], grow=9, depth_cn=(0.0, 0.0), edges_cn=(0.45, 0.6), neg_base=NEG.replace("people, ", ""),
   ellipses=[(490, 940, 78, 80), (560, 1030, 45, 50), (590, 1140, 68, 75), (662, 1078, 30, 18), (662, 1188, 34, 34)],
   ellipse_col=(0, 0, 0), ellipse_alpha=0.0,
   pos=("close-up of a young man's two hands on a longbow, (his upper hand on the thin bowstring at the nock of an arrow, "
        "three fingers hooked lightly round the string, one above the arrow and two below, not drawing:1.3), (his lower "
        "hand closed round the bow's wooden grip, four fingers wrapped round it and the thumb over them:1.3), (a single "
        "long straight brown wooden arrow, short grey goose-feather fletching just below his fingers at the nock end only, resting on the bow hand and pointing "
        "down past the bow:1.25), brown wool sleeves and tunic, cold grey light"),
   neg=("three fingers, missing fingers, extra fingers, fused fingers, deformed hands, extra hands, glove, ring, several "
        "arrows, bundle of arrows, white sticks, feathers at the bow, fletching at the tip, broken arrow, short arrow, arrowhead, crossbow, face")),

 # panel 5, the user's notes on ready-face-up: sleepy and too feminine; the first face (ready-face) was better, but
 # should frown and look up as if something hid in the trees. The first face is put back, the irises painted raised
 # under the upper lids (draw_props.py --disc, which writes the "readyeyes" edges), and only the eyes and brows repainted
 # (kept: seed 3 at 0.5, edges 0.4/0.6, a good frown but the irises still centred; at 0.44 and 0.38 with edges 0.6/0.7
# they stayed centred too. Then the irises were painted raised on that zoom and blended: ready-eyes-blend)
"ready-eyes": dict(view="readyeyes", box=(320, 200, 480, 340), size=(1024, 896), denoise=0.5, grim=0.4,
   mats=["skin"], grow=9, depth_cn=(0.0, 0.0), edges_cn=(0.4, 0.6), neg_base=NEG.replace("people, ", ""),
   ellipses=[(388, 277, 22, 13), (433, 293, 15, 11), (392, 262, 34, 11)], ellipse_col=(0, 0, 0), ellipse_alpha=0.0,
   pos=("extreme close-up of a young man's eyes and brows, (eyes turned upward, the irises raised under the upper lids, "
        "looking up warily at something in the trees above:1.35), (brows drawn down and together in a hard frown, eyes "
        "narrowed, suspicious, alert:1.35), gray eyes, auburn hair, plain boyish face, ink and watercolour"),
   neg=("sleepy, half-closed eyes, closed eyes, sad, looking down, looking at the viewer, makeup, eyeliner, eyeshadow, "
        "long eyelashes, feminine, pretty, wide eyes, frightened, red eyes")),

 # panel 5, the user's notes on ready-face: he seemed to look sadly straight ahead; he should look up into the trees,
 # wary. (At denoise 0.7 with the reference at 0.4 the head stayed level.) Block-out view "readyup" (head tipped back 28 degrees), on the base with the tunic recoloured and the splashes gone
 "ready-face-up": dict(view="readyup", box=(200, 110, 520, 450), size=(1024, 1088), denoise=0.82, grim=0.4,
   mats=["skin", "hair_rand"], grow=41, depth_cn=(0.35, 0.5), edges_cn=(0.15, 0.35), neg_base=NEG.replace("people, ", ""),
   ref="characters/rand/ref/rand-face.png", ref_w=(0.25, "linear", 0.6), halo=(165, 0.16, 0.32),
   pos=("close-up of a young man's face seen a little from below, three-quarter view, (chin raised, head tilted back, "
        "gazing upward:1.4), (looking up warily at the high bare branches above him to the left, eyes turned up, alert and "
        "suspicious, brows drawn together, jaw tight, as if he feels watched from the trees:1.3), (" + cards.block("rand", "Identity") + ":1.1), (a plain ordinary farm boy's "
        "face, wind-reddened:1.1), a brown wool hood around his neck, cold grey light, bare trees behind"),
   neg=("pretty, feminine, delicate, androgynous, model, makeup, lipstick, red lips, smiling, open mouth, wide eyes, "
        "frightened, sad, melancholy, looking down, looking straight ahead, looking at the viewer, level gaze, head bowed, closed eyes, sleepy, "
        + cards.avoid("rand"))),

 # panel 5: the hairs standing up on Rand's wrist and the back of his hand (Ch. 1: "the hairs on his arms stirred"),
 # at 2x over the base p05-hand-s3, low denoise so the hand stays as it is
 "hand-hairs": dict(view="hand", box=(150, 380, 650, 760), size=(1024, 776), denoise=0.45, grim=0.4,
   mats=["skin"], grow=15, depth_cn=(0.5, 0.6), edges_cn=(0.3, 0.5), neg_base=NEG.replace("people, ", ""),
   pos=("extreme close-up of a young man's bare wrist and the back of his hand, (fine pale hairs standing on end on his "
        "wrist and the back of his hand, gooseflesh, prickling skin:1.35), fair skin, fine ink lines, the cuff of an "
        "earth-brown wool sleeve, cold light"),
   neg="face, extra fingers, deformed hand, fur, animal, tattoo, scratches, wounds, blood, dark hair, thick hair"),

 # panel 3, rejected (the patches read as mist): "patches of old snow in deep shade" (storyboard). Guide patches in the hollows of
 # p03-road-s3, small and few: ink-wash turns any snow wording into a white snowfield
 "road-snow": dict(view="road", box=(0, 520, 1216, 832), size=(1216, 312), denoise=0.3, grim=0.4,
   mats=["sky"], grow=9, depth_cn=(0.0, 0.0), edges_cn=(0.0, 0.0),
   ellipses=[(150, 690, 38, 9), (430, 772, 28, 7), (868, 700, 34, 8), (1082, 742, 40, 10), (300, 600, 22, 5), (905, 585, 20, 5)],
   ellipse_col=(206, 206, 202), ellipse_alpha=0.9,
   pos=("a few small dirty patches of old grey snow left in the shaded hollows of a bare brown forest floor, dead leaves, "
        "bare earth, stones, cold dark light"),
   neg="snowfield, snowy ground, white ground, snow-covered forest, people, animals, cart"),
}

def graph(r, crop, mask, depth, edges, seed):
    g = {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": r["grim"], "strength_clip": r["grim"]}},
     "27": {"class_type": "DifferentialDiffusion", "inputs": {"model": ["43", 0] if r.get("ref") else ["3", 0]}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + r["pos"]}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": r.get("neg_base", NEG) + ", " + r["neg"]}},
     "10": {"class_type": "LoadImage", "inputs": {"image": crop}},
     "11": {"class_type": "LoadImageMask", "inputs": {"image": mask, "channel": "red"}},
     "12": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["1", 2]}},
     "13": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["12", 0], "mask": ["11", 0]}},
     "20": {"class_type": "LoadImage", "inputs": {"image": depth}},
     "21": {"class_type": "LoadImage", "inputs": {"image": edges}},
     "22": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": CN}},
     "23": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["22", 0], "type": "depth"}},
     "24": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["22", 0], "type": "canny/lineart/anime_lineart/mlsd"}},
     "25": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["4", 0], "negative": ["5", 0], "control_net": ["23", 0],
            "image": ["20", 0], "strength": r["depth_cn"][0], "start_percent": 0.0, "end_percent": r["depth_cn"][1], "vae": ["1", 2]}},
     "26": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["25", 0], "negative": ["25", 1], "control_net": ["24", 0],
            "image": ["21", 0], "strength": r["edges_cn"][0], "start_percent": 0.0, "end_percent": r["edges_cn"][1], "vae": ["1", 2]}},
     "7": {"class_type": "KSampler", "inputs": {"model": ["27", 0], "positive": ["29", 0] if r.get("pose_cn") else ["26", 0],
           "negative": ["29", 1] if r.get("pose_cn") else ["26", 1], "latent_image": ["13", 0],
           "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": r["denoise"]}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_bregion"}},
    }
    if r.get("pose_cn"):   # an OpenPose guide (hands: MPFB joints, hand_place.openpose_hand), view "{view}-pose.png"
        g.update({
         "30": {"class_type": "LoadImage", "inputs": {"image": r["_pose_name"]}},
         "28": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["22", 0], "type": "openpose"}},
         "29": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["26", 0], "negative": ["26", 1], "control_net": ["28", 0],
                "image": ["30", 0], "strength": r["pose_cn"][0], "start_percent": 0.0, "end_percent": r["pose_cn"][1], "vae": ["1", 2]}},
        })
    if r.get("ref"):   # a reference image through IP-Adapter (plus, SDXL vit-h): texture and palette from our own panels
        w, wt, end = r.get("ref_w", (0.6, "linear", 0.8))
        g.update({
         "40": {"class_type": "CLIPVisionLoader", "inputs": {"clip_name": "CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors"}},
         "41": {"class_type": "IPAdapterModelLoader", "inputs": {"ipadapter_file": "ip-adapter-plus_sdxl_vit-h.safetensors"}},
         "42": {"class_type": "LoadImage", "inputs": {"image": REF}},
         "43": {"class_type": "IPAdapterAdvanced", "inputs": {"model": ["3", 0], "ipadapter": ["41", 0], "image": ["42", 0], "clip_vision": ["40", 0],
                "weight": w, "weight_type": wt, "combine_embeds": "concat", "start_at": 0.0, "end_at": end, "embeds_scaling": "V only"}},
        })
    return g

# panel 5, the user's notes on ready-hands: the left fingers took the string from the wrong side and did not grip it;
# the arrow must show past the bow (braced, not drawn: much longer than string to grip); the right hand still had three
# fingers (three knuckles). The hands rebuilt in the block-out (rand_ready.py ... hands2: three fingers hooked round the
# string, a four-finger fist, the arrow on the bow hand and running on out of the frame); paint_mats_guide.py paints its
# materials over the panel (and the sleeve and torso where the old hands were) and writes the mask
# (kept: seed 5 at 0.62, made with the first hands2 guide: three vanes, the fist's fingers 2.1 cm lower, knuckle balls
# on the left fingers, the fill 128 94 66. At 0.5 with depth 0.45/0.6 and edges 0.55/0.7 the fingers still pinched the
# nock and the string vanished. Both hands were then redone one by one at a higher zoom: ready-fist2, ready-lhand2)
REGIONS["ready-hands2"] = dict(view="readyhands2", box=(380, 820, 740, 1216), size=(896, 984), denoise=0.62, grim=0.4,
   mats=["skin"], grow=9, depth_cn=(0.35, 0.55), edges_cn=(0.4, 0.6), neg_base=NEG.replace("people, ", ""),
   guide_img="readyhands2-guide.png", mask_img="readyhands2-mask.png",
   pos=("close-up of a young man's two hands on a longbow, (his upper hand holding the thin dark bowstring at the nock of "
        "an arrow, three fingers hooked round the string, the string in the first joints of the fingers, one finger above "
        "the arrow and two below, not drawing:1.3), (his lower hand a closed fist round the bow's wooden grip, four fingers "
        "and four knuckles, the thumb over them:1.35), (a single long straight wooden arrow resting on top of the fist "
        "beside the bow, running on past the bow and out of the picture, short grey fletching at the nock end only:1.25), "
        "brown wool sleeves and tunic, cold grey light"),
   neg=("three fingers, missing fingers, extra fingers, fused fingers, six fingers, deformed hands, extra hands, glove, ring, "
        "several arrows, bundle of arrows, white sticks, feathers at the bow, fletching at the tip, broken arrow, short arrow, "
        "arrowhead, crossbow, face"))

# each hand alone at a high zoom (about 5-6x), from the same guide, on the best ready-hands2 result
REGIONS["ready-fist2"] = dict(view="readyhands2", box=(520, 1060, 680, 1216), size=(1024, 1000), denoise=0.58, grim=0.4,
   mats=["skin"], grow=9, depth_cn=(0.4, 0.6), edges_cn=(0.45, 0.65), neg_base=NEG.replace("people, ", ""),
   guide_img="readyhands2-guide.png", ellipses=[(590, 1150, 64, 72)], ellipse_col=(0, 0, 0), ellipse_alpha=0.0,
   pos=("close-up of a young man's right hand closed in a fist round the dark wooden grip of a longbow, (four fingers "
        "wrapped round the grip, four knuckles in a row, the thumb over the first finger:1.4), (a single long straight "
        "wooden arrow lying across the top of the fist beside the bow:1.2), brown wool sleeve, ink and watercolour"),
   neg=("three fingers, missing fingers, extra fingers, fused fingers, six fingers, deformed hand, two hands, glove, ring, "
        "several arrows, feathers, arrowhead, crossbow, face"))
REGIONS["ready-lhand2"] = dict(view="readyhands2", box=(440, 850, 640, 1060), size=(960, 1008), denoise=0.58, grim=0.4,
   mats=["skin"], grow=9, depth_cn=(0.4, 0.6), edges_cn=(0.45, 0.65), neg_base=NEG.replace("people, ", ""),
   guide_img="readyhands2-guide.png", ellipses=[(533, 952, 72, 74)], ellipse_col=(0, 0, 0), ellipse_alpha=0.0,
   pos=("close-up of a young man's hand on a bowstring, (three fingers hooked round the thin dark string, the string in "
        "the first joints, the fingertips curled round it, one finger above the arrow's nock and two below, not drawing:1.4), "
        "(the nock end of a single wooden arrow with short grey fletching:1.2), the back of the hand toward the right, brown "
        "wool sleeve, ink and watercolour"),
   neg=("pinching, holding the arrow between finger and thumb, three arrows, several arrows, missing fingers, extra fingers, "
        "fused fingers, deformed hand, two hands, glove, (ring, rings, jewellery:1.3), arrowhead, crossbow, face"))

# where the old left hand was, the flat tunic fill of the guide stayed as a pale smudge: the torso repainted, darkened
REGIONS["ready-torso2"] = dict(view="readyhands2", box=(392, 840, 552, 1010), size=(960, 1024), denoise=0.6, grim=0.4,
   mats=["skin"], grow=9, depth_cn=(0.0, 0.0), edges_cn=(0.0, 0.0), neg_base=NEG,
   ellipses=[(450, 920, 34, 58)], ellipse_col=(70, 50, 36), ellipse_alpha=0.55,
   # ("dark brown wool tunic" painted a woman's face and shoulders in each seed: name the cloth only)
   pos="close-up texture of heavy dark brown woollen cloth in shadow, soft vertical folds, ink and watercolour wash",
   neg="(woman, girl, person, face, head, portrait, hair, eyes:1.4), hand, fingers, skin, arrow, string, light patch, stain")

# the user's notes on ready-lhand2: no knuckles, the thumb misplaced, the hand at a wrong angle. The left hand is now a
# posed MPFB hand in the block-out (blender/mpfb_hand.py, tools/poses/hand-hook-string.json, hand_place.py): its back
# toward the camera, three fingers hooked round the string, the thumb along the index. Guides rendered at the crop's
# own size (view "readyhands3z", ZOOM=440,840,680,1080,1024,1024), with an OpenPose guide of its 21 joints
REGIONS["ready-lhand3"] = dict(view="readyhands3z", zoom=True, box=(440, 840, 680, 1080), size=(1024, 1024), denoise=0.6, grim=0.4,
   mats=["skin", "string", "shaft", "fletch", "wood"], grow=9, depth_cn=(0.5, 0.7), edges_cn=(0.35, 0.6), pose_cn=(0.7, 0.7),
   neg_base=NEG.replace("people, ", ""), guide_img="readyhands3-guide.png", mask_img="readyhands3-mask.png",
   pos=("close-up of a young man's left hand seen from the back, (the knuckles and finger joints clearly drawn:1.3), (three "
        "fingers hooked round a thin dark bowstring at the nock of an arrow, the index finger above the arrow and two fingers "
        "below, the fingertips curled behind the string, the little finger curled in, the thumb tucked along the index "
        "finger:1.35), a brown wool sleeve at the wrist, the dark wooden bow behind, ink and watercolour"),
   neg=("pinching, holding the arrow between finger and thumb, palm, several arrows, missing fingers, extra fingers, fused "
        "fingers, six fingers, deformed hand, two hands, glove, (ring, rings, jewellery:1.3), arrowhead, crossbow, face"))

# panel 6 version 2 (Jan 2): the base (seed 3) drew the bow as a split-topped staff, no string, no arrow, the left hand
# on his belly. The string inked above the hands (draw_props.py), then the block-out's hands, string, arrow and
# fletching painted over the panel below (paint_mats_guide.py: back-hands-guide.png and -mask.png, the old hand under an
# ellipse filled with the tunic); repainted at 1.8x
REGIONS["back2-hands"] = dict(view="back", box=(60, 840, 620, 1216), size=(1008, 680), denoise=0.6, grim=0.4,
   mats=["skin", "string", "shaft", "fletch"], grow=9, depth_cn=(0.35, 0.55), edges_cn=(0.45, 0.65),
   neg_base=NEG.replace("people, ", ""), guide_img="back-hands-guide.png", mask_img="back-hands-mask.png",
   pos=("close-up of a young man's two hands on a longbow at his waist, (his left hand hooked on the thin dark bowstring "
        "at the nock of an arrow, the hand straight in line with the forearm, the back of the hand and the knuckles "
        "toward the viewer, the index finger above the arrow and two fingers below, the fingertips curled behind the "
        "string, not drawing:1.35), (his other hand a closed fist round the bow's dark wooden grip at the bottom:1.2), "
        "(a single long straight wooden arrow running from the string down past the bow, short grey fletching at the nock "
        "end only:1.25), brown wool sleeves and tunic, a pale linen sash, ink and watercolour, cold grey light"),
   neg=("pinching, holding the arrow between finger and thumb, palm, bent wrist, several arrows, missing fingers, extra "
        "fingers, fused fingers, six fingers, deformed hand, three hands, glove, (ring, rings, jewellery:1.3), arrowhead, "
        "crossbow, face"))

# then a barrel the base floated in front of the rider's horse, where the block-out has Rand's shoulder (the painted
# Rand is slimmer): road, prefilled with the road's colour under an ellipse
REGIONS["back2-barrel"] = dict(view="back", box=(330, 520, 650, 840), size=(896, 896), denoise=0.75, grim=0.4,
   mats=[], grow=1, depth_cn=(0.0, 0.0), edges_cn=(0.0, 0.0),
   ellipses=[(458, 648, 66, 64)], ellipse_col=(206, 176, 148), ellipse_alpha=0.85,
   pos=("an empty pale rock-strewn forest dirt road in thin grey haze, wheel ruts, a few small stones, the legs of a "
        "black horse beside it, ink and watercolour, cold grey light"),
   neg="barrel, cask, wheel, cart, sack, box, person, face, horse's body in front")
# and the bow's upper tip, splayed like a broom: the block-out's stave and string painted in, lightly repainted
REGIONS["back2-bowtip"] = dict(view="back", box=(30, 170, 190, 490), size=(512, 1024), denoise=0.55, grim=0.4,
   mats=[], grow=1, depth_cn=(0.0, 0.0), edges_cn=(0.5, 0.7),
   ellipses=[(97, 305, 30, 125)], ellipse_col=(168, 158, 146), ellipse_alpha=0.8,
   paint={"wood": (112, 72, 42), "string": (44, 34, 28)}, paint_norm=True,
   pos=("the upper limb of a plain wooden longbow, (one smooth slender tapering dark wooden stave ending in a neat tip, "
        "the thin dark bowstring tied to the tip:1.35), against pale grey misty sky and faint bare trees, ink and watercolour"),
   neg="split wood, broom, bundle of sticks, twigs, frayed end, feathers, arrow, two bows, branches on the bow")

# (at 0.55 each seed drew a blunt stave thicker than the bow below: the splayed tip covered and a tapered stave
# drawn by hand instead, draw_props.py, then only blended here)
REGIONS["back2-bowtip2"] = dict(REGIONS["back2-bowtip"], denoise=0.5, paint=None, ellipse_alpha=0.0,
   ellipses=[(101, 311, 34, 140)], edges_cn=(0.5, 0.7))   # (at 0.35 the flat cover and stroke stayed as drawn)

# panel 6 v2, the user's notes on the 1x: his cloak blowing in the wind, the wind stressed in his hair and clothes. The
# block-out's blown cloak is a small sheet mostly hidden by his right arm: a bigger one painted under hand-placed
# ellipses, rising from behind his right shoulder and streaming out of the picture to the left (the north wind blows
# south); no ControlNet there. The bow and string, which cross it, are pasted back afterwards (patch_from.py)
REGIONS["back2-cloak"] = dict(view="back", box=(0, 500, 440, 1100), size=(704, 960), denoise=0.8, grim=0.4,
   mats=[], grow=1, depth_cn=(0.0, 0.0), edges_cn=(0.0, 0.0),
   ellipses=[(100, 612, 112, 56), (48, 735, 70, 105), (28, 880, 44, 110)], ellipse_col=(112, 80, 56), ellipse_alpha=0.75,
   pos=("(a long heavy earth-brown wool cloak whipped out sideways to the left by a strong gust from behind a young man's "
        "shoulder, billowing, flapping, deep wind-blown folds, its ragged edge streaming out of the picture to the "
        "left:1.4), his brown wool tunic sleeve, bare grey trees and pale misty sky behind, ink and watercolour, cold grey light"),
   neg="hand, arm raised, face, second person, wings, bird, flag, banner, smoke, fire, fur, red cloth, hanging still")

# (back2-cloak, under ellipses without ControlNet: two seeds painted a second face by his shoulder, two abstract
# washes.) The cloak blown in the block-out instead (al_thor_farm.py with CLOAK_WIND=1: a sail rising from behind his
# right shoulder beside his head and arm), its guides copied as view "backwind"; its colour painted in, then repainted
REGIONS["back2-cloak2"] = dict(view="backwind", box=(0, 420, 460, 1100), size=(704, 1040), denoise=0.72, grim=0.4,
   mats=["cloak"], grow=11, depth_cn=(0.45, 0.6), edges_cn=(0.35, 0.55),
   paint={"cloak": (112, 80, 56)}, paint_norm=True,
   pos=("(a long heavy earth-brown wool cloak blown out sideways to the left by a strong gust, billowing up behind a "
        "young man's right shoulder beside his head, flapping, deep wind-blown folds, its ragged edge streaming out of "
        "the picture to the left:1.4), his brown wool tunic sleeve in front of it, bare grey trees and pale misty sky "
        "behind, ink and watercolour, cold grey light"),
   neg="(second face, face, head, person, woman:1.4), hand, wings, bird, flag, banner, smoke, fire, fur, red cloth, hanging still")

# then his head, kept like panel 5's (the user's edited panel 5: strong straight brows, a plainer firmer face, thick
# auburn hair; panel 6's base face was slender and pretty), through IP-Adapter on a crop of that head, the wind
# stressed: the hair blown back from his face, streaming to the left. The block-out's MPFB head guides the turn
REGIONS["back2-head"] = dict(view="back", box=(120, 330, 460, 690), size=(960, 1016), denoise=0.58, grim=0.4,
   mats=["hair_rand", "skin"], grow=21, depth_cn=(0.4, 0.6), edges_cn=(0.35, 0.55),
   ref="panels/6-back/steps/ref-p05-head.png", ref_w=(0.5, "linear", 0.8),
   pos=("close-up of a young man's head in three-quarter view, (turning sharply to look back over his shoulder to the "
        "right, startled, eyes wide, brows raised, lips parted:1.3), (strong straight dark auburn brows, a plain "
        "boyish farm lad's face with a firm jaw, gray eyes, clean-shaven:1.2), (thick short shaggy chestnut-auburn hair "
        "blown back from his face by a strong gust, locks streaming out to the left:1.4), the earth-brown wool hood "
        "bunched round his neck, ink and watercolour, cold grey light"),
   neg=("makeup, lipstick, red lips, feminine, pretty, delicate, androgynous, woman, girl, long hair, smooth neat hair, "
        "hair tied up, looking at the viewer, smiling, beard, stubble, second face"))

# (at 0.5 the reference carried panel 5's frown: grim, not startled) the reference lighter and shorter, the startle stressed
REGIONS["back2-head2"] = dict(REGIONS["back2-head"], ref_w=(0.4, "linear", 0.6),
   pos=("close-up of a young man's head in three-quarter view, (turning sharply to look back over his shoulder to the "
        "right, startled, shocked, eyes wide open, brows raised high, mouth open in a gasp:1.45), (strong straight dark "
        "auburn brows, a plain boyish farm lad's face with a firm jaw, gray eyes, clean-shaven:1.15), (thick short "
        "shaggy chestnut-auburn hair whipped back from his face by a strong gust, locks streaming out to the left:1.45), "
        "the earth-brown wool hood bunched round his neck, ink and watercolour, cold grey light"),
   neg=REGIONS["back2-head"]["neg"] + ", (frown, frowning, furrowed brows, narrowed eyes, calm, stern, grim, mouth closed:1.3)")

# the user's next notes: wind in the tunic too. The tunic, sleeves and the hood round his neck (paint_mats_guide.py
# --exclude-mats: the hands and the bow left out; back-tunic2-mask.png), the gust from the right pressing the wool to
# his body and fluttering it to the left
REGIONS["back2-tunic"] = dict(view="back", box=(0, 560, 560, 1216), size=(896, 1048), denoise=0.55, grim=0.4,
   mats=["tunic"], grow=9, depth_cn=(0.45, 0.6), edges_cn=(0.4, 0.6),
   guide_img="back-tunic2-guide.png", mask_img="back-tunic2-mask.png",
   pos=("a young man's knee-length earth-brown wool tunic with long sleeves in a strong gust from the right, (the wool "
        "pressed flat against his chest and arm on the right, the loose cloth rippling and fluttering out to the left, "
        "wind-blown folds and creases:1.35), the earth-brown hood bunched round his neck flapping to the left, a pale linen "
        "sash at the waist, the wooden bow in front of him, ink and watercolour, cold grey light"),
   neg="(face, second face, head, woman:1.3), red cloth, black clothes, armour, fur, hanging still, limp, calm air")

# then the hands like those of the user's edited panel 5 (IP-Adapter on a crop of them: the string hand's fingers
# wrapped round the string, the nock between index and middle finger, the thumb over them; the bow hand a relaxed fist
# round a leather-wrapped grip), at the block-out's angles (guide redone on the windblown tunic: back-hands2-*)
REGIONS["back2-hands2"] = dict(REGIONS["back2-hands"], guide_img="back-hands2-guide.png", mask_img="back-hands2-mask.png",
   ref="panels/6-back/steps/ref-p05-hands.png", ref_w=(0.45, "linear", 0.8), denoise=0.62,
   pos=("close-up of a young man's two hands on a longbow at his waist, (his left hand on the thin bowstring at the nock "
        "of an arrow, the fingers wrapped round the string, the nock between the index and middle fingers, the thumb "
        "resting over them, the back of the hand and the knuckles toward the viewer, the hand in line with the forearm, "
        "not drawing:1.35), (his other hand a relaxed fist round the bow's leather-wrapped dark wooden grip at the "
        "bottom:1.2), (a single long straight wooden arrow running from the string down past the bow, grey-white goose "
        "fletching at the nock end only:1.25), warm natural skin, brown wool sleeves, ink and watercolour, cold grey light"),
   neg=REGIONS["back2-hands"]["neg"] + ", pale waxy skin, grey skin")

# the sky matched to panel 5's (match_colour.py) left a dark cloud core at the top as a muddy stain: pale sky there
REGIONS["back2-sky"] = dict(view="back", box=(330, 0, 650, 200), size=(1024, 640), denoise=0.6, grim=0.3,
   mats=[], grow=1, depth_cn=(0.0, 0.0), edges_cn=(0.0, 0.0),
   ellipses=[(485, 45, 110, 72)], ellipse_col=(224, 212, 194), ellipse_alpha=0.85,
   pos="pale warm cream misty sky, soft thin haze, faint wash of watercolour, ink and watercolour, quiet",
   neg="dark cloud, storm, blue, stain, smoke, bird, face, figure, tree, sun")
REGIONS["back2-sky2"] = dict(REGIONS["back2-sky"], denoise=0.42, ellipse_alpha=0.95,   # (at 0.6 both seeds drew a castle)
   neg="(castle, tower, spire, building, city, ruins:1.5), dark cloud, storm, blue, stain, smoke, bird, face, figure, tree, sun")

# the user: several wheels and carts on the right. The base drew Bela's rump and flank (nearest, at the right edge) as a
# giant barrel on a second wheel. Repainted from the block-out: Bela, her harness, the shaft, the one cart and its
# barrels painted into the init in their colours
REGIONS["back2-cart"] = dict(view="back", box=(520, 560, 832, 1216), size=(608, 1280), denoise=0.78, grim=0.4,
   mats=["bela", "cart", "barrel", "wood", "harness", "shadow"], grow=11, depth_cn=(0.55, 0.65), edges_cn=(0.45, 0.6),
   paint={"bela": (104, 74, 50), "cart": (118, 104, 86), "barrel": (110, 78, 50), "wood": (92, 78, 62), "harness": (66, 46, 32)},
   paint_norm=True, neg_base=NEG.replace("horse, horses, ", ""),
   pos=("(at the right edge close to the viewer the rump and flank of " + cards.block("bela", "Identity") + ", in worn "
        "leather cart harness:1.3), (one long wooden cart shaft running from her harness back along the road to a single "
        "small cart behind her:1.2), (" + cards.block("tam-cart", "Identity") + ":1.2), (" + cards.block("tam-cart", "Load, Ch. 1")
        + ":1.15), one wheel showing, a rock-strewn forest dirt road, ink and watercolour, cold grey light"),
   neg=("(two carts, second cart, several carts, four wheels, several wheels, wagon:1.4), (giant barrel, large barrel in "
        "the foreground:1.4), " + cards.avoid("tam-cart") + ", " + cards.avoid("bela") + ", person, face, rider"))

# (back2-cart: the block-out's heap of barrels, round lumps end-on, became a second horse's rump in every seed.) The
# painted cart with its barrels kept (the one cart); only Bela at the right edge, her harness and the shaft repainted
REGIONS["back2-bela"] = dict(REGIONS["back2-cart"], box=(580, 560, 832, 1216), size=(512, 1328), denoise=0.8,
   mats=["bela", "harness", "wood"], grow=13, paint={"bela": (104, 74, 50), "wood": (92, 78, 62), "harness": (66, 46, 32)},
   pos=("(at the right edge close to the viewer the rump and flank of " + cards.block("bela", "Identity") + ", in worn "
        "dark leather cart harness, a breeching strap round her hindquarters:1.35), (one long plain wooden cart shaft "
        "running beside her from her harness back to the cart behind:1.2), matte dull coat, a rock-strewn forest dirt road, "
        "ink and watercolour, cold grey light"),
   neg=("(barrel, cask, wheel, cart wheel, second cart, wagon:1.4), (glossy coat, shiny, highlights:1.3), "
        + cards.avoid("bela") + ", person, face, rider"))

# panel 5, eyes pass 2: a light pass over the frowning zoom with the irises painted in raised (draw_props --iris), to blend them
REGIONS["ready-eyes-blend"] = dict(REGIONS["ready-eyes"], denoise=0.34, edges_cn=(0.35, 0.6))

name, base_p, bdir, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
seeds = [int(x) for x in sys.argv[5:]] or [1, 2]
r = dict(REGIONS[name]); os.makedirs(out, exist_ok=True)
if os.environ.get("REGION_BOX"): r["box"] = tuple(int(v) for v in os.environ["REGION_BOX"].split(","))   # tiling
base = Image.open(base_p).convert("RGB"); W, H = base.size; x0, y0, x1, y1 = r["box"]
base0 = base   # the untouched picture: composites go onto it, not onto any painted guide
gdir = lambda k: os.path.join(bdir, f"{r['view']}-{k}.png")
mats = np.array(Image.open(gdir("mats")))
sel = lambda ks: np.isin(mats, [NAMES.index(k) for k in ks])
m = Image.fromarray((sel(r["mats"]) * 255).astype(np.uint8))
m = m.filter(ImageFilter.MaxFilter(r["grow"])).filter(ImageFilter.GaussianBlur(8))
if r.get("ellipses"):   # shapes placed by hand on the painted picture (when it drifted from the block-out): they are
    # both the mask and a soft painted guide (e.g. cloud caps), at panel scale
    el = Image.new("L", (W, H), 0); de = ImageDraw.Draw(el)
    for cx, cy, rx, ry in r["ellipses"]: de.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    guide = el.filter(ImageFilter.GaussianBlur(10))
    paint = Image.new("RGB", (W, H), r["ellipse_col"])
    base = Image.composite(paint, base, guide.point(lambda v: int(v * r["ellipse_alpha"])))
    m = el.filter(ImageFilter.MaxFilter(r["grow"])).filter(ImageFilter.GaussianBlur(14))
if r.get("mask_img"):   # a mask made beforehand at panel scale, in the block-out folder (paint_mats_guide.py)
    m = Image.open(os.path.join(bdir, r["mask_img"])).convert("L")
    if r.get("zoom"): m = m.crop(r["box"]).resize(r["size"], Image.LANCZOS)   # (made at panel scale)
    m = m.filter(ImageFilter.GaussianBlur(8))
if r.get("band"):   # mask a band where two materials meet (a skyline): both grown, then intersected
    A, B, gr = r["band"]
    grow_ = lambda ks: Image.fromarray((sel(ks) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(gr))
    m = ImageChops.multiply(grow_(A), grow_(B)).filter(ImageFilter.GaussianBlur(14))
full = (W, H) if not r.get("zoom") else r["size"]          # zoomed regions: guides and mask are at crop size already
edge = Image.new("L", full, 0); bx = (x0, y0, x1, y1) if not r.get("zoom") else (0, 0) + r["size"]
# fade 16 px inside each side of the box, except where the box meets the picture's own border (nothing to blend there)
fw, fh = full; inset = lambda v, lo, hi, d: v + d if lo < v < hi else v + (-40 if d > 0 else 40)
ImageDraw.Draw(edge).rectangle([inset(bx[0], 0, fw, 16), inset(bx[1], 0, fh, 16), inset(bx[2], 0, fw, -16), inset(bx[3], 0, fh, -16)], fill=255)
m = ImageChops.multiply(m, edge.filter(ImageFilter.GaussianBlur(6)))          # fade before the crop edge
fit = (lambda im: im.crop(r["box"]).resize(r["size"], Image.LANCZOS)) if not r.get("zoom") else (lambda im: im)
crop = base.crop(r["box"]).resize(r["size"], Image.LANCZOS)
if r.get("guide_img"):   # a painted guide made beforehand (paint_mats_guide.py): the init picture; composites still go onto the panel
    crop = Image.open(os.path.join(bdir, r["guide_img"])).convert("RGB").crop(r["box"]).resize(r["size"], Image.LANCZOS)
edges_im = Image.open(gdir("edges")).convert("L")
if r.get("zoom"):   # only the travellers' own outlines guide: the coarse terrain triangles would be drawn too
    solid = [k for k in r["mats"] if k != "shadow"]   # and not the cast shadows' hard polygons
    near = Image.fromarray((sel(solid) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    edges_im = ImageChops.multiply(edges_im, near)
if r.get("paint"):  # a flat colour guide: their colours on the crop, and the cast shadows darkening the road
    a = np.asarray(crop, np.float32)
    sh = np.asarray(fit(Image.fromarray((sel(["shadow"]) * 255).astype(np.uint8))).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    a = a * (1 - 0.5 * sh)
    for k, col in r["paint"].items():
        mk = np.asarray(fit(Image.fromarray((sel([k]) * 255).astype(np.uint8))).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
        shade = np.asarray(fit(Image.open(gdir("clay")).convert("L")), np.float32)[..., None] / 160   # (fit: whole-panel regions)
        if r.get("paint_norm"):   # light and shade around the card colour itself (each material's mean shade = 1): with
            # a fixed divisor every dark clay colour became the same near-black brown
            sk = shade[..., 0][np.asarray(fit(Image.fromarray((sel([k]) * 255).astype(np.uint8)))) > 127]
            shade = np.clip(shade / max(sk.mean(), 1e-3) if sk.size else shade, 0.6, 1.3)
        a = a * (1 - mk) + np.clip(np.asarray(col, np.float32) * shade, 0, 255) * mk
    for k, (col, frac) in r.get("heads", {}).items():   # the top of a figure is its head: paint the hair there
        ys = np.nonzero(sel([k]).any(1))[0]; top = ys.min() + frac * (ys.max() - ys.min())
        hm = sel([k]).copy(); hm[int(top):] = False
        mk = np.asarray(Image.fromarray((hm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
        a = a * (1 - mk) + np.asarray(col, np.float32) * mk
    crop = Image.fromarray(a.clip(0, 255).astype(np.uint8))
if r.get("paint_dots"):   # crowns as scattered round dots inside a material (flat blocks of colour were painted over)
    a = np.asarray(crop, np.float32).copy(); rd = np.random.default_rng(5); H_, W_ = a.shape[:2]
    zf = r["size"][0] / (x1 - x0) if not r.get("zoom") else 1.0       # panel px -> crop px
    for k, (col, rad, dens) in r["paint_dots"].items():
        mk = sel([k]) if r.get("zoom") else np.asarray(fit(Image.fromarray((sel([k]) * 255).astype(np.uint8)))) > 127
        ys, xs = np.nonzero(mk); rad = rad * zf
        lay = Image.new("L", (W_, H_), 0); dl = ImageDraw.Draw(lay)
        for i in rd.choice(len(xs), int(len(xs) * dens / (3.14 * rad * rad)) or 1, replace=False) if len(xs) else []:
            rr_ = rad * rd.uniform(0.7, 1.2); x_, y_ = xs[i], ys[i]
            if k in r.get("dot_cones", ()):   # a conifer seen at a slant from above: a small pointed shape, tip up
                dl.polygon([(x_, y_ - 1.6 * rr_), (x_ + 0.75 * rr_, y_ + 0.8 * rr_), (x_ - 0.75 * rr_, y_ + 0.8 * rr_)], fill=255)
            elif k in r.get("dot_sticks", ()):   # a dead tree: a thin pale upright stroke, a short side branch
                dl.line([(x_, y_ + rr_), (x_, y_ - 2.2 * rr_)], fill=255, width=max(2, int(rr_ * 0.3)))
                dl.line([(x_, y_ - 0.8 * rr_), (x_ + 0.7 * rr_, y_ - 1.6 * rr_)], fill=255, width=max(1, int(rr_ * 0.2)))
            else: dl.ellipse([x_ - rr_, y_ - rr_, x_ + rr_, y_ + rr_], fill=255)
        al = np.asarray(lay.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
        a = a * (1 - al) + np.asarray(col, np.float32) * al
    crop = Image.fromarray(a.clip(0, 255).astype(np.uint8))
pm = m   # paste mask: by default the repaint mask; paste_grow pastes only the objects and their shadows (no halo)
if r.get("paste_grow"):
    pk = [k for k in r["mats"] if k != "shadow"] if r.get("shadow_darken") else r["mats"]
    pm = Image.fromarray((sel(pk) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(r["paste_grow"])).filter(ImageFilter.GaussianBlur(4))
shadow_small = None
if r.get("shadow_darken"):   # cast shadows: darken the base's own ground (a repainted patch of road shows as a block)
    sm = Image.fromarray((sel(["shadow"]) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    fade = Image.new("L", sm.size, 0); fw_, fh_ = sm.size; d_ = fw_ // 8   # and fade out before the box edge
    ImageDraw.Draw(fade).rectangle([d_, d_, fw_ - d_, fh_ - d_], fill=255)
    sm = ImageChops.multiply(sm, fade.filter(ImageFilter.GaussianBlur(d_ // 2)))
    shadow_small = np.asarray(sm.resize((x1 - x0, y1 - y0), Image.LANCZOS), np.float32)[..., None] / 255 * r["shadow_darken"]
mask_small = pm.resize((x1 - x0, y1 - y0), Image.LANCZOS) if r.get("zoom") else pm.crop(r["box"])
REF = upload(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", r["ref"])) if r.get("ref") else None
files = {}
for tag, im in (("crop", crop), ("mask", fit(m.convert("RGB"))),
                ("depth", fit(Image.open(gdir("depth")).convert("RGB"))), ("edges", fit(edges_im.convert("RGB")))):
    p = os.path.join(out, f"{name}-{tag}.png"); im.save(p); files[tag] = upload(p)
if r.get("pose_cn"):
    p = os.path.join(out, f"{name}-pose.png"); fit(Image.open(gdir("pose")).convert("RGB")).save(p); r["_pose_name"] = upload(p)
client = str(uuid.uuid4()); log = []; t0 = time.time()
for seed in seeds:
    pid = post({"prompt": graph(r, files["crop"], files["mask"], files["depth"], files["edges"], seed), "client_id": client})["prompt_id"]
    while True:
        h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid).read())
        if pid in h and h[pid].get("outputs"): break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error": sys.exit(json.dumps(h[pid]["status"])[:2000])
        time.sleep(3)
    im = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    fn = os.path.join(out, f"{name}-s{seed}.png"); open(fn, "wb").write(urllib.request.urlopen(HOST + "/view?" + q).read())
    patch = Image.open(fn).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)
    if r.get("tone"):   # keep the new detail but the base's broad colour: no pale halo around the region
        orig = base.crop(r["box"]); b = lambda im: np.asarray(im.filter(ImageFilter.GaussianBlur(r["tone"])), np.float32)
        patch = Image.fromarray(np.clip(np.asarray(patch, np.float32) + b(orig) - b(patch), 0, 255).astype(np.uint8))
    if r.get("haze"):   # distance in fog: blend the patch a little toward the base's own mean colour there
        fog = np.asarray(base.crop(r["box"]), np.float32).reshape(-1, 3).mean(0)
        patch = Image.fromarray((np.asarray(patch, np.float32) * (1 - r["haze"]) + fog * r["haze"]).clip(0, 255).astype(np.uint8))
    if r.get("halo"):   # the watercolour leaves pale paper round a repainted subject: wherever the patch is pale (light,
        lmin, smax = r["halo"][:2]   # grey) and lighter than the base, keep the base (hair and skin are neither)
        psmax = r["halo"][2] if len(r["halo"]) > 2 else smax   # (a warmer limit for the patch: an orange wash too)
        pa_, ba_ = np.asarray(patch, np.float32), np.asarray(base0.crop(r["box"]), np.float32)
        L_, sat_ = pa_.mean(-1), (pa_.max(-1) - pa_.min(-1)) / np.maximum(pa_.max(-1), 1)
        bs_ = (ba_.max(-1) - ba_.min(-1)) / np.maximum(ba_.max(-1), 1)   # and only where the base is pale too (its sky,
        hm_ = ((L_ > lmin) & (sat_ < psmax) & (L_ > ba_.mean(-1) + 4) & (ba_.mean(-1) > lmin) & (bs_ < smax)).astype(np.float32)   # not a cheek)
        hm_ = np.asarray(Image.fromarray((hm_ * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
        patch = Image.fromarray((pa_ * (1 - hm_) + ba_ * hm_).clip(0, 255).astype(np.uint8))
    comp = base0.copy()
    if shadow_small is not None:
        a_ = np.asarray(comp.crop(r["box"]), np.float32) * (1 - shadow_small)
        comp.paste(Image.fromarray(a_.clip(0, 255).astype(np.uint8)), (x0, y0))
    comp.paste(patch, (x0, y0), mask_small)
    comp.save(os.path.join(out, f"{os.path.splitext(os.path.basename(base_p))[0]}-{name}-s{seed}.png"))
    print("saved %s (%.0fs)" % (os.path.basename(fn), time.time() - t0), flush=True)
    log.append(dict(region=name, seed=seed, base=os.path.basename(base_p), **{k: v for k, v in r.items() if k not in ("mats", "paint", "heads", "paint_dots", "dot_cones", "dot_sticks")}, paint_dots=r.get("paint_dots"), heads=r.get("heads"), paint=r.get("paint"),
                    mats=r["mats"], positive=STYLE + ", " + r["pos"], negative=r.get("neg_base", NEG) + ", " + r["neg"]))
json.dump(log, open(os.path.join(out, f"settings-{name}.json"), "w"), indent=1)
print("done")
