# Image tests: log

One row per pass, so any image can be traced back to the script, the inputs and the settings that made it, and so it can be remade. Scripts are in `../tools/`. Each pass writes a settings JSON (prompts, seeds, weights). The PNGs that ComfyUI saves also carry their full graph in the file metadata (`prompt` text chunk). Composites built in Python (`p02-repaint-*`, `p02-regions-*`) do not, so their settings JSON is the record.

Only key images are kept (marked **kept** below); the other candidates were deleted on 2026-12-30. Any of them can be remade from the script and its settings JSON: the same inputs and seed give the same image on this setup.

Setup: ComfyUI Desktop on an RTX 3060 6 GB. Models: RealVisXL 5.0 Lightning (7 steps, CFG 1.8, dpmpp_sde karras), ink-watercolor LoRA 0.7 + DarkGrim LoRA 0.5 ("c-mix"), xinsir union ControlNet promax, IP-Adapter plus and plus-face (SDXL, ViT-H).

## Panel A2: the Quarry Road

| # | Date | Goal | Script | Inputs | Settings | Best output | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-29 | Pick a style: 4 styles x 2 seeds | `style_test.py` | prompt only | `settings.json` | `p02-c-mix-s1001.png` (**kept**) | c-mix chosen; the user liked the s1001 camera |
| 2 | 2026-12-29 | Corrected prompt (snow, walking) | `style_test2.py` | prompt only | `settings-v2.json` | | Better snow and gait; mare vanished, props mixed between the men |
| 3 | 2026-12-29 | Fix the layout with a line sketch | `sketch_p02.py`, `cn_pass.py` | `p02-layout-sketch.png` (scribble) | `settings-cn.json` | | Layout held, but the lines became stilts and crates |
| 4 | 2026-12-29 | Higher camera, small figures | `depth_p02.py`, `depth_pass.py` | `p02-depth-map.png` (depth 0.5, end 0.5) | `settings-depth.json` | | Good mood; small figures turned into riders |
| 5 | 2026-12-29 | Back to s1001 scale, a little higher | `depth_p02b.py`, `depth_pass_b.py` | `p02-depth-map-b.png` | `settings-depth-b.json` | `p02-depth-b-s5555.png` | Good blocking; identities swapped, no bow, four wheels; mare too small (drawn too small in the map) |
| 6 | 2026-12-30 | Repaint each man from his references | `repaint_p02.py` | base #5, `characters/*/ref/` | `repaint/settings.json` | | Faces right; white halos; cloaks lost (body references have none) |
| 7 | 2026-12-30 | Soft masks, fog-toned refs, body ref 0.3 | `repaint_p02b.py` | base #5 | `repaint-b/settings.json` | `repaint-b/p02-repaint-d70-s1.png` | Halos gone, cloaks back; denoise 0.85 dissolves Rand's legs; still no bow, spear head or proper mare |
| 8 | 2026-12-30 | Mare in proportion, barrels in the cart | `depth_p02c.py`, `depth_pass_c.py` | `p02-depth-map-c.png` | `settings-depth-c.json` | `p02-depth-c-s5555.png` (**kept**) | Draft-horse size: withers at Tam's shoulders, Tam hidden from the chest down; barrels; still four wheels |
| 9 | 2026-12-30 | Repaint with painted prop guides (bow, spear) | `repaint_p02c.py` | base #8 + guides (`repaint-c/base-with-guides.png`) | `repaint-c/settings.json` | `repaint-c/p02-repaint-d70-s2.png` (**kept**) | Bow and spear blade readable. User review: racehorse legs, a fifth "leg" (Tam's pale legs under her belly), blurred load that does not read as barrels |
| 10 | 2026-12-30 | Mare's body and legs; the cart and its load | `repaint_regions.py` (mare, cart) | #9 s2 + drawn guides: depth for the mare, line art for the cart | `repaint-d/settings.json` | | Deep-bodied draft mare; two-wheeled cart with hooped barrels (seed 2: one wheel). Tam's legs still grey sticks |
| 11 | 2026-12-30 | Tam's legs under the belly | `repaint_regions.py` (tamlegs) | #10 | `repaint-e/settings.json` (last try only) | | Painted legs at denoise 0.5 stayed flat; at 0.75 they became horse legs; a prompt naming a horse drew a tiny horse. Kept: road only, Tam's legs hidden behind hers |
| 12 | 2026-12-30 | Same picks, masks faded before the crop edge (no seams) | `repaint_regions.py ... all mare=2,cart=2,tamlegs=1` | #9 s2 | `repaint-f/settings.json` | `p02-best.png` (**kept**) | Current best |
| 13 | 2026-12-30 | Compare Cheyenne 2.2 (SDXL, 28 steps, CFG 5.5, dpmpp_2m karras) with c-mix | `compare_cheyenne.py` | `p02-depth-map-c.png` | `settings-cheyenne.json` | `p02-chey-cmix-s5555.png` (**kept**, the user's pick) | Crisper ink outlines and watercolour, closer to a bande dessinée; richer colour; barrels read at once; the LoRAs change it less at CFG 5.5. Same faults as any base: hooded monk-like figures, extra walkers, stray barrels. About 36 s an image, twice the Lightning model. **Decision (user):** Cheyenne + c-mix LoRAs is the style from now on: closer to comic drawing; brighter colour suits Bel Tine (Ch. 2) and the Aes Sedai's embroidery; no photoreal look |

## Lessons

- SDXL mixes attributes between two people in one prompt: generate the layout first, then repaint each person in his own crop.
- A blurred depth map (lighter = nearer) at strength 0.5, ending at 0.5, fixes the layout without forcing the drawing. Proportions in the map carry straight into the picture, so draw them right (the small mare in #5).
- Line sketches with scribble ControlNet turn into objects (stilts, crates).
- Small figures default to riders and coachmen; "coat" and "shirt" pull toward modern clothes.
- Repaint: crop and enlarge to 832x1216, a soft mask with Differential Diffusion, a blurred-canny ControlNet to keep the pose without the old face, IP-Adapter face 0.75 and body 0.3 (ending at 0.6), denoise 0.7.
- Props the model ignores (bow, spear head) come through when roughly painted onto the image before the repaint.
- Reference images on white paper pull white halos into the repaint: tone their backgrounds to the scene's fog first.
- Under a horse, the model turns any pair of legs into horse legs. Leave a far-side walker's legs hidden.
- Never name an object you don't want in a region prompt ("beneath a horse" drew a horse).
- Lightning at 7 steps barely changes flat painted shapes below denoise 0.7.
- Keep a region's mask away from its crop edge, or the paste leaves a seam.
