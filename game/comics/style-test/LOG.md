# Image tests: log

One row per pass, so any image can be traced back to the script, the inputs and the settings that made it, and so it can be remade. Scripts are in `../tools/`. Each pass writes a settings JSON (prompts, seeds, weights). The PNGs that ComfyUI saves also carry their full graph in the file metadata (`prompt` text chunk). Composites built in Python (`p02-repaint-*`, `p02-regions-*`) do not, so their settings JSON is the record.

Only key images are kept (marked **kept** below); the other candidates were deleted on 2026-12-30. Any of them can be remade from the script and its settings JSON: the same inputs and seed give the same image on this setup.

Setup: ComfyUI Desktop on an RTX 3060 6 GB. Models: RealVisXL 5.0 Lightning (7 steps, CFG 1.8, dpmpp_sde karras), ink-watercolor LoRA 0.7 + DarkGrim LoRA 0.5 ("c-mix"), xinsir union ControlNet promax, IP-Adapter plus and plus-face (SDXL, ViT-H).

## Panel A2: the Quarry Road (panel 4 in the Dec 30 storyboard)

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

## Panel 2: the eagle view of the farm (Dec 30 storyboard)

| # | Date | Goal | Script | Inputs | Settings | Best output | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 14 | 2026-12-30 | 3D block-out of the farm from Ch. 5, eagle camera | `blockout.py`, `scenes/al_thor_farm.py` | the text | the scene script | `../locations/al-thor-farm/blockout/` (**kept**) | Plan matches the text; first camera (low, from the south-west) hid the road in a trench of trees; looking north from about 300 m keeps west left and east right |
| 15 | 2026-12-30 | Cheyenne render from depth + edges | `render_blockout.py eagle` | block-out | `settings-p01b-eagle.json` | | Smooth canopy read as snowfields; road verges as fences |
| 16 | 2026-12-30 | Tree crowns drawn into the edge map; no snow | same | same | same | | A real forest from above; but giant horses (the prompt named the travellers), fields lost |
| 17 | 2026-12-30 | No figures or animals in the prompt; DarkGrim 0.3; furrows | same | same | same | | Furrow lines turned into rings over the clearing: removed |
| 18 | 2026-12-30 | Final base without furrows | same, seed 5555 | same | same | `p01b-eagle-s5555.png` (**kept**) | Lonely clearing, lane, road, endless forest; buildings few and tiny |
| 19 | 2026-12-30 | Clearing repainted at 1.6x from the block-out crop | `repaint_blockout_region.py eagle-clearing` | #18 | `eagle-region/settings-eagle-clearing.json` | | Hedged fields, pen and curing shed came back; "sheep" drew two giant sheep; house and barn lost. Parked: beat 1 works with #18 |
| 20 | 2026-12-30 | Thin lane (user); clearing repaint without animal nouns | `al_thor_farm.py`, `render_blockout.py eagle`, then `repaint_blockout_region.py eagle-clearing`, seeds 1, 2 | block-out | `eagle-region/settings-eagle-clearing.json` | `eagle-region/p01b-eagle-s5555-eagle-clearing-s2.png` | Lane almost invisible; s2: house, barn, pen, sheds, two hedged fields, all at believable scale. Faint ring lines on the bare ground |
| 21 | 2026-12-30 | Yard repaint at 4x | `eagle-yard`, seeds 1, 2; then `tone=18` | #20 | `eagle-region/settings-eagle-yard.json` | | Sharper roofs, a well; but a pale halo (fixed by `tone`), and the pen became a dark box. At reading size #20 reads better: **rejected** |
| 22 | 2026-12-30 | Travellers at 10.7x, box shapes | `blockout.py render(win=...)`, `eagle-travellers` | #20 + zoomed block-out | `eagle-region/settings-eagle-travellers.json` | | Barrels good; the boxes for Bela and the men turned into a second cart and one dark hooded figure, who read as the rider |
| 23 | 2026-12-30 | 21x zoom; ellipsoid mare and men; shadows kept out of the edges; the two men named apart, light cloaks | same, seeds 1–4 | same | same | | Bela a horse in every seed; Rand's round outline became a wheel until he got shoulders and a bow |
| 24 | 2026-12-30 | Travellers moved onto the road's centre; tight paste mask (`paste_grow`) | same, seed 2 | same | same | `p01b-eagle-best.png` (**kept**) | Mare in harness, six-barrel cart, one man on each side, long morning shadows. At panel scale a small caravan on the road; a final 2x upscale would help |
| 25 | 2026-12-30 | Block-out in Blender | `blockout.Scene.to_obj`, `al_thor_farm.py obj`, `blender/blockout_to_blend.py` | the scene | `../locations/al-thor-farm/blockout/cameras.json` | `../locations/al-thor-farm/blockout/al-thor-farm.blend` | 17 editable objects, both cameras; depth matches the numpy render (mean diff 2/255), zoomed window pixel-exact; 14 s for import, save and four renders |
| 26 | 2026-12-30 | 2x upscale of the eagle panel (2688 x 1536) | `upscale_tiles.py` | `p01b-eagle-best.png` + the travellers' 21x repaint | `p01b-eagle-best-2x-settings.json` | `p01b-eagle-best-2x.png` (replaced Dec 31 by #53; in git history) | Lanczos, then six 1024 px tiles (overlap 192) with the tile ControlNet. Denoise 0.35 and 0.55 (guide 0.6 to the end) added nothing; 0.6 with a weaker or shorter guide redrew the view side-on. 0.6 / guide 0.6 to 0.8: crisp crowns and branches, no seams, layout kept, the field rings gone. The travellers re-pasted from their zoom: solid objects only, their shadows darkening the new road |

