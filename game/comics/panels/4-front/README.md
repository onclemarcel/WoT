# Panel 4: the travellers from the front, the rider far behind

**Final (Jan 2):** `p04-front-best-2x.png` (1664 x 2432), from `p04-front-best.png` (832 x 1216), the user's own edit of the previous final: the wind flapping both cloaks, the cart showing its barrels (log passes 178–179). The 2x: `$PY -I upscale_tiles.py ../panels/4-front/p04-front-best.png $OUT/2x.png --prompt front --denoise 0.3`, then Rand's hair back to auburn: `$PY -I hair_colour.py $OUT/2x.png ../panels/4-front/p04-front-best-2x.png --ellipse 372 1030 100 66 --exclude 330 1058 452 1175 --light 180 --sat 0.2 --like ../panels/4-front/p04-front-best.png` (from `tools/`).

Before (the previous final, now in `steps/v1/`): `steps/v1/p04-front-best-2x.png` (1664 x 2432), from `steps/v1/p04-front-best.png`. Log passes 54–63 and 73.

Run from `game/comics/tools` with the ComfyUI venv python, `PY=".../ComfyUI/.venv/Scripts/python.exe"`, and `OUT` a scratch folder. Every step writes its settings JSON; the seeds below are the kept ones. The block-outs have changed since some of these steps (see the log), so a re-run gives close but not identical images: the kept images here are the record.

| Step | Command | Kept |
| --- | --- | --- |
| Block-out, front camera, with the rider | `$PY -I scenes/al_thor_farm.py ../locations/al-thor-farm/blockout front` | `../locations/al-thor-farm/blockout/front-*.png` |
| Base | `$PY -I render_blockout.py front ../locations/al-thor-farm/blockout $OUT 14` | `steps/p04-front-s14.png`, `steps/settings-p04-front.json` |
| Tam, at 2x with his card and body reference | `$PY -I repaint_blockout_region.py front-tam steps/p04-front-s14.png ../locations/al-thor-farm/blockout $OUT 9` | `steps/settings-front-tam.json` |
| Rand, on that result | `$PY -I repaint_blockout_region.py front-rand $OUT/p04-front-s14-front-tam-s9.png ../locations/al-thor-farm/blockout $OUT 5` | `steps/settings-front-rand.json` |
| The rider at 10x, pasted faint | `$PY -I repaint_blockout_region.py front-rider <that result> ../locations/al-thor-farm/blockout $OUT 1` | `steps/front-rider-s1.png` (the zoom), `p04-front-best.png`, `steps/settings-front-rider.json` |
| 2x upscale, the rider re-pasted | `$PY -I upscale_tiles.py p04-front-best.png $OUT/p04-front-best-2x.png --prompt front --denoise 0.45 --travellers steps/front-rider-s1.png ../locations/al-thor-farm/blockout --trav front-rider` | settings |
| Rand's hair back to the 1x's auburn, by hand | `$PY -I hair_colour.py $OUT/p04-front-best-2x.png p04-front-best-2x.png --ellipse 382 1068 92 82 --exclude 335 1055 432 1180 --light 180 --sat 0.2 --like p04-front-best.png` | `p04-front-best-2x.png` |

Paths are relative to this folder.
