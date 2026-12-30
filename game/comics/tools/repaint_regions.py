"""Region repaint for panel A2: the mare's body and legs, then the cart and its load.
Each region is cropped from the base, enlarged, repainted under a soft mask with a drawn guide
(depth for the mare, line art for the cart) through the union ControlNet, and pasted back.
A region without a guide is repainted without ControlNet; "paint" shapes are drawn on the image first.
Run with ComfyUI's venv python (needs PIL): python -I repaint_regions.py <comics_dir> <base.png> <out_subdir> [region,region]"""
import json, sys, os, time, uuid, urllib.request, urllib.parse, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HOST = "http://127.0.0.1:8188"
COMICS, BASE, SUB = sys.argv[1], sys.argv[2], sys.argv[3]
ONLY = sys.argv[4].split(",") if len(sys.argv) > 4 and sys.argv[4] != "all" else None
# optional fixed seed per region, e.g. "mare=2,cart=2,tamlegs=1": one composite with those picks
PICK = dict((k, int(v)) for k, v in (x.split("=") for x in sys.argv[5].split(","))) if len(sys.argv) > 5 else None
OUT = os.path.join(COMICS, "style-test", SUB); os.makedirs(OUT, exist_ok=True)
CKPT = "RealVisXL_V5.0_Lightning_fp16.safetensors"
INK = "art_watercolor_ink_sketch_v1.safetensors"; GRIM = "DarkGrimFantasyXL-000004.safetensors"
CN = "controlnet-union-sdxl-promax.safetensors"
STYLE = "artinkwatercolor, drkms, dark, ink and watercolor dark fantasy illustration, muted palette"
BASE_NEG = ("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, 3d render, oversaturated, "
            "white background, white paper, vignette, halo, blurry")
SEEDS = [1, 2]
FULL = (1216, 832)

def mare_guide():
    """Depth guide (lighter = nearer): deeper barrel, shorter thick legs, Tam's boots beyond her belly."""
    g = Image.new("L", FULL, 0); d = ImageDraw.Draw(g)
    for y in range(FULL[1]):                                   # ground, as in the depth maps
        d.line([(0, y), (FULL[0], y)], fill=int(40 + max(0, y - 260) / (832 - 260) * 190))
    d.line([(588, 520), (584, 646)], fill=170, width=18)       # Tam's legs, beyond the mare
    d.line([(616, 520), (622, 642)], fill=170, width=18)
    d.ellipse([405, 300, 732, 540], fill=184)                   # barrel of the body
    d.polygon([(470, 330), (430, 245), (385, 232), (350, 262), (372, 300), (420, 360), (450, 440)], fill=184)
    for x0, x1 in ((448, 440), (494, 488), (650, 646), (700, 698)):   # four legs, thick, ending in hooves
        d.line([(x0, 500), (x1, 650)], fill=186, width=28)
        d.ellipse([x1 - 18, 640, x1 + 18, 672], fill=186)
    d.line([(728, 380), (750, 560)], fill=182, width=14)        # tail
    return g.filter(ImageFilter.GaussianBlur(3)).convert("RGB")

