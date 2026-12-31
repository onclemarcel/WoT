# Image tests: log

One row per pass, so any image can be traced back to the script, the inputs and the settings that made it, and so it can be remade. Scripts are in `../tools/`. Each pass writes a settings JSON (prompts, seeds, weights). The PNGs that ComfyUI saves also carry their full graph in the file metadata (`prompt` text chunk). Composites built in Python (`p02-repaint-*`, `p02-regions-*`) do not, so their settings JSON is the record.

**Where the files are (since Dec 31):** each finished panel has its own folder here, `1-panorama/`, `2-eagle/`, `3-road/`, `4-front/`: the final 2x and the 1x it came from at the top, and in `steps/` everything needed to remake them (bases, the zoomed repaints that get re-pasted, every settings JSON; the old `eagle-region/`, `road-region/`, `front-region/` and `panorama-region/` subfolders were merged into `steps/`). Each folder's `README.md` gives the chain of commands. The file names below are unchanged. The Panel A2 tests (passes 1–13: `p02-*`, `repaint*/`, the early `settings-*.json`) were removed from the tree; they are in git history up to commit 56b95eb, and their scripts and ComfyUI graphs are in `../tools/archive/`.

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

## Panel 4, and panel 3 matched to it (Dec 31)

The user asked for panel 4, with panel 3 made consistent with it: the cart along the road (in panel 3 it crossed it), the casks in the cart bed (lying or upright, either), Rand's long brown cloak, Tam's head (in panel 3 it read as brown hair or a brown hood). Panel 4 came first; panel 3's travellers were then redone to match it. New card: `../characters/rider/look.md` (Ch. 1 only), written before the rider was drawn. Block-out view `front` (eye level, 4.5 m ahead of the group, looking back west, the rider 80 m back on the road); the travellers gained skin and hair materials, arms and hands, and Bela a split rump and a dark tail.

