# Travel Yahtzee box

[Open the illustrated build guide](guide.html) · [Illustrated router-table guide](router-table-guide.html)

A Christmas gift: a slim sliding-lid box for a personalized 4 × 6-inch
scorepad, five 15 mm dice, and a Zebra TS-3-sized mini mechanical pencil.
The dice and pencil each have their own transverse compartment above the pad.

**Current simple build: butt-jointed corners, grooved ¼-inch walls and a ⅛-inch plywood lid.**
**Optional: finger joints**, with the same outside dimensions and
contents but an additional corner-machining setup. Glued-on lid tracks remain a selectable
alternative to grooves for either corner style.

![Simple butt-joint version, open](renders/butt_open.png)

## Dimensions at a glance

Cutting and compartment dimensions are in **fractional inches, in steps of
1/16 inch or larger**. These are actual revised model dimensions, not rounded
copies of the old metric layout. The lid blank is slightly oversized for
fitting. Groove width, running clearance and other fitted dimensions stay in
decimal inches where needed; set them with an actual finished lid sample.
The stock settings are nominal **¼-inch walls/bottom and a ⅛-inch lid**.

<!-- measurements:overview -->
| Measurement | Grooved version | Added-strip alternative |
|---|---|---|
| Outside width × length × height | 4 5/8 × 8 1/2 × 1 7/16 in | 5 1/8 × 8 1/2 × 1 7/16 in |
| Paper pocket, clear width × length | 4 1/8 × 6 1/8 in | 4 1/8 × 6 1/8 in |
| Wall and bottom stock | 1/4 × 1/4 in | Same stock |
| Lid stock | 1/8 in | Same stock |
<!-- /measurements:overview -->

The grooves leave ⅛ inch behind them and slightly more than ¼ inch above them.
They are feasible in sound Baltic birch; check a sample for voids, veneer
breakout, lid fit, and damage after repeated sliding before machining the walls.
A wider supported blank or a carrier jig keeps the router stable. The rear
ends of the grooves stop before the corner joinery; do not rout through all
four corners. The front end is deliberately lower to let the lid enter.

The hardwood render changes the wall material only. A plywood lid remains
the default to limit seasonal changes across its width. Hardwood does not
justify reducing the remaining wall thickness or the upper lip. Thin finished
hardwood stock is an additional sourcing/thicknessing task; the shop has no
thickness planer listed.

![Hardwood-wall alternative](renders/finger_open_hardwood.png)

## Corners

![Finger-joint detail](renders/finger_detail.png)

The finger pitch is ¼ inch. Side walls retain the lowest finger; end walls
have its complementary socket. Reference all machining from the bottom edge,
including the lower front: its height is three pitches, while the back has
a final partial finger of 3/16 inch. Do not center the pattern separately
on each board. Joint depth follows actual stock thickness, not finger width.

### Simple option: plain butt joints

![Butt-joint version](renders/butt_open.png)

![Butt-joint corner](renders/butt_detail.png)

The long sides run full length; the ends fit between them. This exposes one
full wall thickness of plywood edge at each end of the front and back.
No corner recesses or indexing jig are required. The groove, lid, compartments,
and overall dimensions match the finger-joint version, but the end blanks are shorter:
use `exports/butt_cutlist.md`. The applied bottom helps hold the assembly square;
plain corners have less glue area and no locating shoulder, so use a square
assembly fixture and test a representative glued scrap corner before choosing
this construction for travel. No corner pins or hidden reinforcement are shown.

## Build sequence

The illustrations use the simple butt-joint walls. The finger-joint version
follows the same assembly order after its corners are machined. Exploded views
show where parts belong; they do not show clamps or an operating router setup.

### 1. Cut the blanks

<!-- measurements:cutlist -->
#### Butt joints with routed grooves: blank sizes

| Part | Qty | Length × height/width × thickness |
|---|---|---|
| Bottom | 1 | 8 1/2 × 4 5/8 × 1/4 in |
| Long sides | 2 | 8 1/2 × 1 3/16 × 1/4 in |
| Front | 1 | 4 1/8 × 3/4 × 1/4 in |
| Back | 1 | 4 1/8 × 1 3/16 × 1/4 in |
| Internal dividers | 2 | 4 1/8 × 11/16 × 1/4 in |
| Pencil-riser layers | 2 | 4 1/8 × 1/2 × 1/4 in |
| Lid blank — trim to fit | 1 | 8 1/4 × 4 3/8 × 1/8 in |

The crosspiece widths assume actual 1/4 in walls. If your plywood is thinner, use the dry-fitted inside width as the gauge for the front, back and dividers.

For finger joints, the front and back are 4 5/8 in wide instead; use the finger-joint cut list for those corners.
<!-- /measurements:cutlist -->