def cart_guide():
    """Line art (white on black): two-wheeled cart, eight barrels on their sides, two small casks on top."""
    g = Image.new("L", FULL, 0); d = ImageDraw.Draw(g)
    d.polygon([(770, 402), (968, 396), (968, 470), (770, 476)], outline=255, width=3)   # cart bed side
    for y in (424, 448): d.line([(770, y + 2), (968, y - 2)], fill=255, width=2)       # planks
    cx, cy, r = 872, 488, 58                                                            # one big wheel
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=4)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], outline=255, width=3)
    for k in range(10):
        a = k * math.pi / 5
        d.line([(cx + 9 * math.cos(a), cy + 9 * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], fill=255, width=2)
    d.line([(770, 430), (712, 414)], fill=255, width=3)                                 # shafts to the mare
    def barrel(x, y, w, h):                                                             # end of a barrel lying on its side
        d.ellipse([x, y, x + w, y + h], outline=255, width=3)
        d.ellipse([x + w * 0.18, y + h * 0.18, x + w * 0.82, y + h * 0.82], outline=255, width=2)
    for i in range(5): barrel(776 + i * 38, 360, 38, 40)        # bottom row: 5
    for i in range(3): barrel(795 + i * 38, 324, 38, 40)        # second row: 3 (8 barrels)
    for i in range(2): barrel(820 + i * 34, 298, 28, 28)        # two small brandy casks on top
    return g.convert("RGB")

REGIONS = [
 dict(name="mare", box=(395, 285, 795, 705), size=(976, 1024), guide=mare_guide, cn_type="depth", cn=(0.65, 0.7), denoise=0.72,
      keep=[[(395, 285), (482, 285), (482, 400), (440, 470), (395, 470)],                 # Rand's arm, the mare's head and neck
            [(520, 285), (660, 285), (660, 322), (520, 335)]],                           # Tam's chest above her back
      area=[[(405, 318), (520, 330), (660, 318), (740, 330), (790, 560), (720, 690), (420, 690), (400, 520)]],
      pos=("a large sturdy shaggy brown draft mare walking on a muddy forest road, side view, deep heavy barrel body, "
           "(short thick strong legs with shaggy fetlocks:1.25), big hooves, exactly four legs, leather harness, "
           "behind her the dark wool breeches and boots of a man walking on her far side, misty winter forest"),
      neg="racehorse, thoroughbred, long thin legs, extra legs, five legs, pale legs, ghostly legs, deformed horse, foal"),
 dict(name="cart", box=(752, 280, 992, 560), size=(880, 1024), guide=cart_guide, cn_type="canny/lineart/anime_lineart/mlsd", cn=(0.6, 0.65), denoise=0.85,
      keep=[[(752, 330), (772, 330), (772, 560), (752, 560)]],                            # the mare's tail
      area=[[(760, 288), (990, 288), (990, 556), (760, 556)]],
      pos=("a small two-wheeled wooden farm cart with one large spoked wheel, loaded with (a neat pyramid of wooden "
           "barrels lying on their sides:1.3), dark oak staves, iron hoops, two small brandy casks on top, "
           "on a muddy forest road, misty winter forest"),
      neg="sacks, bundles, cloth, tarp, logs, four wheels, wagon, people"),
 dict(name="tamlegs", box=(520, 420, 700, 680), size=(704, 1024), guide=None, denoise=0.95,
      # Under a horse the model turns any legs into horse legs, so Tam's are left hidden behind hers:
      # only road and fog show beneath her belly.
      paint=[],
      keep=[], area=[[(556, 482), (642, 482), (646, 652), (556, 652)]],
      pos=("an empty muddy forest road, wet ruts and puddles, pale fog, bare brown undergrowth in the distance"),
      neg="horse, animal, legs, feet, boots, hooves, person, stilts, poles"),
]

def mask_for(r):
    m = Image.new("L", FULL, 0); d = ImageDraw.Draw(m)
    for p in r["area"]: d.polygon(p, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(10))
    keep = Image.new("L", FULL, 255); kd = ImageDraw.Draw(keep)
    for p in r["keep"]: kd.polygon(p, fill=0)
    m = Image.composite(m, Image.new("L", FULL, 0), keep.filter(ImageFilter.GaussianBlur(4)))
    edge = Image.new("L", FULL, 0); x0, y0, x1, y1 = r["box"]           # fade to zero before the crop edge: no seams
    ImageDraw.Draw(edge).rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], fill=255)
    return ImageChops.multiply(m, edge.filter(ImageFilter.GaussianBlur(6)))

def upload(path):
    b = uuid.uuid4().hex; data = open(path, "rb").read()
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{os.path.basename(path)}\"\r\n"
            "Content-Type: image/png\r\n\r\n").encode() + data + \
           f"\r\n--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(HOST + "/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b})
    return json.load(urllib.request.urlopen(req))["name"]

