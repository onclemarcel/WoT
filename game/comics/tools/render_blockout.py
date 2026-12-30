"""Render a panel from a block-out: depth + edges from tools/scenes/*.py through the union ControlNet, Cheyenne + c-mix.
Usage: python render_blockout.py <shot> <blockout_dir> <out_dir> [seed ...]   (shots are listed in SHOTS)"""
import json, sys, os, time, uuid, urllib.request, urllib.parse

HOST = "http://127.0.0.1:8188"
CKPT = "Cheyenne_2.2_VAE_Baked.fp16.safetensors"
INK = "art_watercolor_ink_sketch_v1.safetensors"; GRIM = "DarkGrimFantasyXL-000004.safetensors"
CN = "controlnet-union-sdxl-promax.safetensors"
STYLE = "artinkwatercolor, drkms, dark, ink and watercolor dark fantasy illustration, muted palette"
NEG = ("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, photo, 3d render, "
       "oversaturated, modern buildings, town, village, castle, river, lake, green leaves, summer, autumn colours, "
       "horse, horses, cattle, animals, people, deep snow, snowfield, snowy ground, white ground, fence, fences, mountains in the foreground")
SHOTS = {
 "eagle": dict(prefix="p01b-eagle", w=1344, h=768, depth="eagle-depth.png", edges="eagle-edges.png",
   depth_cn=(0.6, 0.6), edges_cn=(0.45, 0.55),
   pos=("aerial view from high above, bird's eye view, (a vast dense forest of countless leafless grey treetops covering the land:1.3), "
        "a lonely small farm in a clearing in the forest, an empty farmyard, a small thatched farmhouse with whitewashed wooden walls, a thatched barn, a square stone sheep pen, a tall "
        "conical curing shed, (two large brown ploughed fields with furrows:1.2) bordered by hedges, a narrow lane winding "
        "through the trees to an empty rock-strewn forest road, late winter, "
        "leafless grey and brown tree crowns and a few dark pines, drifting mist, cold wind, "
        "pale morning light, soft grey daylight"), grim=0.3),
}

def upload(path):
    b = uuid.uuid4().hex; data = open(path, "rb").read()
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{os.path.basename(path)}\"\r\n"
            "Content-Type: image/png\r\n\r\n").encode() + data + \
           f"\r\n--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(HOST + "/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b})
    return json.load(urllib.request.urlopen(req))["name"]

def post(data):
    req = urllib.request.Request(HOST + "/prompt", json.dumps(data).encode(), {"Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e: sys.exit("rejected: " + e.read().decode()[:2000])

def graph(sh, depth, edges, seed):
    return {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": sh.get("grim", 0.5), "strength_clip": sh.get("grim", 0.5)}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + sh["pos"]}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
     "10": {"class_type": "LoadImage", "inputs": {"image": depth}},
     "11": {"class_type": "LoadImage", "inputs": {"image": edges}},
     "12": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": CN}},
     "13": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["12", 0], "type": "depth"}},
     "14": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["12", 0], "type": "canny/lineart/anime_lineart/mlsd"}},
     "15": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["4", 0], "negative": ["5", 0], "control_net": ["13", 0],
            "image": ["10", 0], "strength": sh["depth_cn"][0], "start_percent": 0.0, "end_percent": sh["depth_cn"][1], "vae": ["1", 2]}},
     "16": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["15", 0], "negative": ["15", 1], "control_net": ["14", 0],
            "image": ["11", 0], "strength": sh["edges_cn"][0], "start_percent": 0.0, "end_percent": sh["edges_cn"][1], "vae": ["1", 2]}},
     "6": {"class_type": "EmptyLatentImage", "inputs": {"width": sh["w"], "height": sh["h"], "batch_size": 1}},
     "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["16", 0], "negative": ["16", 1], "latent_image": ["6", 0],
           "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_blockout"}},
    }

def main():
    shot, bdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    seeds = [int(x) for x in sys.argv[4:]] or [5555, 1001]
    sh = SHOTS[shot]; os.makedirs(out, exist_ok=True)
    d, e = upload(os.path.join(bdir, sh["depth"])), upload(os.path.join(bdir, sh["edges"]))
    client = str(uuid.uuid4()); jobs = []
    for seed in seeds:
        jobs.append((post({"prompt": graph(sh, d, e, seed), "client_id": client})["prompt_id"], seed))
    t0 = time.time(); log = []
    for pid, seed in jobs:
        while True:
            h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid).read())
            if pid in h and h[pid].get("outputs"): break
            if pid in h and h[pid].get("status", {}).get("status_str") == "error": sys.exit(json.dumps(h[pid]["status"])[:2000])
            time.sleep(3)
        im = h[pid]["outputs"]["9"]["images"][0]
        q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
        fn = f"{sh['prefix']}-s{seed}.png"
        open(os.path.join(out, fn), "wb").write(urllib.request.urlopen(HOST + "/view?" + q).read())
        print("saved %s (%.0fs)" % (fn, time.time() - t0), flush=True)
        log.append(dict(file=fn, shot=shot, seed=seed, checkpoint=CKPT, steps=28, cfg=5.5, sampler="dpmpp_2m karras",
                        loras={"ink": 0.7, "grim": sh.get("grim", 0.5)}, depth=sh["depth"], depth_cn=sh["depth_cn"], edges=sh["edges"],
                        edges_cn=sh["edges_cn"], positive=STYLE + ", " + sh["pos"], negative=NEG))
    json.dump(log, open(os.path.join(out, f"settings-{sh['prefix']}.json"), "w"), indent=1)
    print("done")

if __name__ == "__main__":
    main()
