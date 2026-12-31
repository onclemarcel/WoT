"""Cheyenne 2.2 vs the current c-mix: panel A2 from depth map c. Usage: python compare_cheyenne.py <depth.png> <output_dir>"""
import json, sys, os, time, uuid, urllib.request, urllib.parse
HOST = "http://127.0.0.1:8188"
SKETCH, OUT = sys.argv[1], sys.argv[2]
INK = "art_watercolor_ink_sketch_v1.safetensors"; GRIM = "DarkGrimFantasyXL-000004.safetensors"
CN = "controlnet-union-sdxl-promax.safetensors"

STYLE = "artinkwatercolor, drkms, dark, ink and watercolor dark fantasy illustration, muted palette"
SCENE = ("slightly high angle, three-quarter view, medium wide shot, (two men walking on foot:1.3) beside "
         "(one large sturdy shaggy brown draft mare:1.25) pulling (a small two-wheeled cart loaded with wooden barrels lying on their sides:1.2), in front a very tall "
         "young man with reddish hair in an earth-brown wool cloak blown back by the wind, holding a longbow, "
         "behind the mare a stocky older grey-haired man in a brown hooded cloak with a long spear as a walking "
         "staff, medieval peasants, an empty rock-strewn muddy road winding behind them into the fog, bare winter "
         "forest, small patches of old snow in the shade, brown brambles, pale hazy sun hidden in mist, cold light, lonely")
NEG = ("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, modern clothing, "
       "frock coat, waistcoat, 19th century, top hat, plate armor, glowing, oversaturated, 3d render, "
       "rider, horseback, riding, coachman, sitting on the cart, four-wheeled wagon, second horse, logs, "
       "firewood, sacks, bundles, pony, foal, small horse, deep snow, sword, crowd, extra people, sun disc")
CH = "Cheyenne_2.2_VAE_Baked.fp16.safetensors"
# name, checkpoint, steps, cfg, sampler, scheduler, seed, cn strength, ink, grim, style prefix
PLAIN = "ink and watercolor dark fantasy illustration, muted palette"
RUNS = []
for seed in (5555, 1001):
    RUNS += [("chey-plain", CH, 28, 5.5, "dpmpp_2m", "karras", seed, 0.5, 0.0, 0.0, PLAIN),
             ("chey-cmix", CH, 28, 5.5, "dpmpp_2m", "karras", seed, 0.5, 0.7, 0.5, STYLE),
             ("chey-ink", CH, 28, 5.5, "dpmpp_2m", "karras", seed, 0.5, 0.7, 0.0, "artinkwatercolor, " + PLAIN)]
CN_END = 0.5

def upload(path):
    b = uuid.uuid4().hex
    data = open(path, "rb").read()
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{os.path.basename(path)}\"\r\n"
            "Content-Type: image/png\r\n\r\n").encode() + data + \
           f"\r\n--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(HOST + "/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b})
    return json.load(urllib.request.urlopen(req))["name"]

def graph(ckpt, steps, cfg, sampler, sched, seed, img, cn_strength, ink, grim, style):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": ink, "strength_clip": ink}},
        "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": grim, "strength_clip": grim}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": style + ", " + SCENE}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
        "10": {"class_type": "LoadImage", "inputs": {"image": img}},
        "11": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": CN}},
        "12": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["11", 0], "type": "depth"}},
        "13": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["4", 0], "negative": ["5", 0], "control_net": ["12", 0],
               "image": ["10", 0], "strength": cn_strength, "start_percent": 0.0, "end_percent": CN_END, "vae": ["1", 2]}},
        "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 1216, "height": 832, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["13", 0], "negative": ["13", 1], "latent_image": ["6", 0],
              "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler, "scheduler": sched, "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_depth"}},
    }

def post(path, data):
    req = urllib.request.Request(HOST + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit("rejected: " + e.read().decode()[:1500])

img = upload(SKETCH)
client = str(uuid.uuid4()); jobs = []
for name, ckpt, steps, cfg, sampler, sched, seed, cns, ink, grim, style in RUNS:
    r = post("/prompt", {"prompt": graph(ckpt, steps, cfg, sampler, sched, seed, img, cns, ink, grim, style), "client_id": client})
    jobs.append((r["prompt_id"], f"p02-{name}-s{seed}.png", dict(cn_strength=cns, ink=ink, grim=grim, style=style, checkpoint=ckpt, steps=steps, cfg=cfg, sampler=sampler + " " + sched, seed=seed)))
    print("queued", jobs[-1][1], flush=True)
t0 = time.time(); log = []
for pid, fname, meta in jobs:
    while True:
        h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid).read())
        if pid in h and h[pid].get("outputs"): break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error":
            sys.exit("error on " + fname + ": " + json.dumps(h[pid]["status"])[:1500])
        time.sleep(3)
    im = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    open(os.path.join(OUT, fname), "wb").write(urllib.request.urlopen(HOST + "/view?" + q).read())
    print("saved %s (%.0fs)" % (fname, time.time() - t0), flush=True)
    log.append(dict(file=fname, **meta, controlnet=CN, cn_type="depth", cn_end=CN_END, sketch=os.path.basename(SKETCH), positive=meta["style"] + ", " + SCENE, negative=NEG))
json.dump(log, open(os.path.join(OUT, "settings-cheyenne.json"), "w"), indent=1)
print("done")
