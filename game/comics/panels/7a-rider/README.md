# Panel 7A: the rider, close

**Final (Jan 2):** `p07a-rider-best-2x.png` (1216 x 2432), from `p07a-rider-best.png` (608 x 1216), approved by the user. Log passes 170–173.

Ch. 1: Rand looks straight at the rider; inside the hood only shadow, yet he feels watched, and hatred. Panel 7A is Rand's view of panel 6's rider, closer (a long lens from his eyes): the top half of the rider over the black horse's head and ears, the hood at the top third. Nothing in it moves. The user's direction (Jan 2): a close-up, dark, gloomy, spooky, the black hood, the sky darker as if he absorbed all the rest.

| Step | Command | Kept |
| --- | --- | --- |
| Block-out, view `p7a` | `$PY -I scenes/al_thor_farm.py ../panels/7a-rider/blockout p7a` | `blockout/p7a-*.png` |
| The colour guide darkened round him (new `grade_init.py`: everything but the rider, his horse and the hood's inside desaturated, tinted cold and darkened, to 0.38 at the hood and 0.62 at 700 px) | `$PY -I grade_init.py ../panels/7a-rider/blockout/p7a-paint.png ../panels/7a-rider/blockout p7a ../panels/7a-rider/blockout/p7a-paint-dark.png --keep rider rider_horse hood_in --centre 304 340 700 --dark 0.38 0.62 --sat 0.45` | `blockout/p7a-paint-dark.png` |
| Base: seeds 1-4 at 0.8 (faces in the hood, glowing eyes, a brown horse with a blaze, spires); the prompt tightened (an empty hood of solid shadow, a jet black horse without markings, bays, blazes, hair and spires in the negative) and 0.72; seeds 1-6, kept seed 2 (the only empty hood without eye glints) | `$PY -I render_blockout.py p7a ../panels/7a-rider/blockout $OUT 1 2 3 4 5 6` | `steps/p07a-rider-s2.png`, `steps/settings-p07a-rider.json` (the first run: `steps/settings-p07a-rider-first.json`) |
| The white star on the horse's forehead erased | `$PY -I erase_line.py ../panels/7a-rider/steps/p07a-rider-s2.png $OUT/e1.png --line 303 970 300 1048 --width 24 --blob 302 1012 17 --blob 300 985 14 --sigma 7` | |
| The pale hair inside the hood darkened away: a dark copy pasted through an ellipse | `$PY -I grade_init.py $OUT/e1.png $BD p7a $OUT/dark.png --dark 0.3 0.3 --sat 0.3 --tint 70 74 82 0`, then `$PY -I patch_from.py $OUT/e1.png $OUT/dark.png $OUT/e2.png --ellipse 300 395 92 105 --feather 12` | |
| The horse's head cooled (the brown glints out) | `$PY -I grade_init.py $OUT/e2.png $BD p7a $OUT/desat.png --dark 0.92 0.92 --sat 0.25 --tint 70 74 82 0`, then `$PY -I patch_from.py $OUT/e2.png $OUT/desat.png $OUT/e3.png --ellipse 300 1090 150 150 --feather 20` | |
| What was left of the star darkened | `$PY -I grade_init.py $OUT/e3.png $BD p7a $OUT/dark55.png --dark 0.55 0.55 --sat 0.3 --tint 70 74 82 0`, then `$PY -I patch_from.py $OUT/e3.png $OUT/dark55.png $OUT/e4.png --ellipse 302 1010 24 46 --feather 8` | |
| The two pale patches at the lower edges darkened | `$PY -I grade_init.py $OUT/e4.png $BD p7a $OUT/dark50.png --dark 0.5 0.5 --sat 0.4 --tint 70 74 82 0.2`, then `$PY -I patch_from.py $OUT/e4.png $OUT/dark50.png ../panels/7a-rider/p07a-rider-best.png --ellipse 15 790 75 150 --ellipse 605 770 55 160 --feather 18` | `p07a-rider-best.png` |
| 2x at 0.3 (tile prompt `p7a`: materials only, face and eyes in the negative); no re-paste | `$PY -I upscale_tiles.py ../panels/7a-rider/p07a-rider-best.png ../panels/7a-rider/p07a-rider-best-2x.png --prompt p7a --denoise 0.3` | `p07a-rider-best-2x.png`, `p07a-rider-best-2x-settings.json` |

`BD=../panels/7a-rider/blockout`. Commands run from `tools/`.