For the bottom and two long sides, crosscut one wider blank to their shared
length, then rip off their different widths. In the butt-joint version, cut
one wide blank to the fitted distance between the side walls, then rip the
front, back and two dividers to their different heights. Allow saw kerf and
extra stock for practice grooves; the table gives finished blanks, not a
sheet-cutting layout.


![The two long grooved sides, lower front, full-height back and applied bottom](renders/butt_stage01.png)

Check the actual wall, bottom and lid stock thickness. The contents are
already sized for the 4 × 6-inch sheets and 99 mm pencil; check only if your
items differ from that design.
Update the model and regenerate the cut list. The pictured scorecard is
a layout placeholder, not the personalized printable score sheet.
Make a scrap corner and a separate grooved-wall/lid sample first. If using
finger joints, follow [the optional table and jig guide](ROUTER_TABLE_GUIDE.md).
Cut lid/bottom panels and long wall strips from a larger supported blank
with the track saw. Workholding must keep both the rail and the retained
stock stable throughout each cut. Crosscut narrow strips using a fine
handsaw and shooting board; do not rely on the mitre saw whose guard is
still flagged for service in the shop inventory.
### 2. Cut the corners and lid grooves

<!-- measurements:grooves -->
| Setting | Inches | Reference |
|---|---|---|
| Groove lower edge | 3/4 in | Up from each side wall’s bottom edge |
| Groove depth | 1/8 in | Into the inside face, not through the wall |
| Model groove width | 0.1407 in | Fit to the actual finished lid |
| Model thickness clearance, total | 0.0157 in | Above and below the lid combined |
| Upper lip | 0.2968 in | From groove’s upper edge to wall’s top |
| Wood behind groove | 1/8 in | Remaining wall thickness |
| Rear end of groove | 8 1/4 in | From front end of long wall |
| Uncut rear length | 1/4 in | Rear joint area |
<!-- /measurements:grooves -->

Lay each long side flat, inside face up. Reference the **bottom edge of the
wall itself**, not the underside of the applied box bottom. The top edge of
the short front piece is a physical gauge for the groove's lower edge. Use
the same supported fixture, fence setting and rear travel stop for both sides.
The stop must account for the cutter radius; verify the actual end of the cut
on scrap. The current model leaves the last wall-thickness at the rear uncut.

A nominal ⅛-inch bit is a starting point, not a required final groove width.
Test the finished lid in a scrap groove and widen only as needed for smooth
travel. The model's slot clearance in the table is a design allowance, not a cutter
you need to buy.

![Enlarged cross-section of the wall groove and plywood lid](renders/guide_groove_section.svg)

Machine corner joints before the delicate grooves, retaining bottom/inside
reference marks. Dry-assemble all four walls and check both diagonals.
Cut lid grooves in a supported fixture, stopping before the rear joinery.
For a handheld router, use a clamped carrier with equal-thickness packing
supporting the base, positive guide and travel stops; keep the small wall
mechanically secured. The groove is shallow; take controlled passes using
the bit maker's limits. Fit the slot to a finished lid sample, not its
nominal label. A ⅛-inch cutter needs an offset second pass if extra slot
width is required. The ¼-inch finger-joint bit is too wide for this slot.
In strip mode, omit the grooves. Glue the lower ledges and upper retaining
strips against a removable lid-thickness spacer plus clearance shims.
Protect the spacer against glue. Notch the divider shoulders to clear the
lower ledges, as shown in the model.
### 3. Dry-fit and glue the wall frame square

![Four walls assembled without the bottom or internal dividers](renders/butt_stage02.png)

The short front is at the lid-entry end. Keep the two grooves facing inward
and aligned. Dry-fit on a flat surface and compare both diagonals. Use square
assembly blocks and appropriate clamping for glue-up; these are omitted from
the illustration. Keep glue out of the tracks.

### 4. Attach the applied bottom

![The wall frame attached to the full-size plywood bottom](renders/butt_stage03.png)

Glue the bottom to all four walls with even contact around the perimeter.
The applied plywood bottom is intentional: a second groove near the bottom
would remove more wood from these thin walls. Let the assembly stabilize
before fitting the internal pieces.

### 5. Add the dividers and raised pencil floor

<!-- measurements:layout -->
| Measurement | Inches | Meaning |
|---|---|---|
| Paper bay | 6 1/8 in | Clear space |
| Paper-side divider, near face | 6 1/8 in | Position from front inside face |
| Pencil bay | 1/2 in | Clear space between dividers |
| Dice-side divider, near face | 6 7/8 in | Position from front inside face |
| Dice bay | 7/8 in | Clear space |
| Each divider height | 11/16 in | Above the top of the applied bottom |
| Pencil floor height | 1/2 in | Two layers above the box floor |
<!-- /measurements:layout -->

![Compartment locations measured from the front inside face, in inches](renders/guide_compartment_layout.svg)