def post(path, data):
    req = urllib.request.Request(HOST + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e: sys.exit("rejected: " + e.read().decode()[:2000])

def graph(r, crop, mask, guide, seed):
    g = {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": 0.5, "strength_clip": 0.5}},
     "27": {"class_type": "DifferentialDiffusion", "inputs": {"model": ["3", 0]}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + r["pos"]}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": BASE_NEG + ", " + r["neg"]}},
     "10": {"class_type": "LoadImage", "inputs": {"image": crop}},
     "11": {"class_type": "LoadImageMask", "inputs": {"image": mask, "channel": "red"}},
     "12": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["1", 2]}},
     "13": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["12", 0], "mask": ["11", 0]}},
     "7": {"class_type": "KSampler", "inputs": {"model": ["27", 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["13", 0],
           "seed": seed, "steps": 7, "cfg": 1.8, "sampler_name": "dpmpp_sde", "scheduler": "karras", "denoise": r["denoise"]}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_region"}},
    }
    if r["guide"]:   # drawn guide through the union ControlNet
        g.update({
         "14": {"class_type": "LoadImage", "inputs": {"image": guide}},
         "16": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": CN}},
         "17": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["16", 0], "type": r["cn_type"]}},
         "18": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["4", 0], "negative": ["5", 0], "control_net": ["17", 0],
                "image": ["14", 0], "strength": r["cn"][0], "start_percent": 0.0, "end_percent": r["cn"][1], "vae": ["1", 2]}},
        })
        g["7"]["inputs"]["positive"] = ["18", 0]; g["7"]["inputs"]["negative"] = ["18", 1]
    return g

def run(pid):
    while True:
        h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid).read())
        if pid in h and h[pid].get("outputs"): break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error":
            sys.exit("error: " + json.dumps(h[pid]["status"])[:2000])
        time.sleep(3)
    im = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    return urllib.request.urlopen(HOST + "/view?" + q).read()

client = str(uuid.uuid4()); log = []; t0 = time.time()
for seed in ([0] if PICK else SEEDS):
    cur = Image.open(BASE).convert("RGB")
    for r in REGIONS:                                   # regions in order: each pastes onto the previous result
        x0, y0, x1, y1 = r["box"]; size = r["size"]
        if ONLY and r["name"] not in ONLY: continue
        d = ImageDraw.Draw(cur)
        for p in r.get("paint", []):
            if p[0] == "poly": d.polygon(p[1], fill=p[2])
            elif p[0] == "line": d.line(p[1], fill=p[2], width=p[3])
            elif p[0] == "ellipse": d.ellipse(p[1], fill=p[2])
        rs = PICK.get(r["name"], 1) if PICK else seed
        m = mask_for(r); guide = r["guide"]() if r["guide"] else Image.new("RGB", FULL, 0)
        paths = {}
        for tag, im in (("crop", cur.crop(r["box"]).resize(size, Image.LANCZOS)),
                        ("mask", m.crop(r["box"]).resize(size, Image.LANCZOS).convert("RGB")),
                        ("guide", guide.crop(r["box"]).resize(size, Image.LANCZOS))):
            paths[tag] = os.path.join(OUT, f"{r['name']}-{tag}.png"); im.save(paths[tag])
        up = {k: upload(v) for k, v in paths.items()}
        pid = post("/prompt", {"prompt": graph(r, up["crop"], up["mask"], up["guide"], rs), "client_id": client})["prompt_id"]
        fn = os.path.join(OUT, f"{r['name']}-s{rs}.png"); open(fn, "wb").write(run(pid))
        patch = Image.open(fn).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)
        cur.paste(patch, (x0, y0), m.crop(r["box"]))
        print("saved %s (%.0fs)" % (os.path.basename(fn), time.time() - t0), flush=True)
        log.append(dict(file=os.path.basename(fn), region=r["name"], seed=rs, box=r["box"], denoise=r["denoise"],
                        cn_type=r.get("cn_type"), cn=r.get("cn"), paint=r.get("paint"), positive=STYLE + ", " + r["pos"],
                        negative=BASE_NEG + ", " + r["neg"], base=os.path.basename(BASE)))
    cur.save(os.path.join(OUT, "p02-regions-pick.png" if PICK else f"p02-regions-s{seed}.png"))
json.dump(log, open(os.path.join(OUT, "settings.json"), "w"), indent=1)
print("done")
