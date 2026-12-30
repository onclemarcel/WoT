"""Repaint one region of a panel at a larger scale, guided by the matching crop of its block-out (depth + edges),
with Cheyenne + c-mix. The mask comes from the block-out's material map, so it follows the real shapes.
Usage: python -I repaint_blockout_region.py <region> <base.png> <blockout_dir> <out_dir> [seed ...]   (ComfyUI venv python)"""
import json, sys, os, time, uuid, urllib.request, urllib.parse
import numpy as np
from PIL import Image, ImageFilter, ImageChops, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blockout import NAMES
from render_blockout import CKPT, INK, GRIM, CN, STYLE, NEG, upload, post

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
}

def graph(r, crop, mask, depth, edges, seed):
    g = {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": r["grim"], "strength_clip": r["grim"]}},
     "27": {"class_type": "DifferentialDiffusion", "inputs": {"model": ["43", 0] if r.get("ref") else ["3", 0]}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + r["pos"]}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG + ", " + r["neg"]}},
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
     "7": {"class_type": "KSampler", "inputs": {"model": ["27", 0], "positive": ["26", 0], "negative": ["26", 1], "latent_image": ["13", 0],
           "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": r["denoise"]}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_bregion"}},
    }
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

name, base_p, bdir, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
seeds = [int(x) for x in sys.argv[5:]] or [1, 2]
r = REGIONS[name]; os.makedirs(out, exist_ok=True)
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
edges_im = Image.open(gdir("edges")).convert("L")
if r.get("zoom"):   # only the travellers' own outlines guide: the coarse terrain triangles would be drawn too
    solid = [k for k in r["mats"] if k != "shadow"]   # and not the cast shadows' hard polygons
    near = Image.fromarray((sel(solid) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    edges_im = ImageChops.multiply(edges_im, near)
if r.get("paint"):  # a flat colour guide: their colours on the crop, and the cast shadows darkening the road
    a = np.asarray(crop, np.float32)
    sh = np.asarray(Image.fromarray((sel(["shadow"]) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    a = a * (1 - 0.5 * sh)
    for k, col in r["paint"].items():
        mk = np.asarray(Image.fromarray((sel([k]) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
        shade = np.asarray(Image.open(gdir("clay")).convert("L"), np.float32)[..., None] / 160
        a = a * (1 - mk) + np.clip(np.asarray(col, np.float32) * shade, 0, 255) * mk
    crop = Image.fromarray(a.clip(0, 255).astype(np.uint8))
pm = m   # paste mask: by default the repaint mask; paste_grow pastes only the objects and their shadows (no halo)
if r.get("paste_grow"):
    pm = Image.fromarray((sel(r["mats"]) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(r["paste_grow"])).filter(ImageFilter.GaussianBlur(4))
mask_small = pm.resize((x1 - x0, y1 - y0), Image.LANCZOS) if r.get("zoom") else pm.crop(r["box"])
REF = upload(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", r["ref"])) if r.get("ref") else None
files = {}
for tag, im in (("crop", crop), ("mask", fit(m.convert("RGB"))),
                ("depth", fit(Image.open(gdir("depth")).convert("RGB"))), ("edges", fit(edges_im.convert("RGB")))):
    p = os.path.join(out, f"{name}-{tag}.png"); im.save(p); files[tag] = upload(p)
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
    comp = base0.copy(); comp.paste(patch, (x0, y0), mask_small)
    comp.save(os.path.join(out, f"{os.path.splitext(os.path.basename(base_p))[0]}-{name}-s{seed}.png"))
    print("saved %s (%.0fs)" % (os.path.basename(fn), time.time() - t0), flush=True)
    log.append(dict(region=name, seed=seed, base=os.path.basename(base_p), **{k: v for k, v in r.items() if k not in ("mats", "paint")}, paint=r.get("paint"),
                    mats=r["mats"], positive=STYLE + ", " + r["pos"], negative=NEG + ", " + r["neg"]))
json.dump(log, open(os.path.join(out, f"settings-{name}.json"), "w"), indent=1)
print("done")
