#!/bin/sh
# Panel 2: the Westwood's pine clumps and dead trees over the whole eagle panel: region eagle-kinds-z in nine 3x tiles
# of 448 x 256 (no overlap; each mask fades out a few pixels before its tile edge), each tile repainted on the previous
# composite (repaint_blockout_region.py). Usage: sh eagle_kinds_tiles.sh <panel.png> <blockout_dir> <out_dir> <seed>
PY="C:/Users/march/AppData/Local/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe"
cur="$1"; mkdir -p "$3"
for y in 0 256 512; do for x in 0 448 896; do
  d="$3/t-$x-$y"
  REGION_BOX="$x,$y,$((x + 448)),$((y + 256))" "$PY" -I "$(dirname "$0")/repaint_blockout_region.py" eagle-kinds-z "$cur" "$2" "$d" "$4" || exit 1
  cp "$d/$(basename "${cur%.png}")-eagle-kinds-z-s$4.png" "$3/step-$x-$y.png"; cur="$3/step-$x-$y.png"
done; done
cp "$cur" "$3/result.png"; echo "result: $3/result.png"