## Panel 1: the panorama, the wind's path (Dec 30 storyboard)

| # | Date | Goal | Script | Inputs | Settings | Best output | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 27 | 2026-12-30 | Prompt only, 1536 x 640 | `render_blockout.py panorama -` | the text | (overwritten by #30) | | Handsome but mountains everywhere, the "sand hills" became snowfields, no forest |
| 28 | 2026-12-30 | Block-out: bands parallel to the range, seen from the south | `scenes/westwood_panorama.py` | the text; the maps in `books_local_only/pics` (positions only) | the scene script | `../locations/westwood-panorama/blockout/` (**kept**) | Five layouts until the order read left to right: range wall, Sand Hills, Westwood |
| 29 | 2026-12-30 | Render from depth + edges | `render_blockout.py panorama` | #28 | | | Colour and layout right; the forest, flat in the depth map, drawn as more plain or dark hills |
| 30 | 2026-12-30 | img2img from a rough colour painting (`panorama-paint.png`, denoise 0.82); camera lowered near the forest; thinned crown outlines | same, seeds 1–4 | #28 | `settings-p01a-panorama.json` | `p01a-panorama-s4.png` (**kept**) | Range, hills and a forest edge; still pine-dotted hills on the right; peaks clear |
| 31 | 2026-12-30 | Westwood region: forest prompt; then no edges; then the eagle panel's canopy through IP-Adapter (style transfer 0.7) | `repaint_blockout_region.py panorama-wood` | #30 + `ref-westwood-canopy.png` | `panorama-region/settings-panorama-wood.json` | `panorama-region/...-panorama-wood-s1.png` (**kept**) | Burnt rows of trunks, then pines, then a dense bare forest of rounded crowns: s1 |
| 32 | 2026-12-30 | Cloud caps: a band mask from the block-out missed the painted peaks; caps placed by hand as painted ellipses, no ControlNet, denoise 0.6 | `panorama-peaks` | #31 | `panorama-region/settings-panorama-peaks.json` | `p01a-panorama-best.png` (**kept**) | s2: the range wrapped in wind-torn cloud |
| 33 | 2026-12-30 | 2x upscale | `upscale_tiles.py --prompt panorama` | #32 | `p01a-panorama-best-2x-settings.json` | `p01a-panorama-best-2x.png` (**kept**) | 3072 x 1280, eight tiles; the clouds sit better on the peaks |

## Panel 3: the Quarry Road, high view (Dec 30 storyboard)

