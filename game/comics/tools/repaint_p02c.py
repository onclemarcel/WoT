"""Per-character repaint of panel 2 (base p02-depth-c-s5555, painted prop guides) with IP-Adapter references.
Run with ComfyUI's venv python (needs PIL): python -I repaint_p02.py <comics_dir>
Steps: crop each figure, enlarge to 832x1216, masked img2img with that character's face + body references,
then paste back with a feathered mask. Saves crops, candidates and composites in style-test/repaint/."""
import json, sys, os, time, uuid, urllib.request, urllib.parse, itertools
from PIL import Image, ImageDraw, ImageFilter

HOST = "http://127.0.0.1:8188"
COMICS = sys.argv[1]
OUT = os.path.join(COMICS, "style-test", "repaint-c"); os.makedirs(OUT, exist_ok=True)
BASE = os.path.join(COMICS, "style-test", "p02-depth-c-s5555.png")
CH = os.path.join(COMICS, "characters")
CKPT = "RealVisXL_V5.0_Lightning_fp16.safetensors"
INK = "art_watercolor_ink_sketch_v1.safetensors"; GRIM = "DarkGrimFantasyXL-000004.safetensors"
CN = "controlnet-union-sdxl-promax.safetensors"
IPA_BODY = "ip-adapter-plus_sdxl_vit-h.safetensors"; IPA_FACE = "ip-adapter-plus-face_sdxl_vit-h.safetensors"
CLIPV = "CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors"
W, H = 832, 1216

STYLE = "artinkwatercolor, drkms, dark, ink and watercolor dark fantasy illustration, muted palette"
BASE_NEG = ("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, modern clothing, "
            "frock coat, waistcoat, 19th century, top hat, 3d render, oversaturated, rider, horseback, sword, "
            "trench coat, collared shirt, lapels, buttons, trousers, jacket, robin hood, bright green, white background, white paper, blank paper, vignette, halo, glow, sleeveless")
FIG = {
 "rand": dict(
   box=(130, 215, 470, 712),
   polys=[[(205, 280), (372, 280), (390, 580), (345, 602), (225, 602), (198, 480)],
          [(262, 570), (356, 570), (356, 705), (262, 705)],
          [(190, 290), (236, 290), (250, 690), (200, 690)]],          # bow on his outer side
   ellipses=[(243, 226, 322, 314)],
   cut=[[(395, 205), (480, 205), (480, 480), (395, 480)]],            # the mare's head and neck stay
   guides=[("arc", (178, 292, 252, 688), 100, 260, (78, 52, 32), 7),   # longbow limb, curved outward
           ("line", [(214, 300), (214, 680)], (170, 160, 140), 2)],    # bowstring
   pos=("medium shot of a tall young man walking on a muddy forest road beside a brown draft horse, "
        "three-quarter view, a tall young man of about eighteen, youthful slightly naive open face, boyish, broad "
        "shoulders but lean, long limbs, (warm chestnut-auburn hair:1.45), (dark red-brown hair:1.2), short shaggy "
        "hair, (gray eyes:1.1), clean-shaven, (heavy earth-brown wool cloak blown back by the wind:1.35), hood down, "
        "gray-green wool tunic belted at the waist, laced undyed linen shirt, quiver of arrows at the hip, (holding a "
        "tall plain wooden longbow upright in his hand:1.3), foggy winter forest behind him"),
   neg=("old man, gray hair, white hair, beard, stubble, mustache, mature face, wrinkles, hood up, staff, walking "
        "stick, cane, red clothing, maroon, ginger, bright orange hair, bulky, muscular"),
   ref=("rand/ref/rand-body.png", "rand/ref/rand-face.png")),
 "tam": dict(
   box=(480, 100, 740, 480),
   polys=[[(528, 276), (648, 276), (650, 330), (526, 330)],
          [(636, 100), (670, 100), (668, 330), (636, 330)]],           # spear above his shoulder
   ellipses=[(558, 226, 618, 302)],
   cut=[[(480, 334), (740, 316), (740, 480), (480, 480)]],            # the mare's back stays
   guides=[("line", [(653, 150), (650, 330)], (92, 66, 42), 6),       # spear shaft
           ("poly", [(653, 104), (663, 134), (653, 156), (643, 134)], (120, 120, 118))],  # broad iron blade
   pos=("medium shot of a stocky middle-aged man walking behind a brown draft horse, seen above the horse's back, "
        "three-quarter view, a stocky middle-aged farmer of about fifty, thick chest, broad shoulders, upright "
        "soldier's bearing, broad square face, sun-roughened lined cheeks, (short grizzled gray hair with a sprinkling "
        "of black:1.2), short gray stubble, calm steady expression, (brown wool cloak flapping in the wind:1.35), hood "
        "down, (holding a tall spear with a broad iron blade at the top:1.3) upright as a walking staff, "
        "foggy winter forest behind him"),
   neg=("hood up, hooded, young man, woman, long hair, long beard, wizard, frail old man, fat, sickle, scythe, "
        "knife, axe"),
   ref=("tam/ref/tam-body.png", "tam/ref/tam-face.png")),
}
DENOISE = [0.7]; SEEDS = [1, 2]
IPW_BODY, IPW_FACE = 0.3, 0.75

