"""Render a panel from a block-out: depth + edges from tools/scenes/*.py through the union ControlNet, Cheyenne + c-mix.
A shot without depth/edges is rendered from its prompt alone (blockout_dir is then ignored: pass "-").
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
 # panel 1, the cold open: the wind's path from the Mountains of Mist (west, left) over the Sand Hills to the Westwood
 # (east, right); Ch. 1, first paragraph. Prompt only.
 "panorama": dict(prefix="p01a-panorama", w=1536, h=640, grim=0.3,
   depth="panorama-depth.png", edges="panorama-edges.png", depth_cn=(0.5, 0.5), edges_cn=(0.25, 0.35),
   init="panorama-paint.png", denoise=0.82,
   pos=("vast wide panoramic landscape seen from high and far away, (a long range of high dark mountains on the left, their "
        "peaks lost in heavy grey cloud:1.3), streaks of snow on the highest slopes only, (in the middle wide bare rolling hills "
        "of pale ochre sand and dry brown grass:1.2), old terraces of a long-vanished sea shore, (on the right a dense tangled "
        "forest of leafless grey and brown trees stretching away to the horizon:1.2), a few dark pines, (a strong cold wind "
        "blowing from left to right:1.2), long streaming clouds, sand blowing off the hilltops in thin veils, early spring "
        "that feels like winter, a pale weak sun low on the right, crisp dark light, cold grey sky"),
   neg=("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, photo, 3d render, oversaturated, "
        "people, animals, horse, birds, buildings, town, village, castle, road, path, river, lake, sea, ocean, water, beach, "
        "desert, cactus, palm trees, green leaves, green grass, summer, autumn colours, sunset, orange sky, volcano, "
        "snowfield, snowy ground, white ground, snow-covered hills, tree in the foreground")),
 # panel 3: high view east along the Quarry Road, from the farm block-out (road view: real trunks, no canopy wall).
 # No figures in the prompt: the travellers come in a zoomed region repaint (small figures turn into riders).
 # panel 3: high view east along the Quarry Road, from the farm block-out (road view: real trunks, no canopy wall).
 # The forest comes from locations/westwood/look.md: the trees' kinds and colours in the colour guide (img2img), the
 # card's road-level wording, and panel 1's nearest trees through IP-Adapter. No figures in the prompt: the travellers
 # come in a zoomed region repaint (small figures turn into riders).
 "road": dict(prefix="p03-road", w=1216, h=832, grim=0.4, depth="road-depth.png", edges="road-edges.png",
   depth_cn=(0.5, 0.6), edges_cn=(0.35, 0.5), init="road-paint.png", denoise=0.85,
   ref="locations/westwood/ref-westwood-near.png", ref_w=(0.3, "style transfer", 1.0),
   pos=("high view looking down a long empty rock-strewn dirt road through a tangled winter forest close on both sides, "
        "(leafless grey-brown trees with fine bare branches:1.2), (dark clumps of pines and firs:1.2), a few pale grey "
        "dead trees, (dark brown forest floor of dead leaves and bare earth:1.2), brown brambles over stone outcrops, small patches "
        "of old snow under the pines, the road fading into thick grey fog among the trees ahead, a pale weak sun hidden in the "
        "fog, cold crisp dark light, silence, lonely, early spring that feels like winter"),
   neg=("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, photo, 3d render, oversaturated, "
        "people, figures, horse, rider, cart, animals, birds, buildings, fence, green leaves, autumn colours, summer, "
        "snowfield, deep snow, snow-covered road, snowy ground, white ground, snow-covered forest floor, river, sunset, "
        "rock spires, standing stones, pillars, birch trees, burnt forest, trees in rows, one kind of tree only, mountains, "
        "hills, ridges, valley, moon, full moon, pale ground, walkers")),
 # panel 4: eye level, ahead of the group, looking back west along the road (front view of the farm block-out). Rand
 # near and left, Bela in the middle, Tam beyond her on the right; the rider is a speck far down the road, kept out of
 # the prompt (a named rider grows large) and made faint in a region repaint. Clothes and hair from the cards.
 "front": dict(prefix="p04-front", w=832, h=1216, grim=0.4, depth="front-depth.png", edges="front-edges.png",
   depth_cn=(0.55, 0.6), edges_cn=(0.3, 0.45), init="front-paint.png", denoise=0.8,
   ref="locations/westwood/ref-westwood-near.png", ref_w=(0.25, "style transfer", 1.0),
   pos=("eye-level front view of two men and a cart horse walking toward the viewer on a rock-strewn forest dirt road, "
        "(their faces toward the viewer:1.2), "
        "(in the middle a plain shaggy brown farm mare in worn leather cart harness with a padded collar, coming toward the "
        "viewer, head carried low:1.2), "
        "(on the left a tall lean young man of eighteen with short shaggy chestnut-auburn hair, hunched against the cold wind, "
        "tugging his long earth-brown hooded wool cloak tight around him:1.2), knee-length gray-green wool tunic, a plain wooden "
        "longbow in his other hand, a quiver at his hip, "
        "(on the right beyond the mare a stocky broad-shouldered man of fifty with short grizzled grey hair, upright, his brown "
        "wool cloak flapping in the wind like a banner:1.2), dark brown tunic, holding a tall wooden spear with a broad iron "
        "blade upright as a walking staff, "
        "behind them the empty road runs far back between leafless grey-brown trees, dark clumps of pines and a few pale dead "
        "trees into thick grey fog, dark brown forest floor of dead leaves, strong cold wind, early spring that feels like "
        "winter, crisp dark grey light"),
   neg=("text, letters, watermark, signature, logo, cartoon, anime, manga, chibi, superhero, photo, 3d render, oversaturated, "
        "back view, from behind, walking away, riding, man on horseback, saddle, rider in the foreground, crowd, extra people, child, woman, four wheels, wagon, "
        "canopy, driver, man sitting on the cart, red clothing, maroon, black hair, white hair on the young man, beard, long hair, hood up, armor, helmet, "
        "shield, crossbow, sword, pitchfork, lamp post, lantern, street lamp, barrel in the foreground, large wheel, sleek horse, glossy coat, white horse, black horse, extra legs, green leaves, "
        "autumn colours, summer, snowfield, deep snow, snowy ground, white ground, mountains, castle, village, sunset, "
        "trees in rows, birch trees")),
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

def graph(sh, depth, edges, seed, init=None, ref=None):
    g = {
     "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
     "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": INK, "strength_model": 0.7, "strength_clip": 0.7}},
     "3": {"class_type": "LoraLoader", "inputs": {"model": ["2", 0], "clip": ["2", 1], "lora_name": GRIM, "strength_model": sh.get("grim", 0.5), "strength_clip": sh.get("grim", 0.5)}},
     "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": STYLE + ", " + sh["pos"]}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": sh.get("neg", NEG)}},
     "6": {"class_type": "EmptyLatentImage", "inputs": {"width": sh["w"], "height": sh["h"], "batch_size": 1}},
     "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0],
           "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0}},
     "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
     "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "wot_blockout"}},
    }
    if sh.get("init"):   # start from a rough colour painting instead of noise
        g["30"] = {"class_type": "LoadImage", "inputs": {"image": init}}
        g["31"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["30", 0], "vae": ["1", 2]}}
        g["7"]["inputs"]["latent_image"] = ["31", 0]; g["7"]["inputs"]["denoise"] = sh["denoise"]; del g["6"]
    if sh.get("ref"):   # a reference image through IP-Adapter (plus, SDXL vit-h): the look of an approved panel
        w, wt, end = sh.get("ref_w", (0.5, "style transfer", 1.0))
        g.update({
         "40": {"class_type": "CLIPVisionLoader", "inputs": {"clip_name": "CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors"}},
         "41": {"class_type": "IPAdapterModelLoader", "inputs": {"ipadapter_file": "ip-adapter-plus_sdxl_vit-h.safetensors"}},
         "42": {"class_type": "LoadImage", "inputs": {"image": ref}},
         "43": {"class_type": "IPAdapterAdvanced", "inputs": {"model": ["3", 0], "ipadapter": ["41", 0], "image": ["42", 0], "clip_vision": ["40", 0],
                "weight": w, "weight_type": wt, "combine_embeds": "concat", "start_at": 0.0, "end_at": end, "embeds_scaling": "V only"}},
        })
        g["7"]["inputs"]["model"] = ["43", 0]
    if depth:   # guided by the block-out: depth, then edges, chained ControlNets
        g.update({
         "10": {"class_type": "LoadImage", "inputs": {"image": depth}},
         "11": {"class_type": "LoadImage", "inputs": {"image": edges}},
         "12": {"class_type": "ControlNetLoader", "inputs": {"control_net_name": CN}},
         "13": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["12", 0], "type": "depth"}},
         "14": {"class_type": "SetUnionControlNetType", "inputs": {"control_net": ["12", 0], "type": "canny/lineart/anime_lineart/mlsd"}},
         "15": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["4", 0], "negative": ["5", 0], "control_net": ["13", 0],
                "image": ["10", 0], "strength": sh["depth_cn"][0], "start_percent": 0.0, "end_percent": sh["depth_cn"][1], "vae": ["1", 2]}},
         "16": {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["15", 0], "negative": ["15", 1], "control_net": ["14", 0],
                "image": ["11", 0], "strength": sh["edges_cn"][0], "start_percent": 0.0, "end_percent": sh["edges_cn"][1], "vae": ["1", 2]}},
        })
        g["7"]["inputs"]["positive"] = ["16", 0]; g["7"]["inputs"]["negative"] = ["16", 1]
    return g

def main():
    shot, bdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    seeds = [int(x) for x in sys.argv[4:]] or [5555, 1001]
    sh = SHOTS[shot]; os.makedirs(out, exist_ok=True)
    d = e = None
    if sh.get("depth"): d, e = upload(os.path.join(bdir, sh["depth"])), upload(os.path.join(bdir, sh["edges"]))
    ini = upload(os.path.join(bdir, sh["init"])) if sh.get("init") else None
    ref = upload(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", sh["ref"])) if sh.get("ref") else None
    client = str(uuid.uuid4()); t0 = time.time(); log = []
    for seed in seeds:   # one job at a time: a queue of four ran the 6 GB card out of memory (Dec 31)
        pid = post({"prompt": graph(sh, d, e, seed, ini, ref), "client_id": client})["prompt_id"]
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
                        loras={"ink": 0.7, "grim": sh.get("grim", 0.5)}, depth=sh.get("depth"), depth_cn=sh.get("depth_cn"), edges=sh.get("edges"),
                        edges_cn=sh.get("edges_cn"), init=sh.get("init"), denoise=sh.get("denoise", 1.0), ref=sh.get("ref"), ref_w=sh.get("ref_w"), positive=STYLE + ", " + sh["pos"], negative=sh.get("neg", NEG)))
    json.dump(log, open(os.path.join(out, f"settings-{sh['prefix']}.json"), "w"), indent=1)
    print("done")

if __name__ == "__main__":
    main()
