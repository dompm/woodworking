# Build guide

Tools assumed: **Makita SP6000 track saw (55" rail), plunge router (1/2" straight bit + 3/4" guide bushing), smoothing plane, hand tools.** A tuned sliding mitre saw with a stop block is an optional alternative for crosscuts.

There is an [illustrated version of this guide](guide.html) with the jig drawings
and part layouts inline — easier to follow at the bench.

Read [CUTLIST.md](CUTLIST.md) alongside this — it has every dimension. This
document is the order to do things in and the technique for each step.

Numbers below assume `DEPTH = 9"` (ripped from ~9-1/2" surfaced walnut boards)
and **2 × 7 ft (84") boards**. If your boards finish narrower, set `DEPTH` in
`lib/casework.scad` to match; the lap midpoint is `DEPTH / 2` and the router
stop depth with a `1/2"` bit is `DEPTH / 2 + 1/4"`.

---

## Step 0 — Decisions to lock before you cut anything

Two things drive everything else, so confirm both first.

**The legs.** Buy them before you cut wood. You want 10" tapered legs with brass
ferrules and **8° angled mounting plates** plus hanger bolts. Check that the
plates are angled — many sellers ship flat 0° plates by default. A 10" leg gives
39-1/2" overall. If you end up with 12" legs, the piece is 41-1/2" and that's
fine; just set `LEG_LENGTH` in the model so the drawings match what you built.

**Usable board length and width.** Net part lengths total **151-3/8"** (`12' 7-3/8"`),
which fits onto **2 × 7 ft (168") boards** with ~16-5/8" combined margin — not
enough to replace a single `9-1/4"` shelf. Check defect-free length inside any
end checks on both boards before making the first cut.

**Materials and hardware**

| | |
|---|---|
| 4/4 walnut (or cherry), surfaced to ~3/4", ~9-1/2" wide | **2 × 7 ft boards** minimum (tight — zero spare for a miscut part); 16–18 linear ft if buying fresh with extra margin |
| 10" tapered legs + 8° angled plates + hangar bolts | 4 sets |
| Brass ferrules | 4, if not included with the legs |
| #8 × 3/4" wood screws | 16 (verify actual protrusion through your plates so tips stop ~1/8" shy of the bottom cell floor) |
| Wood glue with long open time | Titebond Extend or liquid hide glue |
| Clamps | 6–8 spanning ≥13" (e.g., 2 × 24" F-clamps, 2 × 12" F-clamps, 4 × 24" quick-release clamps) + cauls |
| Sacrificial backer + pine 4/4 rail supports | Rigid foam or MDF sheet + pine offcuts caliper-matched to walnut thickness |
| Sandpaper & finish | 120, 180, 220 grit; hardwax oil or wiping varnish |

**Safety.** Wear a respirator when cutting and sanding — walnut dust is a
genuine sensitiser, and you can develop a reaction after months of being fine.
Run the plunge router at full RPM (~25,000) with a steady feed; route
left-to-right when the bit is between you and a fence.

---

## Step 1 — Bring every board to one width (9")

This is the single most important step and it is easy to underrate.

Every part in this design uses the **full width of the board**, and those two
edges become the exposed front and back edges of the case — as well as the datum
the lap slots measure from. All parts must finish at the exact same width, with
square edges.

1. **Rough-crosscut into blanks under ~36" first.** That keeps every rip well
   inside the 55" track with full lead-in and lead-out. Trim only the minimum off
   one end first and keep rough allowances tight (`+1/4"` to `+1/2"`) so all
   leftover stays in one contiguous test offcut at the far end of each board:
   - **Board 1 (84"):** two ~29-3/4" stile blanks + one ~19-1/2" two-horizontal
     blank (~4–5" spare at the far end).
   - **Board 2 (84"):** one ~28-5/8" divider blank + one ~19-1/2" two-horizontal
     blank + one ~29" three-horizontal blank (~6–7" spare at the far end).
   *(If Board 1 has heavy end checks, swap one stile with the divider for balanced
   ~7-1/2" margins on both boards.)*
2. **Match your rail supports to the walnut.** Caliper your pine 4/4 support
   offcuts against the walnut. Even a `0.02"`–`0.03"` height difference either
   lifts the splinter strip off the walnut (tearout and a slight bevel) or lets
   the rail rock. Shim the thinner piece with tape/paper or hit the pine with a
   couple passes of your No. 4 smoothing plane so they sit dead flush over your
   flat sacrificial backer.
3. **Straight-line one edge of each blank** with the track saw, taking the
   smallest clean skim. Put the **good face UP** (the splinter strip protects
   the top face) and use the SP6000's **2 mm scoring pass** first before
   plunging full depth.
4. **Rip every blank to 9" off that straightened edge.** With no table saw
   fence, cut **two identical spacer sticks to `(9" − rail width)`** and butt
   them between the straightened reference edge and the back edge of the track
   at both ends of every blank. Same two sticks on every blank — never a tape
   measure.
5. **Save the long edge rip offcuts.** They have the exact same milled thickness
   as your boards and let you dial in the dado jig without burning your short
   end offcuts.
6. Check the finished blanks against each other with calipers. They must match.
   If one blank comes out 1/64" narrow, that shelf sits proud or shy at the
   front of the case permanently.

---

## Step 2 — Cut the parts to length

Crosscut on the **track saw** over a flat sacrificial cutting station with a
fixed perpendicular fence and a **clamped stop block** (or a tuned sliding mitre
saw with a stop block). Never measure the seven horizontals individually.

- **Support the 55" rail level** with caliper-matched pine 4/4 offcuts on both
  sides of the 9"-wide walnut board so the rail cannot tip or lift.
- **Check 90° on pine first.** Crosscut a 9"-wide pine scrap, flip one half over,
  and butt the cut edges together — any error doubles. Half a degree off across
  9" puts the end `0.08"` out of square and makes the case lean.
- **Relieve the stop block's bottom inside corner** with a small chamfer so
  sawdust cannot pack in and make later cuts creep longer.
- **Good face up, 2 mm scoring pass first**, then full depth.

| Part | Qty | Length |
|---|---|---|
| A — stiles | 2 | 29-1/4" |
| B — horizontals (2 end rails + 5 shelves) | 7 | 9-1/4" |
| C — divider | 1 | 28-1/8" |

The seven B parts set the case width. One stop setting, seven cuts.

### 2 × 7 ft (84") cutting layouts

- **Layout A (matched stiles — preferred if Board 1 ends are clean):**
  - Board 1: 2 stiles (`58-1/2"`) + 2 horizontals (`18-1/2"`) = `77"` net (~`6-1/2"` left for kerfs + end trims + ~`5-1/2"` test offcut).
  - Board 2: 1 divider (`28-1/8"`) + 5 horizontals (`46-1/4"`) = `74-3/8"` net (~`8-3/4"` left for kerfs + end trims + ~`7-7/8"` test offcut).
- **Layout B (balanced ends — use if Board 1 has deeper end checks):**
  - Board 1: 1 stile + 1 divider + 2 horizontals = `75-7/8"` net (~`7-1/2"` left).
  - Board 2: 1 stile + 5 horizontals = `75-1/2"` net (~`7-3/4"` left).

Label every part in pencil on a face that will be inside the case. Mark which
edge is the **FRONT** on each one — it matters for the lap slots in Step 8.

---

## Step 3 — Measure your actual stock thickness

Put calipers on your "3/4 inch" walnut boards. They will read something like
`0.72"` or `0.74"`. **Write that number down.** Every housing and lap slot has
to match your actual thickness, not the nominal `3/4"`.

---

## Step 4 — Set up the adjustable bushing dado jig

All 26 router cuts — 14 stile housings, 2 end-rail divider housings, and 10
through lap slots — use one bit (**1/2" straight, 1/2" shank**) and one
two-fence jig.

### Option A — adjustable guide-bushing jig (recommended)

Fit the **3/4" OD bronze guide bushing** to the plunge base and ride it between
two 3/4" MDF rails fixed to a square crossbar. Unlike a top-bearing pattern bit
(which cannot step depth across 3/4" through-cuts), the bushing rides the rails
independently of plunge depth.

```
gap between rails = stock thickness + bushing OD − bit diameter
with 3/4" bushing & 1/2" bit:  gap = stock thickness + 1/4"
```

**Setting the gap:** sandwich one of your **walnut edge rip offcuts** (exact
board thickness) plus your calibrated `1/4"` aluminium flat-bar shim between the
two MDF rails, tighten the star knobs over fender washers, and pull the stack
out. Note that 6 mm bar stock runs `~0.014"` under `1/4"` (cuts tight) —
laminate paper or masking tape (`~0.004"`/layer) onto the bar until a test cut
fits, then leave the tape stack on the bar permanently.

### Option B — base-riding two-fence U-jig

If using the base-riding U-jig instead, `gap = width + base Ø − bit Ø` (`~6-1/4"`
with a 6" base and 1/2" bit). **Mark the router base and keep the mark facing
the same direction on every pass** so any base-to-collet eccentricity stays
constant and gets absorbed by your test cut.

**You are not trying to hit `0.750"`.** You are matching your own stock. The
target is a feel — slides in with firm hand pressure, no mallet.

**For the lap slots (Step 8):** clamp a stop block across the jig rails to halt
the bushing at exact depth, over a flat sacrificial backer.

---

## Step 5 — Dial the jig on scrap, then test in walnut

With 2 × 7 ft boards you do not have two feet of spare walnut, so split the
tests into two stages:

1. **Pine / MDF scrap first:** check that the jig crossbar cuts dead square and
   dial in the shim thickness until one of your **walnut edge rip offcuts**
   slides smoothly into the routed dado.
2. **Walnut end offcuts last:** pine crushes and lies about fit, whereas walnut
   will split a stile if a housing is too tight. Using your walnut end offcuts,
   cut:
   - **One `1/4"`-deep dado** — confirm a walnut piece slides in with firm hand
     pressure and no mallet.
   - **One lap crossing** — two short pieces, each stopped at **`4-3/4"`**
     (`DEPTH / 2 + 1/4"` bit radius). Confirm they slide together by hand and
     sit dead flush front and back with no chiseling.

Once the walnut tests fit cleanly, lock the jig knobs and do not touch the width
setting for the rest of the build.

---

## Step 6 — The seven housings in each stile

Positions, measured from the **bottom end** of the stile to the **lower edge**
of each housing:

```
0        <- runs off the end: this is a rabbet
4-3/4
9-1/2
14-1/4
19
23-3/4
28-1/2   <- runs off the end: this is a rabbet
```

Each is `3/4"` wide (your actual thickness) × **1/4" deep**, running all the way
through front to back. Take the `1/4"` depth in two light passes.

**Rout both stiles at the same time.** Lay them side by side on the bench, inner
faces up, bottom ends flush against a common stop, and clamp them together. Run
each pass across both boards so the dadoes sit at identical heights by
construction rather than by measurement.

**Support the two end rabbets (`0` and `28-1/2"`).** Clamp a same-thickness
scrap flush against the end of the ganged stiles so the jig and router base
cannot tip and the exit edge cannot tear out.

---

## Step 7 — Divider housings in the two end rails

Do these right after the stiles while the jig width is unchanged — only change
the plunge depth stop from `1/4"` to **`3/16"`**.

Only the **top and bottom rails** get this cut; the five shelves do not.

- `3/4"` wide (your actual thickness) × **3/16" deep**, through front to back,
  centred **`4-1/4"` to `5"`** from either end of the `9-1/4"` piece.
- Bottom rail on its **top** face only; top rail on its **bottom** face only.
- **Leave the ends of the end rails plain and square.** Only the stiles carry
  end rabbets (`stiles_through`); do not rabbet the end rails.

---

## Step 8 — The ten lap slots

Ten through-cuts: one in each of the five shelves, five in the divider. All
`3/4"` wide (same jig setting), cut in from an edge all the way through the
thickness in **3 or 4 stepped depth passes** (`~3/16"` per pass) over a flat
sacrificial backer.

This is where the front/back marking from Step 2 matters:

| Part | Slot cut in from | Position |
|---|---|---|
| The 5 shelves | the **BACK** edge | centred, `4-1/4"` to `5"` from either end (identical — use one fixed stop on the jig) |
| The divider | the **FRONT** edge | nominal `4-3/16, 8-15/16, 13-11/16, 18-7/16, 23-3/16` from bottom end — **transfer directly from a routed stile** (see below) |

Get front/back backwards and the grid will not assemble.

**Stop at `4-3/4"` on BOTH shelves and divider (no chiseling).** A `1/2"` round
router bit leaves `1/4"`-radius corners at the end of a stopped slot. Setting
the stop block to **`DEPTH / 2 + 1/4"` (`4-3/4"` on `9"` stock)** on **both**
the shelves and the divider pushes the straight slot walls cleanly to the
`4-1/2"` midpoint so the parts close flush without chiseling 20 inside corners.
The extra `1/4"` pocket is completely sealed inside the `3/4" × 3/4"` crossing
core and invisible from every cell.

**Transfer the divider marks directly from a routed stile.** If your walnut
measures under `0.750"`, laying out the divider from the nominal table shifts
every slot by `0.750" − T_actual`. Instead, dry-fit the bottom rail into one
routed stile, seat the divider into the bottom rail's `3/16"` housing, and
knife-mark the five shelf lower edges directly off the stile dadoes.

*(A track saw or mitre saw cannot finish these stopped slots: a round blade
enters over an inch further on the top face than on the bottom, over-cutting far
past the midpoint.)*

---

## Step 9 — Dry fit twice, then pre-sand the interior

**First, just the egg crate.** Stand the five shelves up in order, line the
divider up behind them with its notches on the shelves, and **push it forward
`4-1/2"` until everything is flush.** It goes together by hand and stands square
on its own.

The slide is the only motion that works. The two sets of slots open on opposite
edges — shelves from the back, divider from the front — so they can only engage
by travelling along the depth axis. The divider **cannot** drop in from above.

Check the openings while dry. They should all be `4" × 4"`.

**Then the whole carcass.** Egg crate plus both end rails into one stile, then
the second stile on top. Measure both front diagonals; they must match. Fix any
tight spots now — once glue is on 14 housings you have minutes, not hours.

**Pre-sand the interior faces before glue-up.** Sanding inside twelve narrow
`4" × 4" × 9"` tunnels after assembly is miserable. Disassemble after the dry
fit, sand every **inside** cell face `120 → 180 → 220`, and lightly ease the
inside front edges (No. 4 smoothing plane, `45°` chamfer bit, or 220 grit). Keep
all dado, rabbet, and lap gluing faces crisp and bare.

---

## Step 10 — Glue up, in two stages

Have everything within reach before you open the bottle: long-open-time glue,
brush, clamps pre-set to opening, cauls, painter's tape/wax paper, damp rag,
tape measure for diagonals.

**Stage one — the egg crate, registered with the dry stiles.**

1. Glue the ten lap cheek walls lightly and slide the divider forward into the
   five shelves.
2. **Lay the front edges face-down on a flat bench (or against a flat caul).**
   Because the `4-3/4"` over-cut slots meet tangentially at the corners rather
   than on a flat bottom butt stop, clamping hard without a flat reference can
   push the divider slightly past flush.
3. **Slip the unglued stiles onto the shelf ends** (line the dadoes with
   painter's tape or wax paper against squeeze-out) while the egg crate cures.
   That guarantees the cured grid stays twist-free and matches the exact stile
   dado pitch.

**Stage two — the carcass.**

4. Lay one stile on the bench, inner face up.
5. Apply thin glue inside every stile housing **and both `3/16"` end-rail
   divider housings** (thin glue in housings rather than on shelf ends means
   less squeeze-out inside the cells). Seat the two end rails and cured egg
   crate.
6. Glue the second stile's seven housings and lower it onto all seven horizontal
   ends at once.
7. Clamp across the width with cauls down both stiles (your 2 × 24" F-clamps,
   2 × 12" F-clamps, and 4 × 24" quick-release clamps easily cover every
   housing). Snug, not crushing.
8. Check both diagonals and rack it square before the glue grabs.
9. Wipe squeeze-out inside the cells with a damp rag right away. Dried glue
   blocks finish and shows as pale patches.

Leave it overnight.

---

## Step 11 — The base

No interior cleats or sub-base are needed in solid walnut — cleats shrink the
bottom `4"` cells (blocking Burgundy/Champagne bottles) and are unnecessary in
hardwood.

1. Position the four 8° angled steel plates on the underside of the bottom rail,
   inset **`1/2"` from the left/right side edges** (and `3/8"`–`1/2"` from front
   and back) so each plate sits entirely on the bottom rail's face grain, clear
   of the `1/2"` stile end-grain strip and rabbet seam.
2. Orient each plate so its leg leans out toward the nearest corner (check your
   specific plate hardware — some mount square with a corner-angled boss, others
   rotate 45° in plan).
3. Verify screw protrusion through your actual plate thickness and screw head
   profile so every tip stops ~`1/8"` shy of the bottom cell floor. Drill proper
   pilot holes and fasten with **`#8 × 3/4"` wood screws** without
   over-torquing.
4. Screw in the legs and stand the rack on a flat floor. If it rocks, trim or
   sand the long foot **flat and parallel to the floor** — not square to the
   leg.

---

## Step 12 — Finish

1. Flush any slightly proud stile ends on the top/bottom with your No. 4
   smoothing plane.
2. Sand exterior faces `120 → 180 → 220` (wearing a respirator). Break every
   remaining sharp outer edge lightly with 220 grit, the smoothing plane, or a
   light `45°` chamfer pass.
3. Vacuum, wipe dust-free, and let dry.
4. Apply two or three thin coats of hardwax oil (Osmo, Rubio) or wiping varnish,
   scuffing lightly between coats. Thin coats, always.

Cherry keeps darkening for a year. That's normal and it's the good part.

---

## The six things most likely to go wrong

1. **Boards not all the same width.** Shelves sit proud or shy at the front.
   Fix in Step 1 with the same two spacer sticks on every blank.
2. **Dado width set to nominal `3/4"` instead of your actual thickness.** Sloppy
   joints throughout. Step 3 and Step 4.
3. **Stiles routed separately.** Shelves end up at slightly different heights
   left to right and the whole grid looks off. Step 6 — clamp them together.
4. **Rabbetting the end rails by mistake.** Only the stiles get end rabbets; the
   end rails keep plain square ends. Step 7.
5. **Lap slots cut from the wrong edge or stopped short of `4-3/4"`.** Shelves
   from the back, divider from the front, both stopped at `4-3/4"` (`DEPTH / 2 +
   1/4"`) so the `1/2"` bit radius clears the midpoint. Step 8.
6. **Rushing the glue-up or skipping interior pre-sanding.** Pre-sand inside
   faces first, dry fit twice, and use long-open-time glue. Steps 9 and 10.
