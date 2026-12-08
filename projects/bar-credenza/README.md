# Bar credenza

A compact sideboard sized for a 46-inch wall bay between a sectional couch and an electric baseboard heater. **42 × 15 × 30 inches overall**: a 21-1/2-inch mitred carcase on 8-1/2-inch splayed tapered legs mounted with 1/8-inch angled steel plates.

![Bar credenza in walnut with removable two-tier bottle step and upright cookbooks](renders/beauty_walnut_staged.png)

The piece holds three functions in one footprint without mixing loose cables or horizontal book stacks into the bar surface:

- **Top gallery:** 42 × 15 inches, with an optional removable 2-1/4-inch closed-front step plinth for two staggered rows (~16–20 spirit bottles). No mixing zone is reserved on top.
- **Upper drawers:** Two equal inset bays (19-7/8 × 5 inches clear) taking 12-inch side-mount drawer boxes. The left drawer holds a 15-inch laptop, 15.6-inch portable monitor, mouse and headphones; the right drawer holds bar tools and coasters.
- **Lower bays:** Left side open for upright cookbooks with a full-height 1/2-inch divider and a removable false back creating a 3-1/2-inch rear void over the wall outlet for the laptop power brick. Right side closed behind an inset door hinged on the right (opening away from the adjacent dining chair) for overflow tall bottles and glassware.

- [Build guide](BUILD.md): cut list, dado and mitre sequence, rear outlet chase, drawer boxes, inset reveals and leg plates.
- [OpenSCAD model](bar_credenza.scad): design math in inches; exports millimetres.
- [Verification script](verify.py): checks real exported STL bounding spans, assembled envelope and pairwise clearances.

## Dimensions and material options

| Metric | Dimension | Notes |
|---|---|---|
| Overall footprint | `42 × 15 × 30 in` | Leaves ~4 in clearance to baseboard heater; top aligns with dining table (~30 in) and couch back |
| Carcase box | `42 × 15 × 21-1/2 in` | 1.95:1 box proportion; 3/4-inch stock with 45° mitred outer corners and 1/16-inch front chamfers |
| Legs and mounting | `8-1/2 in` total lift | Turned tapered wood legs with 3/4-inch brass ferrules on 2-3/4-inch square 10° steel mounting plates |
| Clear interior bays | `19-7/8 in W` × 2 | Upper bays `5 in H`; lower bays `14-1/4 in H`; 3-1/2-inch rear outlet chase behind lower-left bay |

Veneered 3/4-inch walnut or cherry plywood with matching iron-on edge banding avoids cross-grain movement across the 15-inch carcase depth and cuts cleanly with the track saw's scoring pass. Solid 3/4-inch walnut or cherry also works if grain runs horizontally along top/bottom and vertically on the sides, with elongated rear mounting slots.

![Bar credenza in warm cherry](renders/beauty_cherry_staged.png)

![Exploded assembly showing mitred outer panels, dadoed internal frame, drawer boxes and steel leg plates](renders/exploded.png)

## Generate the project files

```sh
projects/bar-credenza/render.sh
projects/bar-credenza/render_beauty.sh
python3 projects/bar-credenza/verify.py
python3 lib/build_guides.py
```
