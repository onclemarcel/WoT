# Panel 3: the Quarry Road, high view

**Final:** `p03-road-best-2x.png` (2432 x 1664), from `p03-road-best.png`. Log passes 34–50 and 64–72.

Run from `game/comics/tools` with the ComfyUI venv python, `PY=".../ComfyUI/.venv/Scripts/python.exe"`, and `OUT` a scratch folder. Every step writes its settings JSON; the seeds below are the kept ones. The block-outs have changed since some of these steps (see the log), so a re-run gives close but not identical images: the kept images here are the record.

| Step | Command | Kept |
| --- | --- | --- |
| Block-out, road view without the travellers | `$PY -I scenes/al_thor_farm.py ../locations/al-thor-farm/blockout road` | `../locations/al-thor-farm/blockout/road-*.png` |
| Base, img2img from the Westwood colour guide | `$PY -I render_blockout.py road ../locations/al-thor-farm/blockout $OUT 1` | `steps/p03-road-s1.png`, `steps/settings-p03-road.json` |
| Travellers' guides, the road view zoomed 8x (separate run) | `$PY -I scenes/al_thor_farm.py ../locations/al-thor-farm/blockout roadtrav` | `../locations/al-thor-farm/blockout/roadtrav-*.png` |
| The travellers | `$PY -I repaint_blockout_region.py road-travellers steps/p03-road-s1.png ../locations/al-thor-farm/blockout $OUT 4` | `steps/road-travellers-s4.png`, `steps/settings-road-travellers.json` |
| Tam's hair, by hand on the zoom | `$PY -I hair_colour.py steps/road-travellers-s4.png steps/road-travellers-s4g.png --ellipse 300 308 30 30 --grey`, then paste the head (box 32,33,44,45 of the 140 x 112 patch) at 588,460 | `steps/road-travellers-s4g.png`, `p03-road-best.png` |
| 2x upscale, travellers re-pasted | `$PY -I upscale_tiles.py p03-road-best.png $OUT/p03-road-best-2x.png --prompt road --travellers steps/road-travellers-s4g.png ../locations/al-thor-farm/blockout --trav road` | `p03-road-best-2x.png` + settings |

Rejected try kept as settings only: `settings-road-snow.json` (pass 40). Paths are relative to this folder.
