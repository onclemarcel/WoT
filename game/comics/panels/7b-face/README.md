# Panel 7B: Rand's face, frightened

**Final (Jan 2, the user's version):** `p07b-face-best-2x.png` (1920 x 2048), from `p07b-face-best.png` (960 x 1024), the user's own close-up of panel 6's face: the fear carried straight on from panel 6, with drops of sweat, the eyes and mouth opened wider (log passes 178–179). The 2x, `p07b-face-best-2x.png` (1920 x 2048): `$PY -I upscale_tiles.py ../panels/7b-face/p07b-face-best.png $OUT/2x.png --prompt p7b --denoise 0.3` (a new tile prompt, materials only), then the sweat drops pasted back (the pass softened them): `$PY -I patch_from.py $OUT/2x.png ../panels/7b-face/p07b-face-best.png ../panels/7b-face/p07b-face-best-2x.png --scale 2 --ellipse 462 584 10 30 --ellipse 477 690 10 38 --ellipse 460 762 10 22 --ellipse 655 335 9 14 --ellipse 602 638 6 6 --feather 2` (from `tools/`).

Before (the painted version below, now in `steps/v1/`): `steps/v1/p07b-face-best.png` (1024 x 1024). Log passes 174–177. File paths in its table that end at `p07b-face-best.png` now mean `steps/v1/p07b-face-best.png`.

Ch. 1: Rand cannot move; he feels the rider's hatred, for him above all things. Close-up of his face, frightened, his eyes wide, the wind in his hair; the rider's gloom reaches him (the background darkened as in 7A).

| Step | Command | Kept |
| --- | --- | --- |
| Block-out, view `p7b`: the MPFB head with the fear expression (`characters/rand/head-rand-fear.npz`) | `$PY -I scenes/al_thor_farm.py ../panels/7b-face/blockout p7b` | `blockout/p7b-*.png` |
| The colour guide's background darkened and cooled (Rand, his hair and clothes kept, at 0.9) | `$PY -I grade_init.py ../panels/7b-face/blockout/p7b-paint.png ../panels/7b-face/blockout p7b ../panels/7b-face/blockout/p7b-paint-dark.png --keep skin hair_rand lips eye brow eye_white tunic cloak --dark 0.5 0.62 --centre 1024 200 1100 --sat 0.45 --keep-dark 0.9` | `blockout/p7b-paint-dark.png` |
| His face kept like panel 6's: a crop of it (box 170 340 450 640 of `6-back/p06-back-best.png`) through IP-Adapter, 0.4 linear ending 0.6 | | `steps/ref-p06-head.png` |
| Base, three runs of seeds 1-6: at 0.75 bright, snowy, brown hair, blue eyes, blood on the cheek (the reference's orange washes); at 0.65 with auburn hair, grey eyes and blood in the negative, the background darker, but bare shoulders; the tunic and hood named, bare shoulders in the negative: seed 2 | `$PY -I render_blockout.py p7b ../panels/7b-face/blockout $OUT 1 2 3 4 5 6` | `steps/p07b-face-s2.png`, `steps/settings-p07b-face.json` (earlier runs: `-first`, `-second`) |
| The hazel irises made grey | `$PY -I grade_init.py ../panels/7b-face/steps/p07b-face-s2.png $BD p7b $OUT/grey.png --dark 1.0 1.0 --sat 0.1 --tint 80 88 96 0.3`, then `$PY -I patch_from.py ../panels/7b-face/steps/p07b-face-s2.png $OUT/grey.png $OUT/f1.png --ellipse 440 414 30 30 --ellipse 650 402 22 28 --feather 3` | |
| The lips toned down (pink, like lipstick) | `$PY -I grade_init.py $OUT/f1.png $BD p7b $OUT/lip.png --dark 0.96 0.96 --sat 0.5 --tint 80 88 96 0`, then `$PY -I patch_from.py $OUT/f1.png $OUT/lip.png ../panels/7b-face/p07b-face-best.png --ellipse 572 708 90 42 --feather 8` | `p07b-face-best.png` |

`BD=../panels/7b-face/blockout`. Commands run from `tools/`.
