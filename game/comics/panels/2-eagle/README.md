# Panel 2: the eagle view of the farm

**Final:** `p01b-eagle-kinds-2x.png` (2688 x 1536), from `p01b-eagle-kinds.png`. Log passes 14–26 and 51–53.

Run from `game/comics/tools` with the ComfyUI venv python, `PY=".../ComfyUI/.venv/Scripts/python.exe"`, and `OUT` a scratch folder. Every step writes its settings JSON; the seeds below are the kept ones. The block-outs have changed since some of these steps (see the log), so a re-run gives close but not identical images: the kept images here are the record.

| Step | Command | Kept |
| --- | --- | --- |
| Block-out, eagle camera | `$PY -I scenes/al_thor_farm.py ../locations/al-thor-farm/blockout plan eagle` | `../locations/al-thor-farm/blockout/eagle-*.png` |
| Base | `$PY -I render_blockout.py eagle ../locations/al-thor-farm/blockout $OUT 5555` | `steps/p01b-eagle-s5555.png`, `steps/settings-p01b-eagle.json` |
| The clearing at 1.6x | `$PY -I repaint_blockout_region.py eagle-clearing steps/p01b-eagle-s5555.png ../locations/al-thor-farm/blockout $OUT 2` | `steps/p01b-eagle-s5555-eagle-clearing-s2.png`, `steps/settings-eagle-clearing.json` |
| The travellers at 21x (zoomed view `travellers`) | `$PY -I repaint_blockout_region.py eagle-travellers steps/p01b-eagle-s5555-eagle-clearing-s2.png ../locations/al-thor-farm/blockout $OUT 2` | `steps/eagle-travellers-s2.png` (the zoom), `steps/p01b-eagle-best.png`, `steps/settings-eagle-travellers.json` |
| The Westwood's pines and dead trees, 3x in nine tiles | `sh eagle_kinds_tiles.sh steps/p01b-eagle-best.png ../locations/al-thor-farm/blockout $OUT 2` | `p01b-eagle-kinds.png`, `steps/settings-eagle-kinds-z.json` |
| 2x upscale, travellers re-pasted | `$PY -I upscale_tiles.py p01b-eagle-kinds.png $OUT/p01b-eagle-kinds-2x.png --prompt eagle --travellers steps/eagle-travellers-s2.png ../locations/al-thor-farm/blockout --trav eagle` | `p01b-eagle-kinds-2x.png` + settings |

Rejected tries kept as settings only: `settings-eagle-yard.json` (pass 21), `settings-eagle-kinds.json` (pass 51). Paths are relative to this folder.