def base_mask(f, size):
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    for p in f["polys"]: d.polygon(p, fill=255)
    for e in f["ellipses"]: d.ellipse(e, fill=255)
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14))
    keep = Image.new("L", size, 255); kd = ImageDraw.Draw(keep)
    for c in f["cut"]: kd.polygon(c, fill=0)
    keep = keep.filter(ImageFilter.GaussianBlur(3))
    return Image.composite(m, Image.new("L", size, 0), keep)

def draw_guides(im, f):
    d = ImageDraw.Draw(im)
    for g in f["guides"]:
        if g[0] == "arc": d.arc(g[1], g[2], g[3], fill=g[4], width=g[5])
        elif g[0] == "line": d.line(g[1], fill=g[2], width=g[3])
        elif g[0] == "poly": d.polygon(g[1], fill=g[2])

def fog(path, tag):
    """Replace the pale paper of a reference with the scene's fog tone, so no white is pulled in."""
    im = Image.open(path).convert("RGB"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if min(r, g, b) > 200 and max(r, g, b) - min(r, g, b) < 45: px[x, y] = (196, 186, 170)
    out = os.path.join(OUT, f"ref-{tag}-fog.png"); im.save(out); return out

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

def graph(f, crop, mask, body, face, seed, denoise):
    return {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": 0.5, "strength_clip": 0.5}},
     "20": {"class_type": "CLIPVisionLoader", "inputs": {"clip_name": CLIPV}},
     "21": {"class_type": "IPAdapterModelLoader", "inputs": {"ipadapter_file": IPA_BODY}},
     "22": {"class_type": "IPAdapterModelLoader", "inputs": {"ipadapter_file": IPA_FACE}},
     "23": {"class_type": "LoadImage", "inputs": {"image": body}},
     "24": {"class_type": "LoadImage", "inputs": {"image": face}},
     "25": {"class_type": "IPAdapterAdvanced", "inputs": {"model": ["3", 0], "ipadapter": ["21", 0], "image": ["23", 0], "clip_vision": ["20", 0],
            "weight": IPW_BODY, "weight_type": "linear", "combine_embeds": "concat", "start_at": 0.0, "end_at": 0.6, "embeds_scaling": "V only"}},
     "26": {"class_type": "IPAdapterAdvanced", "inputs": {"model": ["25", 0], "ipadapter": ["22", 0], "image": ["24", 0], "clip_vision": ["20", 0],
            "weight": IPW_FACE, "weight_type": "linear", "combine_embeds": "concat", "start_at": 0.0, "end_at": 1.0, "embeds_scaling": "V only"}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + f["pos"]}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": BASE_NEG + ", " + f["neg"]}},
     "10": {"class_type": "LoadImage", "inputs": {"image": crop}},
     "11": {"class_type": "LoadImageMask", "inputs": {"image": mask, "channel": "red"}},
     "12": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["1", 2]}},
     "13": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["12", 0], "mask": ["11", 0]}},
     # blurred canny: keeps the silhouette and pose, drops the old face's lines
     "14": {"class_type": "ImageBlur", "inputs": {"image": ["10", 0], "blur_radius": 9, "sigma": 4.0}},
     "15": {"class_type": "Canny", "inputs": {"image": ["14", 0], "low_threshold": 0.12, "high_threshold": 0.3}},
     "16": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": CN}},
     "17": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["16", 0], "type": "canny/lineart/anime_lineart/mlsd"}},
     "18": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["4", 0], "negative": ["5", 0], "control_net": ["17", 0],
            "image": ["15", 0], "strength": 0.45, "start_percent": 0.0, "end_percent": 0.6, "vae": ["1", 2]}},
     "27": {"class_type": "DifferentialDiffusion", "inputs": {"model": ["26", 0]}},
     "7": {"class_type": "KSampler", "inputs": {"model": ["27", 0], "positive": ["18", 0], "negative": ["18", 1], "latent_image": ["13", 0],
           "seed": seed, "steps": 7, "cfg": 1.8, "sampler_name": "dpmpp_sde", "scheduler": "karras", "denoise": denoise}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_repaint"}},
    }

