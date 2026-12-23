#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
SAMPLES=${SAMPLES:-128}
RES=${RES:-1600x1120}

S=projects/bar-credenza/export_parts.scad
PARTS=projects/bar-credenza/exports/parts
OUT=projects/bar-credenza/renders
mkdir -p "$PARTS" "$OUT"

echo "Exporting per-part STLs..."
rm -f "$PARTS"/*.stl

ex() {
  openscad -o "$PARTS/$1.stl" -D 'mode="none"' -D "PART=\"$1\"" "$S" >/dev/null 2>&1
}

for p in top bottom left right mid_shelf divider book_divider back false_back \
         drawer_left drawer_right door_right plates \
         leg0 leg1 leg2 leg3 brass riser_top \
         bottles_green bottles_amber bottles_clear caps \
         books_dark books_cream books_rust; do
  ex "$p" &
done
wait
echo "STLs exported."

render() {
  local wood=$1 view=$2 staged=$3 riser=$4 out=$5
  "$BLENDER" -b --python-exit-code 1 -P projects/bar-credenza/render_scene.py -- \
    --wood "$wood" --view "$view" --staged "$staged" --riser "$riser" \
    --samples "$SAMPLES" --res "$RES" --parts "$PARTS" --out "$OUT/$out"
}

render walnut hero  1 1 beauty_walnut_staged.png
render walnut front 1 1 beauty_walnut_front.png
render walnut hero  0 0 beauty_walnut_empty.png
render cherry hero  1 1 beauty_cherry_staged.png

echo "All renders complete."
