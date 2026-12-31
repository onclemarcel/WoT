# Panel 1: the panorama, the wind's path

**Final:** `p01a-panorama-best-2x.png` (3072 x 1280), from `p01a-panorama-best.png`. Log passes 27–33.

Run from `game/comics/tools` with the ComfyUI venv python, `PY=".../ComfyUI/.venv/Scripts/python.exe"`, and `OUT` a scratch folder. Every step writes its settings JSON; the seeds below are the kept ones. The block-outs have changed since some of these steps (see the log), so a re-run gives close but not identical images: the kept images here are the record.

| Step | Command | Kept |
| --- | --- | --- |
| Block-out (and its colour painting) | `$PY -I scenes/westwood_panorama.py ../locations/westwood-panorama/blockout panorama` | `../locations/westwood-panorama/blockout/` |
| Base, img2img from the painting | `$PY -I render_blockout.py panorama ../locations/westwood-panorama/blockout $OUT 1 2 3 4` | `steps/p01a-panorama-s4.png`, `steps/settings-p01a-panorama.json` |
| The Westwood region | `$PY -I repaint_blockout_region.py panorama-wood steps/p01a-panorama-s4.png ../locations/westwood-panorama/blockout $OUT 1` | `steps/p01a-panorama-s4-panorama-wood-s1.png`, `steps/settings-panorama-wood.json` |
| Cloud caps on the peaks | `$PY -I repaint_blockout_region.py panorama-peaks steps/p01a-panorama-s4-panorama-wood-s1.png ../locations/westwood-panorama/blockout $OUT 2` | `p01a-panorama-best.png`, `steps/settings-panorama-peaks.json` |
| 2x upscale | `$PY -I upscale_tiles.py p01a-panorama-best.png $OUT/p01a-panorama-best-2x.png --prompt panorama` | `p01a-panorama-best-2x.png` + settings |

Paths in the commands are relative to this folder (`../panels/1-panorama/` from `tools`).
