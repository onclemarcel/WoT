"""Character sheets for Rand and Tam. Usage: python sheets.py <characters_dir>"""
import json, sys, os, time, uuid, urllib.request, urllib.parse
HOST = "http://127.0.0.1:8188"; ROOT = sys.argv[1]
CKPT = "RealVisXL_V5.0_Lightning_fp16.safetensors"
INK = "art_watercolor_ink_sketch_v1.safetensors"; GRIM = "DarkGrimFantasyXL-000004.safetensors"
STYLE = "artinkwatercolor, drkms, ink and watercolor illustration, muted earth palette"
BASE_NEG = ("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, modern clothing, "
            "frock coat, waistcoat, 19th century, top hat, 3d render, oversaturated, scenery, landscape, cropped, "
            "different people, woman")
CHAR = {
 "rand": dict(
   ident="a very tall lanky young man of about nineteen, broad shoulders, long limbs, (dark auburn hair with a reddish tinge:1.2), short shaggy hair, (gray eyes:1.1), clean-shaven, plain honest face",
   clothes="plain undyed linen shirt, simple gray-green wool coat, earth-brown wool hooded cloak, dark breeches, worn leather boots, leather belt with a quiver of arrows at the hip, plain wooden longbow",
   neg="bright orange hair, ginger, beard, armor, sword, fine clothes"),
 "tam": dict(
   ident="a stocky middle-aged farmer of about fifty, thick chest, broad shoulders, broad square face, sun-roughened lined cheeks, (short grizzled gray hair with a sprinkling of black:1.2), clean-shaven, calm steady expression",
   clothes="undyed linen shirt, dark brown wool coat, brown wool cloak, breeches, worn boots, a broad-bladed spear used as a walking staff",
   neg="long hair, long beard, hood up, armor, wizard, frail old man, tall, sword"),
}
SHEETS = {
 "body": (1536, 640, "character reference sheet, the same man shown three times side by side, full body, front view, three-quarter view, side view, standing in a neutral pose, plain pale parchment background"),
 "head": (1344, 768, "character portrait study sheet, head and shoulders of the same man shown three times, front view, three-quarter view, profile view, plain pale parchment background"),
}
SEEDS = [11, 22, 33, 44]

def graph(pos, neg, w, h, seed):
    return {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": 0.3, "strength_clip": 0.3}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": pos}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": neg}},
     "6": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
     "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0],
           "seed": seed, "steps": 7, "cfg": 1.8, "sampler_name": "dpmpp_sde", "scheduler": "karras", "denoise": 1.0}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_sheet"}},
    }

def post(path, data):
    req = urllib.request.Request(HOST + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))

client = str(uuid.uuid4()); jobs = []
for name, c in CHAR.items():
    os.makedirs(os.path.join(ROOT, name, "sheets"), exist_ok=True)
    for kind, (w, h, frame) in SHEETS.items():
        for seed in SEEDS:
            pos = f"{STYLE}, {frame}, {c['ident']}, {c['clothes']}"
            neg = f"{BASE_NEG}, {c['neg']}"
            r = post("/prompt", {"prompt": graph(pos, neg, w, h, seed), "client_id": client})
            jobs.append((r["prompt_id"], os.path.join(ROOT, name, "sheets", f"{name}-{kind}-s{seed}.png"),
                         dict(character=name, sheet=kind, seed=seed, size=f"{w}x{h}", positive=pos, negative=neg)))
print("queued", len(jobs), flush=True)
t0 = time.time(); logs = {}
for pid, path, meta in jobs:
    while True:
        h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid).read())
        if pid in h and h[pid].get("outputs"): break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error":
            sys.exit("error: " + json.dumps(h[pid]["status"])[:1500])
        time.sleep(3)
    im = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    open(path, "wb").write(urllib.request.urlopen(HOST + "/view?" + q).read())
    print("saved %s (%.0fs)" % (os.path.basename(path), time.time() - t0), flush=True)
    logs.setdefault(meta["character"], []).append(dict(file=os.path.basename(path), checkpoint=CKPT,
        loras={"ink": 0.7, "grim": 0.3}, steps=7, cfg=1.8, sampler="dpmpp_sde karras", **meta))
for name, log in logs.items():
    json.dump(log, open(os.path.join(ROOT, name, "sheets", "settings.json"), "w"), indent=1)
print("done")
