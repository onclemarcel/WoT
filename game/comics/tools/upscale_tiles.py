"""Upscale a finished panel 2x: Lanczos, then a low-denoise repaint in overlapping 1024 px tiles with the union
ControlNet in "tile" mode (keeps every shape, adds detail), Cheyenne + c-mix; tiles blended with feathered edges.
Optionally re-paste small objects from their zoomed repaint (sharper than any upscale of a 20 px speck).

Usage (ComfyUI venv python, -I):
  python upscale_tiles.py <panel.png> <out.png> [--seed N] [--denoise D] [--cn S] [--cn-end E]
         [--prompt eagle|panorama|road] [--travellers <zoom.png> <blockout_dir> --trav eagle|road] [--save-tiles <tiles.png> | --tiles <tiles.png>]
  Eagle panel (Dec 30): --denoise 0.6 --cn 0.6 --cn-end 0.8. Lower denoise adds nothing; a weaker or shorter
  tile guide redraws the bird's-eye view as a side-on landscape.
"""
import argparse, json, os, sys, time, uuid, urllib.request, urllib.parse
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blockout import NAMES
from render_blockout import CKPT, INK, GRIM, CN, STYLE, NEG, upload, post

HOST = "http://127.0.0.1:8188"
TILE, OVERLAP = 1024, 192
# keep each prompt generic: at this denoise it only sets the texture; small nouns would be drawn big
PROMPTS = {
 "eagle": ("top-down aerial view from directly above, a dense forest canopy of leafless grey treetops seen from above, a farm "
           "clearing with bare brown fields and small thatched buildings, a dirt road, dark clumps of fir trees, a few pale "
           "dead trees, late winter, pale morning light, fine ink linework"),   # mix: locations/westwood/look.md (Dec 31)
 "panorama": ("vast panoramic landscape seen from far away, dark mountains wrapped in grey cloud, rolling bare hills of pale "
              "ochre sand, a dense forest of leafless grey and brown trees, stormy grey sky, cold wind, early spring, "
              "fine ink linework"),
 "road": ("a long dirt road through a tangled winter forest seen from a few metres up, leafless grey-brown trees with "
          "fine bare branches, dark clumps of pines and firs, a few pale grey dead trees, brown forest floor of dead "
          "leaves and stones, fog ahead, cold dull light, fine ink linework"),   # locations/westwood/look.md
 # panel 4: people at medium size, so the tile negatives must not ban people or horses (NEGS)
 "front": ("two men in medieval wool cloaks walking toward the viewer beside a shaggy brown cart mare on a forest dirt road, "
           "leafless grey-brown trees, dark pines, fog down the road, cold dull light, fine ink linework, detailed faces"),
}
NEG_X = "people, animals, horse, sheep, giant, snow, blurry, smooth, plastic"
NEGS = {"front": NEG.replace("horse, horses, cattle, animals, people, ", "") + ", extra people, giant, snow, blurry, smooth, plastic, deformed face"}
# the travellers' zoomed repaint: its panel box, the block-out view of its mask, the shadow strength and whether the
# shadows fade before the box edge (as repaint_blockout_region.py, regions eagle-travellers and road-travellers)
TRAV = {"eagle": dict(box=(764, 495, 812, 525), view="travellers", grow=11, shadow=0.45, fade=False),
        "road": dict(box=(588, 460, 728, 572), view="roadtrav", grow=9, shadow=0.35, fade=True, haze=0.22),
        # panel 4's rider (region front-rider): a whole-panel view, so its mats are cropped to the box; no shadows
        "front-rider": dict(box=(274, 540, 374, 640), view="front", crop=True, mats=["rider"], grow=5, shadow=0.0, fade=False, haze=0.45)}
TRAV_MATS = ["bela", "bela_dark", "cart", "barrel", "rand", "tam", "wood", "iron", "skin", "hair_rand", "hair_tam", "shadow"]


def graph(tile_name, seed, denoise, cn, pos):
    return {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": 0.3, "strength_clip": 0.3}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + pos}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEGS.get(PRESET, NEG + ", " + NEG_X)}},
     "10": {"class_type": "LoadImage", "inputs": {"image": tile_name}},
     "12": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["1", 2]}},
     "22": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": CN}},
     "23": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["22", 0], "type": "tile"}},
     "25": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["4", 0], "negative": ["5", 0], "control_net": ["23", 0],
            "image": ["10", 0], "strength": cn, "start_percent": 0.0, "end_percent": CN_END, "vae": ["1", 2]}},
     "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["25", 0], "negative": ["25", 1], "latent_image": ["12", 0],
           "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": denoise}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_upscale"}},
    }


