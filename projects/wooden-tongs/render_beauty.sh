#!/usr/bin/env bash
# CAD-derived Cycles render in the shared studio. Run from any directory.
set -euo pipefail
cd "$(dirname "$0")/../.."
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
PARTS=projects/wooden-tongs/exports/parts
mkdir -p "$PARTS"
for part in arm spacer; do
  openscad -o "$PARTS/$part.stl" -D "mode=\"$part\"" projects/wooden-tongs/wooden_tongs.scad
done
"$BLENDER" -b --python-exit-code 1 -P projects/wooden-tongs/render_scene.py -- \
  --samples "${SAMPLES:-192}" --res "${RES:-1800x1350}" \
  --out "${OUT:-projects/wooden-tongs/renders/beauty_maple.png}"
