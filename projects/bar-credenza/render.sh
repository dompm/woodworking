#!/usr/bin/env bash
# Bar credenza: OpenSCAD publication views, SVG process diagrams, and assembly STL.
set -euo pipefail
cd "$(dirname "$0")/../.."          # repo root

S=projects/bar-credenza/bar_credenza.scad
OUT=projects/bar-credenza/renders
EXP=projects/bar-credenza/exports
mkdir -p "$OUT" "$EXP"
. lib/cameras.sh

echo "rendering bar credenza drawings"

# Exploded assembly (42" x 15" x 30" expanded)
re exploded      1600,1200  115,-120,76,21,7.5,16.0  -D 'mode="exploded"'

# Bare carcase front elevation (dadoes, bays, false back)
r carcass_front  1500,1000  o 21,7.5,19.25,90,0,0,84 -D 'mode="carcass"'

# Rear-left view showing 3.5" outlet chase, recessed false back & rear rabbet
re rear_chase    1500,1100  -46,96,42,20,7.5,14.5    -D 'mode="rear_chase"'

# Separated corner joint (45-deg mitre + 1/4" mid-shelf dado)
re joint         1300,950   19,-22,34.5,2.2,3.5,26.8 -D 'mode="joint"'

echo "generating SVG diagrams"
python3 projects/bar-credenza/illustrate.py

echo "exporting assembly mesh"
openscad -o "$EXP/bar_credenza.stl" -D 'mode="empty"' -D 'show_riser=true' "$S" >/dev/null 2>&1

echo done