def run(g):
    pid = post({"prompt": g, "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid).read())
        if pid in h and h[pid].get("outputs"): break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error": sys.exit(json.dumps(h[pid]["status"])[:2000])
        time.sleep(2)
    im = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    import io
    return Image.open(io.BytesIO(urllib.request.urlopen(HOST + "/view?" + q).read())).convert("RGB")


def starts(n):
    """Tile origins covering n pixels with TILE-sized tiles overlapping by at least OVERLAP."""
    if n <= TILE: return [0]
    k = int(np.ceil((n - OVERLAP) / (TILE - OVERLAP)))
    return [round(i * (n - TILE) / (k - 1)) for i in range(k)]


def feather(w, h, f):
    """Weight map: 1 inside, ramping to ~0 over f pixels at each edge."""
    rx = np.clip((np.minimum(np.arange(w), np.arange(w)[::-1]) + 0.5) / f, 0.01, 1)
    ry = np.clip((np.minimum(np.arange(h), np.arange(h)[::-1]) + 0.5) / f, 0.01, 1)
    return np.outer(ry, rx)[..., None]


ap = argparse.ArgumentParser()
ap.add_argument("panel"); ap.add_argument("out")
ap.add_argument("--seed", type=int, default=1); ap.add_argument("--denoise", type=float, default=0.6)
ap.add_argument("--cn", type=float, default=0.6, help="tile ControlNet strength")
ap.add_argument("--cn-end", type=float, default=0.8, help="tile ControlNet end percent")
ap.add_argument("--travellers", nargs=2, metavar=("ZOOM_PNG", "BLOCKOUT_DIR"))
ap.add_argument("--trav", default="eagle", choices=sorted(TRAV), help="which travellers' repaint (box and mask)")
ap.add_argument("--prompt", default="eagle", choices=sorted(PROMPTS), help="tile prompt preset")
ap.add_argument("--save-tiles", help="also save the tile pass alone (before any paste)")
ap.add_argument("--tiles", help="reuse a saved tile pass instead of running it")
a = ap.parse_args(); CN_END = a.cn_end; PRESET = a.prompt

src = Image.open(a.panel).convert("RGB"); W, H = src.size[0] * 2, src.size[1] * 2
if a.tiles:        # reuse an earlier tile pass (only the paste changes)
    res = Image.open(a.tiles).convert("RGB")
else:
    big = src.resize((W, H), Image.LANCZOS)
    acc = np.zeros((H, W, 3)); wsum = np.zeros((H, W, 1)); t0 = time.time()
    tmp = os.path.join(os.path.dirname(os.path.abspath(a.out)), "_tile.png")
    for y in starts(H):
        for x in starts(W):
            big.crop((x, y, x + TILE, y + TILE)).save(tmp)
            out = run(graph(upload(tmp), a.seed, a.denoise, a.cn, PROMPTS[a.prompt]))
            wgt = feather(TILE, TILE, OVERLAP / 2)
            acc[y:y + TILE, x:x + TILE] += np.asarray(out, float) * wgt; wsum[y:y + TILE, x:x + TILE] += wgt
            print("tile %d,%d (%.0fs)" % (x, y, time.time() - t0), flush=True)
    os.remove(tmp)
    res = Image.fromarray((acc / wsum).clip(0, 255).astype(np.uint8))
    if a.save_tiles: res.save(a.save_tiles)

if a.travellers:   # re-paste the travellers from their 21x repaint, now at 2x: 10.7x sharper than the panel had them
    zoom_p, bdir = a.travellers
    tv = TRAV[a.trav]; x0, y0, x1, y1 = (v * 2 for v in tv["box"]); bw, bh = x1 - x0, y1 - y0
    zoom = Image.open(zoom_p).convert("RGB").resize((bw, bh), Image.LANCZOS)
    if tv.get("haze"):   # as in the panel: a little fog over them
        fog = np.asarray(res.crop((x0, y0, x1, y1)), np.float32).reshape(-1, 3).mean(0)
        zoom = Image.fromarray((np.asarray(zoom, np.float32) * (1 - tv["haze"]) + fog * tv["haze"]).clip(0, 255).astype(np.uint8))
    mats = np.array(Image.open(os.path.join(bdir, tv["view"] + "-mats.png")))
    if tv.get("crop"): mats = mats[tv["box"][1]:tv["box"][3], tv["box"][0]:tv["box"][2]]   # whole-panel view
    sel = lambda ks: Image.fromarray((np.isin(mats, [NAMES.index(k) for k in ks]) * 255).astype(np.uint8))
    # only the solid objects come from the zoom: its ground no longer matches the new road
    solid = sel([k for k in tv.get("mats", TRAV_MATS) if k != "shadow"]).filter(ImageFilter.MaxFilter(tv["grow"])).filter(ImageFilter.GaussianBlur(3))
    # their cast shadows darken the new road instead
    shadow = sel(["shadow"]).filter(ImageFilter.GaussianBlur(4)).resize((bw, bh), Image.LANCZOS)
    sh = np.asarray(shadow, float) / 255
    if tv["fade"]:   # shadows that run out of the box fade before its edge
        from PIL import ImageDraw
        f = Image.new("L", (bw, bh), 0); d = bw // 8; ImageDraw.Draw(f).rectangle([d, d, bw - d, bh - d], fill=255)
        sh = sh * np.asarray(f.filter(ImageFilter.GaussianBlur(d // 2)), float) / 255
    reg = np.asarray(res.crop((x0, y0, x1, y1)), float) * (1 - tv["shadow"] * sh[..., None])
    res.paste(Image.fromarray(reg.clip(0, 255).astype(np.uint8)), (x0, y0))
    res.paste(zoom, (x0, y0), solid.resize((bw, bh), Image.LANCZOS))
    print("travellers re-pasted", flush=True)

res.save(a.out)
json.dump(dict(panel=os.path.basename(a.panel), scale=2, tile=TILE, overlap=OVERLAP, seed=a.seed, denoise=a.denoise,
               tile_cn=a.cn, tile_cn_end=a.cn_end, ckpt=CKPT, loras={"ink": 0.7, "grim": 0.3}, positive=STYLE + ", " + PROMPTS[a.prompt], negative=NEGS.get(PRESET, NEG + ", " + NEG_X),
               travellers=a.travellers, trav=a.trav if a.travellers else None),
          open(os.path.splitext(a.out)[0] + "-settings.json", "w"), indent=1)
print("saved", a.out, "%dx%d" % (W, H))