| # | Date | Goal | Script | Inputs | Settings | Best output | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 54 | 2026-12-31 | Panel 4 base from the front block-out, people in the prompt, cards' wording | `render_blockout.py front` | `front-depth/edges/paint` | denoise 0.88, ref Westwood near 0.25, seeds 1–4 | none | The men drawn from behind (plain spheres for heads), grey hair on Rand, Tam turned into a barrel, the spear into a lamp post |
| 55 | 2026-12-31 | Faces: skin and hair materials on the heads (face toward the camera), Tam's cloak a thin sheet, "faces toward the viewer" | same | new guides | seeds 11–14 | none | Front-facing now; the hair swapped (grey on the left) or both men red-haired |
| 56 | 2026-12-31 | Hold the painted hair colours | same | same | denoise 0.8, seeds 13–16 | `p04-front-s14.png` (**base**) | Bela, the cart behind her and the road very good; Rand in a short capelet with a forked stick, Tam young and red-haired: both to repaint |
| 57 | 2026-12-31 | Tam, region at 2x with his card and body reference | `repaint_blockout_region.py front-tam` | #56 | ref 0.45, seeds 1–4 | none | Face and grey hair right; the reference's vest copied, no cloak, the spear masked away |
| 58 | 2026-12-31 | Box up to the spear blade, cloak and spear weighted, reference 0.3 | same | #56 | seeds 4–7 | none | Cloak flapping; but in Bela's brown it became a second horse, and the spear stood apart from his hand with a lantern glow |
| 59 | 2026-12-31 | Arms and hands in the block-out (his hand on the spear), his cloak a greyer brown in the guide | same | #56 | seeds 6, 8, 9, 10 | `front-region/settings-front-tam.json`, s9 (**kept**) | Grey hair, cloak blowing out, hand on the spear, blade at the top |
| 60 | 2026-12-31 | Rand, same method | `front-rand` | #59 | ref 0.45, seeds 1–4 | none | Bow and hand at the chest good; the reference's vest and scarf, no long cloak, pale halos |
| 61 | 2026-12-31 | Reference 0.25, the long earth-brown cloak weighted | `front-rand` | #59 | seeds 1, 3, 5, 6 | s5 (**kept**) | Long brown cloak wrapped tight, hunched, bow in the other hand |
| 62 | 2026-12-31 | The rider, 10x zoom on the block-out speck, pasted faint (haze 0.45) | `front-rider` | #61 | the rider card's identity, seeds 1–4 | `front-region/front-rider-s1.png` (**kept**) | A hooded rider on a black horse facing the travellers, cloak hanging straight; a faint dark shape at panel scale. s3 had a hat |
| 63 | 2026-12-31 | 2x upscale, new "front" tile preset (people allowed), the rider re-pasted | `upscale_tiles.py --prompt front --trav front-rider` | #62 | denoise 0.45, tile 0.6 to 0.8 | `p04-front-best.png`, `p04-front-best-2x.png` (**kept**) | Faces hold; Rand's hair a little browner than his card. Tam has a short beard and moustache (card: clean-shaven or stubble) |
| 64 | 2026-12-31 | Panel 3's travellers matched: the cart along the road (yaw 6), the barrels lying, the hair materials | `repaint_blockout_region.py road-travellers` | `p03-road-s1.png`, new `roadtrav-*` | seeds 1–4 | none | Wheels everywhere: Rand, the barrel ends, Tam's cloak |
| 65 | 2026-12-31 | No wheel wording, edges 0.45, Tam's grey hair named | same | same | seeds 1–6 | none | Bela's rump, straight from behind, painted as a third man sitting on the cart; grey hair on everyone |
| 66 | 2026-12-31 | Bela's tail and mane in a dark colour, ears; the brandy casks off the middle | same | same | seeds 1–5 (a CUDA error killed the server on 6) | none | Still a man in the cart; the casks on the corners read as heads |
| 67 | 2026-12-31 | Two haunches, the neck no higher than her back, casks low between the rows | same | same | seeds 1–6 | none | Still a third man; Tam's cloak took the "dark tail" |
| 68 | 2026-12-31 | Group turned 6 degrees left, with the painted road's lean | same | same | seeds 1–4 | none | Empty carts, grey hair on both men |
| 69 | 2026-12-31 | Guide colours around each card colour (`paint_norm`: the fixed divisor painted everything the same near-black brown), no mane, no hair word | same | same | seeds 1–4 | none | Readable guide; but the skin under the hair showed from behind as a face (Tam turned to the viewer), his cloak became a shield |
| 70 | 2026-12-31 | Hair over the back of the heads, Tam's cloak smaller in this view, turned 10 degrees left | same | same | seeds 1–6 | `road-region/road-travellers-s4.png` | Bela's rump, harness and tail read from behind; barrels lying, cart along the road; Rand's long brown cloak. Tam brown-haired in every seed |
| 71 | 2026-12-31 | Tam's hair greyed on the zoom (a few pixels at panel scale) | `hair_colour.py ... --ellipse 300 308 30 30 --grey` | #70 | warm light grey, shading kept | `road-region/road-travellers-s4g.png`, `p03-road-best.png` (**kept**) | Reads as a grey head; replaces the Dec 31 travellers (road-travellers-s2, in git history) |
| 72 | 2026-12-31 | Panel 3 2x again, the new travellers re-pasted | `upscale_tiles.py --prompt road --trav road` | #71 | as #48 | `p03-road-best-2x.png` (**kept**) | Same landscape as before; the group now walks along the road, seen from behind |
| 73 | 2026-12-31 | The user: Rand's hair redder, as in the 1x (the 2x tile pass browned it) | `hair_colour.py --like p04-front-best.png` | #63 | ellipse 382 1068 92 82, face box excluded, light 180, saturation 0.2 (lower let the pale ground take the tint) | `p04-front-best-2x.png` (**kept**) | Chestnut-auburn again, the 2x's strands and detail kept |

Note: the block-out kept changing after #56 (hands, Bela's rump and tail, the casks). `../locations/al-thor-farm/blockout/front-*.png` are the final guides; #56–#62 were made from earlier ones, so a re-run gives slightly different shapes. The kept images are in the repo for that reason.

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
- A plain sphere for a head is drawn as the back of a head: give heads a face colour on the side that faces the camera and hair over the crown and the back (in their own materials), or the men turn away.
- A figure repaint with a body reference copies its clothes above about 0.3: keep the reference low and weight the clothes the card asks for.
- Two neighbours in the same colour merge (Tam's cloak in Bela's brown became a second horse): keep touching shapes apart in the guide.
- A hand on a prop must be in the block-out; without arms the figures held nothing, and the spear stood beside the man.
- A horse seen straight from behind needs a split rump and a dark tail between the shafts, and still tends to become a person: follow the road's own lean a few degrees so her flank shows.
- A colour guide shaded by a fixed divisor turns every dark colour into the same near-black: shade each material around its own card colour.
- Hair a few pixels wide at panel scale can be fixed by hand on the zoom (`tools/hair_colour.py --grey`); naming it in the prompt spreads it to everyone.
- A tiled 2x at denoise 0.45 drifts colours (red hair to brown): shift them back to the 1x by hand (`hair_colour.py --like`), keeping the 2x's detail.
