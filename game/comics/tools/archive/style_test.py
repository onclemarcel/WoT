"""Queue the panel 2 style test on a local ComfyUI and save the images.
Usage: python style_test.py <output_dir>"""
import json, sys, os, time, urllib.request, urllib.parse, uuid

HOST = "http://127.0.0.1:8188"
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

CKPT = "RealVisXL_V5.0_Lightning_fp16.safetensors"
INK = "art_watercolor_ink_sketch_v1.safetensors"
GRIM = "DarkGrimFantasyXL-000004.safetensors"

SCENE = ("side view of a rock-strewn forest track, bare winter trees, brown brambles, "
         "patches of old snow in deep shade, a shaggy brown mare pulling a small wooden cart "
         "loaded with barrels, a stocky grey-haired farmer in a brown cloak walking beside the mare "
         "using a spear as a walking staff, a very tall young man with reddish hair in an "
         "earth-brown wool cloak blown by the wind, longbow in hand, quiver at hip, "
         "pale low sun, cold overcast light, medieval")
NEG = ("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, "
       "modern clothing, plate armor, glowing, oversaturated, 3d render")

VARIANTS = [
    ("a-ink", "artinkwatercolor, ink linework and watercolor wash illustration, muted umber and slate palette", 0.8, 0.0),
    ("b-grim", "drkms, dark, dark fantasy painting, painterly, desaturated, grim atmosphere", 0.0, 0.8),
    ("c-mix", "artinkwatercolor, drkms, dark, ink and watercolor dark fantasy illustration, muted palette", 0.7, 0.5),
    ("d-none", "graphic novel illustration, painterly, muted palette", 0.0, 0.0),
]
SEEDS = [1001, 2024]

def graph(style, ink, grim, seed):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1],
              "lora_name": INK, "strength_model": ink, "strength_clip": ink}},
        "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1],
              "lora_name": GRIM, "strength_model": grim, "strength_clip": grim}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": style + ", " + SCENE}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
        "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 1216, "height": 832, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
              "latent_image": ["6", 0], "seed": seed, "steps": 7, "cfg": 1.8,
              "sampler_name": "dpmpp_sde", "scheduler": "karras", "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_styletest"}},
    }

def post(path, data):
    req = urllib.request.Request(HOST + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))

def get(path):
    return urllib.request.urlopen(HOST + path).read()

client = str(uuid.uuid4())
jobs = []
for name, style, ink, grim in VARIANTS:
    for seed in SEEDS:
        r = post("/prompt", {"prompt": graph(style, ink, grim, seed), "client_id": client})
        jobs.append((r["prompt_id"], "p02-%s-s%d.png" % (name, seed), style, ink, grim, seed))
        print("queued", jobs[-1][1], flush=True)

log = []
t0 = time.time()
for pid, fname, style, ink, grim, seed in jobs:
    while True:
        h = json.loads(get("/history/" + pid))
        if pid in h and h[pid].get("outputs"):
            break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error":
            sys.exit("error on " + fname + ": " + json.dumps(h[pid]["status"])[:800])
        time.sleep(2)
    img = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
    open(os.path.join(OUT, fname), "wb").write(get("/view?" + q))
    print("saved %s (%.0fs)" % (fname, time.time() - t0), flush=True)
    log.append({"file": fname, "checkpoint": CKPT, "lora_ink": ink, "lora_grim": grim, "seed": seed,
                "steps": 7, "cfg": 1.8, "sampler": "dpmpp_sde karras", "size": "1216x832",
                "positive": style + ", " + SCENE, "negative": NEG})
json.dump(log, open(os.path.join(OUT, "settings.json"), "w"), indent=1)
print("done")