Measure the divider positions from the **inside face of the front wall**.
The position is to the divider face nearest the front, not its centreline.
Alternatively, fit the parts using spacer blocks for the clear bays. Dry-fit
the back bay as well and check the whole layout before gluing.

![Exploded internal dividers and laminated pencil riser above their final positions](renders/butt_stage04.png)

Cut the dividers and the semicircular paper finger scoop. Laminate the two
¼-inch pencil-riser pieces in the pencil compartment: the tiny pencil needs
to sit high enough to grasp through the scoop, rather than disappear below
the divider. The divider nearest the paper has the scoop; the dice divider
stays full height. The two narrow riser layers sit between the dividers.
Ease the lid's back corners to clear the round-ended stopped grooves.

### 6. Fit the sliding lid, then finish

<!-- measurements:lid -->
| Lid-fit check | Inches | How to use it |
|---|---|---|
| Lid blank, length × width × thickness | 8 1/4 × 4 3/8 × 1/8 in | Trim edges until it slides freely; blank is not final fit |
| Model fitted lid length | 8.2421 in | Reference only; fit to your assembled box |
| Model fitted lid width | 4.3593 in | Reference only; fit to your grooves |
| Model side clearance, each edge | 0.0079 in | Between lid edge and groove bottom |
| Lid engagement in each groove | 0.1171 in | Overlap supporting the lid |
| Lid underside above box floor | 0.7579 in | Check over pencil and dice |
| Pin centre from either side | 2 5/16 in | Centre of front wall |
| Pin centre back from front outside face | 1/8 in | Centre of front wall thickness |
<!-- /measurements:lid -->

The contents already match the design: a 4 × 6-inch scorepad, the 99 mm mini
pencil and five 15 mm dice; ordinary 16 mm dice also fit the nominal box.
Check the lid fit rather than remeasuring every item. Apply thin coats of your
water-based polyurethane, keep all glue faces bare, and test the finished
sliding surfaces before finishing the actual lid. Let the finish cure with
the lid removed before putting in the paper.

![Lid partly inserted through the lower front and into the side grooves](renders/butt_stage05.png)

Fit the lid gradually, soften exposed edges lightly, and finish. Do not
round away finger-joint faces or the thin groove backing. Keep heavy finish
buildup out of the tracks; use a finished scrap to establish running fit.
For travel retention, drill a 3 mm vertical pin hole through the closed lid
and 12 mm into the center of the ¼-inch front wall, glue a 3 mm × 2 mm
neodymium magnet at the bottom of the blind hole, and fit a headed 3 mm steel
drop pin. The pin blocks the lid in shear while the magnet holds it seated
upside-down, and its low head stays recessed below the ¼-inch side rim.

![Completed box with the mini pencil, five dice and scorepad](renders/butt_top.png)

## Model and renders

Open `yahtzee_box.scad` in OpenSCAD. The controls are `joinery`, `track`,
`mode`, and `SHOW_CONTENTS`; dimensions are near the top. Source dimensions
are inches and output meshes are millimetres, matching the rest of this repo.

```sh
python3 projects/travel-yahtzee/build.py
python3 projects/travel-yahtzee/build.py --render
python3 projects/travel-yahtzee/build.py --only butt --render
python3 projects/travel-yahtzee/verify.py
blender -b -P projects/travel-yahtzee/render_guides.py -- --samples 48
python3 projects/travel-yahtzee/illustrate_guides.py
python3 projects/travel-yahtzee/build_guides.py
```

The inch measurement tables regenerate directly from OpenSCAD when
`build_guides.py` runs; edit the model rather than the marked measurement
blocks. `illustrate_guides.py` uses the same live dimensions for its diagrams.

The build exports individual OpenSCAD meshes, blank-size cut lists, and a
manifest. Blender imports those meshes rather than reconstructing the box.
The saved `yahtzee_box.blend` opens on the preferred open-box scene. Render-only
paper printing and material grain are illustrative, with no invented inside jokes.

`exports/finger_cutlist.md`, `exports/butt_cutlist.md`, and
`exports/finger_strips_cutlist.md` are generated; change the model and regenerate
rather than editing them. They give blank sizes before machining and do not
include saw kerf or cutting allowances.

## References

- [Mastercraft 054-6821-2 manual](https://apps.mecanair.net/mecanair/st/gesfic4b.asp?cuser=&id1=&kscannerdoc=554806)
- [Small-part routing and support fixtures](https://www.woodcraft.com/blogs/shop-knowledge-guides/routing-small-parts)
- [Fine Woodworking: thin-part sliding-lid box](https://www.finewoodworking.com/project-guides/boxes/sleek-box-with-a-sliding-lid)
- [Zebra TS-3 dimensions](https://www.bundoki.com/?pid=59534519): reference envelope, not a claim of exact product geometry.
