"""ControlNet pass for panel 2. Usage: python cn_pass.py <sketch.png> <output_dir>"""
import json, sys, os, time, uuid, urllib.request, urllib.parse
HOST = "http://127.0.0.1:8188"
SKETCH, OUT = sys.argv[1], sys.argv[2]
INK = "art_watercolor_ink_sketch_v1.safetensors"; GRIM = "DarkGrimFantasyXL-000004.safetensors"
CN = "controlnet-union-sdxl-promax.safetensors"

STYLE = "artinkwatercolor, drkms, dark, ink and watercolor dark fantasy illustration, muted palette"
SCENE = ("high angle wide shot, small distant figures in a vast bare winter forest, a long empty rock-strewn "
         "muddy road winding away into the fog, lonely, desolate, late winter, (one shaggy brown mare:1.2) pulling "
         "a small cart with wooden barrels, an older grey-haired man with a long spear walking on the far side of "
         "the mare, a very tall young man with reddish hair in an earth-brown cloak walking beside the mare holding "
         "a longbow, small patches of old snow in the shade, brown brambles, pale low sun, cold light, medieval")
NEG = ("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, modern clothing, "
       "frock coat, waistcoat, 19th century, top hat, plate armor, glowing, oversaturated, 3d render, "
       "second horse, rider, horseback, logs, firewood, deep snow, sword, crowd, extra people, close-up, portrait")
RV = "RealVisXL_V5.0_Lightning_fp16.safetensors"
RUNS = [  # (name, checkpoint, steps, cfg, sampler, scheduler, seed, cn_strength)
    ("cn50", RV, 7, 1.8, "dpmpp_sde", "karras", 1001, 0.5),
    ("cn50", RV, 7, 1.8, "dpmpp_sde", "karras", 5555, 0.5),
    ("cn50", RV, 7, 1.8, "dpmpp_sde", "karras", 3141, 0.5),
    ("cn50", RV, 7, 1.8, "dpmpp_sde", "karras", 2024, 0.5),
    ("cn40", RV, 7, 1.8, "dpmpp_sde", "karras", 1001, 0.4),
    ("cn40", RV, 7, 1.8, "dpmpp_sde", "karras", 5555, 0.4),
]
CN_END = 0.5

def upload(path):
    b = uuid.uuid4().hex
    data = open(path, "rb").read()
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{os.path.basename(path)}\"\r\n"
            "Content-Type: image/png\r\n\r\n").encode() + data + \
           f"\r\n--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(HOST + "/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b})
    return json.load(urllib.request.urlopen(req))["name"]

def graph(ckpt, steps, cfg, sampler, sched, seed, img, cn_strength):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
        "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": 0.5, "strength_clip": 0.5}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + SCENE}},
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
for name, ckpt, steps, cfg, sampler, sched, seed, cns in RUNS:
    r = post("/prompt", {"prompt": graph(ckpt, steps, cfg, sampler, sched, seed, img, cns), "client_id": client})
    jobs.append((r["prompt_id"], f"p02-depth-{name}-s{seed}.png", dict(cn_strength=cns, checkpoint=ckpt, steps=steps, cfg=cfg, sampler=sampler + " " + sched, seed=seed)))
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
    log.append(dict(file=fname, **meta, loras={"ink": 0.7, "grim": 0.5}, controlnet=CN, cn_type="depth", cn_end=CN_END, sketch=os.path.basename(SKETCH), positive=STYLE + ", " + SCENE, negative=NEG))
json.dump(log, open(os.path.join(OUT, "settings-depth.json"), "w"), indent=1)
print("done")