base = Image.open(BASE).convert("RGB")
guided = base.copy()
for f in FIG.values(): draw_guides(guided, f)
guided.save(os.path.join(OUT, "base-with-guides.png"))
client = str(uuid.uuid4()); jobs = []; prep = {}
for name, f in FIG.items():
    full_mask = base_mask(f, base.size)
    crop = guided.crop(f["box"]).resize((W, H), Image.LANCZOS)
    cmask = full_mask.crop(f["box"]).resize((W, H), Image.LANCZOS)
    cp, mp = os.path.join(OUT, f"{name}-crop.png"), os.path.join(OUT, f"{name}-mask.png")
    crop.save(cp); cmask.convert("RGB").save(mp)
    up = dict(crop=upload(cp), mask=upload(mp), body=upload(fog(os.path.join(CH, f["ref"][0]), name + "-body")), face=upload(fog(os.path.join(CH, f["ref"][1]), name + "-face")))
    prep[name] = full_mask
    for d, s in itertools.product(DENOISE, SEEDS):
        r = post("/prompt", {"prompt": graph(f, up["crop"], up["mask"], up["body"], up["face"], s, d), "client_id": client})
        jobs.append((r["prompt_id"], name, d, s))
print("queued", len(jobs), flush=True)

t0 = time.time(); results = {}; log = []
for pid, name, d, s in jobs:
    while True:
        h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid).read())
        if pid in h and h[pid].get("outputs"): break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error":
            sys.exit("error: " + json.dumps(h[pid]["status"])[:2000])
        time.sleep(3)
    im = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    fn = os.path.join(OUT, f"{name}-d{int(d*100)}-s{s}.png")
    open(fn, "wb").write(urllib.request.urlopen(HOST + "/view?" + q).read())
    results[(name, d, s)] = fn
    log.append(dict(file=os.path.basename(fn), figure=name, denoise=d, seed=s, ipa_body=IPW_BODY, ipa_face=IPW_FACE,
                    refs=FIG[name]["ref"], box=FIG[name]["box"], positive=STYLE + ", " + FIG[name]["pos"],
                    negative=BASE_NEG + ", " + FIG[name]["neg"]))
    print("saved %s (%.0fs)" % (os.path.basename(fn), time.time() - t0), flush=True)
json.dump(log, open(os.path.join(OUT, "settings.json"), "w"), indent=1)

# composites: same denoise and seed for both figures
for d, s in itertools.product(DENOISE, SEEDS):
    out = base.copy()
    for name, f in FIG.items():
        x0, y0, x1, y1 = f["box"]
        patch = Image.open(results[(name, d, s)]).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)
        out.paste(patch, (x0, y0), prep[name].crop(f["box"]))
    out.save(os.path.join(OUT, f"p02-repaint-d{int(d*100)}-s{s}.png"))
print("done")