| # | Date | Goal | Script | Inputs | Settings | Best output | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 34 | 2026-12-30 | Road camera in the farm block-out: 7 m up, some 45 m behind the travellers, looking east; bare trunks along the road, stones on it | `scenes/al_thor_farm.py road` | the farm block-out | the scene script | `../locations/al-thor-farm/blockout/road-*.png` | The canopy height field read as cliffs from road level: real trunks there instead; puffy crowns skipped |
| 35 | 2026-12-30 | Render from depth + edges | `render_blockout.py road`, seeds 1–4 | #34 | `settings-p03-road.json` (overwritten by #36) | | Snowy white ground; pine cones became rock spires; stray walkers |
| 36 | 2026-12-30 | No pines in the road views; brown forest floor; snowfield and spires in the negative | same, seeds 1–4 | #34 | (overwritten by #45) | `p03-road-s3.png` (deleted Dec 31, superseded by #45) | Bare dark trees, brown ground, fog, all four seeds. s2 drew two walkers; s4 a big moon-like sun; s3: a wide rock-strewn road, pale sun in the fog |
| 37 | 2026-12-30 | Travellers by zoomed repaint (8x, view `roadtrav`); pasted 45 px right, where the painted road runs | `repaint_blockout_region.py road-travellers`, seeds 1–4 | #36 s3 + zoomed block-out | (overwritten by #47) | | Straight from behind the barrels hid Bela, and her back was painted as a third man; warm glow around everyone ("backlit") |
| 38 | 2026-12-30 | Group turned along the road's bend (yaw -16, road views only), so the mare shows beside the cart; dull overcast light | same, seeds 1–4 | same | (overwritten) | | Mare and cart read at once. The red hair went to Tam in most seeds; s1 painted Rand's body as a barrel |
| 39 | 2026-12-30 | Hair colours painted in the guide (`heads`), not named; smaller mask; shadows darken the base road (`shadow_darken`), faded before the box edge | same, seed 1 | same | (overwritten) | (deleted Dec 31, superseded by #49) | Rand on the right with the bow, Tam half hidden beyond the cart, Bela in harness; no seam |
| 40 | 2026-12-30 | Old snow in deep shade: hand-placed patches, denoise 0.45 then 0.3 | `road-snow` | #39 | `road-region/settings-road-snow.json` | | Patches dissolved, or read as mist: **rejected**. Left for the ink stage, like the panel 1 wind |
| 41 | 2026-12-30 | 2x upscale | `upscale_tiles.py --prompt road --travellers ... --trav road` | #39 + the travellers' zoom | (overwritten by #50) | (deleted Dec 31, superseded by #50) | 2432 x 1664, six tiles; the road is now truly rock-strewn, bark and branches crisper; the sun fainter |

## The Westwood across panels (Dec 31)

The user noticed three forests in three panels: panel 1 a mix of evergreens, brown trees and dead trees; panel 2 one kind of brown crown; panel 3 sparse dead poles. Ch. 1 gives the mix (only evergreens green; snow only in the shade of tight clumps of trees). Fix: one card for the forest (`../locations/westwood/look.md`, panel 1 as the standard), one tree generator for every block-out (`../tools/westwood.py`), and the travellers built and prompted from their cards (`../objects/tam-cart/look.md`, "Seen small" in each character card, `../tools/cards.py`).

| # | Date | Goal | Script | Inputs | Settings | Best output | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 42 | 2026-12-31 | Kinds of tree from a clump field: bare, pine (tiered: trunk and three cones), dead; outcrops with bramble, snow in the clumps; the cart's load and the men's props from the cards | `westwood.py`, `scenes/al_thor_farm.py road roadtrav` | the cards | the scripts | `../locations/al-thor-farm/blockout/road-*.png` | Seed 11 put pines on half the road (a pine forest); clumps first 40–80 m across. Smaller clumps (sigma 1.5) and seed 22: pines on 25% of the land, 24% along the road |
| 43 | 2026-12-31 | Road base from a colour guide in the card's colours (img2img 0.85) plus panel 1's near trees through IP-Adapter (0.45) | `render_blockout.py road` (now with `ref`), seeds 1–4 | #42 | (overwritten by #45) | | The mix at once: dark pine clumps, bare trees, pale dead trees. But hills and a moon (the reference's ridges), walkers (the travellers' faint outline in the guides), pale ground |
| 44 | 2026-12-31 | The next queue of four ran the 6 GB card out of memory; ComfyUI's server crashed | | | | | `render_blockout.py` now sends one job at a time |
| 45 | 2026-12-31 | Travellers left out of the base's guides; wood to x 420 and more haze ahead; reference 0.3; mountains, moon, pale ground in the negative | same, seeds 1–4 | #42 | `settings-p03-road.json` | `p03-road-s1.png` (**kept**) | All four: the mix, fog, no walkers. s1: the road open in the middle distance |
| 46 | 2026-12-31 | Travellers from the cards, pasted 48 px right onto the painted road | `road-travellers`, seeds 1–4 | #45 s1 + `roadtrav` | (overwritten) | | Spear reads; but led by the cart's "spoked wheels", Bela's rump and Rand's quiver became wheels; bow plus arrow a crossbow |
| 47 | 2026-12-31 | Bela first in the prompt and weighted; no arrow; quiver a slim rod; wheels, shield, crossbow in the negative | same | same | (overwritten) | | Bela a horse in all four; the spear blade became pitchfork tines |
| 48 | 2026-12-31 | Blade wider (a broom), then two flat cones tip to tip in dark iron | same, seeds 2, 4 | same | `road-region/settings-road-travellers.json` | `road-region/road-travellers-s2.png` (**kept**) | Leaf-shaped blade. s2: Rand right with bow, quiver, earth-brown cloak; Tam beyond the cart with the spear (his hair brown, not grey); s4 gave Rand the grey hair |
| 49 | 2026-12-31 | 22% haze over the pasted group (45 m in fog) | same, seed 2 | same | same | `p03-road-best.png` (**kept**) | Sits in the mist |
| 50 | 2026-12-31 | 2x upscale, road preset with the card's wording | `upscale_tiles.py --prompt road --trav road` | #49 | `p03-road-best-2x-settings.json` | `p03-road-best-2x.png` (**kept**) | 2432 x 1664 |
| 51 | 2026-12-31 | Panel 2: pine clumps and dead crowns from the new eagle mats (canopy shape unchanged: depth within 0.1/255), whole panel, painted guide | `eagle-kinds`, denoise 0.55, 0.65, 0.7 | `p01b-eagle-best.png` | `eagle-region/settings-eagle-kinds.json` (last try) | | Flat colour, then round dots, then small dark cones: at panel scale every pine came back as a grey crown, dead trees as mist puffs |
| 52 | 2026-12-31 | 3x zoom in nine tiles, each on the previous composite; pines painted as small dark cones, dead trees as pale strokes | `eagle_kinds_tiles.sh` (`eagle-kinds-z`), seed 2 | same | `eagle-region/settings-eagle-kinds-z.json` | `p01b-eagle-kinds.png` (**kept**) | Clumps of dark firs through the forest, as in panel 1; a few dead trees came out as pale firs |
| 53 | 2026-12-31 | 2x upscale, eagle preset with the mix | `upscale_tiles.py --prompt eagle --trav eagle` | #52 + the travellers' 21x repaint | `p01b-eagle-kinds-2x-settings.json` | `p01b-eagle-kinds-2x.png` (**kept**) | The user's pick over #26 (Dec 31): panel 2 now has the same forest as panels 1 and 3 |

Note: `../locations/al-thor-farm/blockout/eagle-*.png` are now rendered with the Westwood's kinds (canopy materials, edge trees). The eagle base #18 was made from the earlier guides; its shapes match (same depth), the edges and materials do not.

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
- A block-out (simple 3D shapes at true size) fixes proportions before any painting: the depth and edge maps carry them.
- A smooth surface in a depth map reads as ground or snow. To get a forest from above, draw crown outlines into the edge map.
- At small scale, every noun in a prompt is drawn big (travellers, sheep). Leave small things out of the base and add them with a zoomed repaint.
- For a zoomed repaint, render the block-out at the crop's own size (`render(win=...)`), not an enlarged crop of the panel's guides: the shapes stay sharp.
- From above, every box reads as a cart and every round outline as a wheel. Build animals and people from ellipsoids, give people shoulders.
- Name each person apart in the prompt, with his place ("on the near side"); a dark hooded figure near the travellers reads as the rider: keep their cloaks light.
- Paste a zoomed repaint with a mask tight to the objects and their shadows, or the repainted ground leaves a halo.
- Tiled upscale with the union ControlNet in "tile" mode: below denoise 0.6 Cheyenne adds no detail; the tile guide must stay strong (0.6, to 80% of the steps) or a view from above turns into a side-on landscape. Keep the tile prompt generic.
- After any pass that changes the ground, re-paste small objects from their zoomed repaint without their old ground, and darken their shadows on the new one.
- A prompt alone cannot place things left, middle and right: block out the layout, even for a landscape.
- A far forest is flat in a depth map and comes out as sand or hills: start from a rough colour painting (img2img), and give the region a reference of the forest's texture through IP-Adapter (style transfer). In this ink style, "forest" alone is drawn as dark pines.
- Crown outlines only help where crowns are several pixels wide; at grazing angles, thin them in screen space or they fill the edge map solid.
- Once the painting drifts from the block-out, block-out masks miss: place masks by hand on the painted picture (ellipses), and paint the guide (cloud caps) into them.
- A view from straight behind hides whatever walks in front (the mare behind her cart): turn the group a little along the road, or the model paints the hidden shape as something else.
- Two hair colours in one prompt swap between the men: paint them on the heads of the colour guide and leave them out of the prompt.
- "Backlit" puts a glowing rim around small figures; ask for flat overcast light.
- Paste only the solid objects and darken the base under their shadows: a repainted patch of road shows as a block. Fade the shadows before the box edge.
- One forest, one source: describe it once (a location card for the forest itself), build it with one generator in every block-out, and take each panel's wording, colours and reference from there. Each panel describing its own forest gave three forests.
- A noise field with a share threshold makes believable clumps, but check the share in the view itself: a seed can put twice the average in front of the camera.
- A reference image carries its landscape along (panel 1's ridges came back as hills): keep its weight low when only its trees are wanted.
- Long wording for one object spreads to the others (the cart's "spoked wheels" turned a mare's rump and a quiver into wheels): put the hardest subject first and weight it.
- At 50 px, a thin blade becomes tines and a wide one a broom; two flat cones tip to tip read as a spear head.
- Small features that a panel's style does not draw (pines among round crowns) need pixels: repaint them zoomed, in tiles, each on the previous result.
