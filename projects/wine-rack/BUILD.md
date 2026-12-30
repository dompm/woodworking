# Build guide

**Tools:** Makita SP6000 track saw (55" rail), plunge router (1/2" straight bit + 3/4" bronze guide bushing + adjustable two-fence jig), No. 4 smoothing plane, clamps + cauls.
**Stock:** 2 × 7 ft (84") boards of 4/4 surfaced walnut (~9-1/2" wide ripped to **9"**; 151-3/8" net parts out of 168" — zero spare for a miscut shelf), plus **4 × `1-1/2" × 1-1/2" × 12"` kiln-dried walnut turning blanks** (or ~1.5–2 bd ft of `6/4` S2S walnut) for the shop-made legs.
**Hardware:** 4 × compact **`48–50 mm` (`~2"`) matte-black angled leg plates (`10°–12°`)** + matching `5/16"-18` (or `M8`) hanger bolts, 16 × `#8 × 3/4"` wood screws (swap if kit screws are longer), long-open-time glue (Titebond Extend or liquid hide), 120/180/220 grit, hardwax oil or wiping varnish.

See [guide.html](guide.html) for inline diagrams and [CUTLIST.md](CUTLIST.md) for full part notes. If your finished board width differs from `9"`, update `DEPTH` in `lib/casework.scad` (`LAP_STOP = DEPTH / 2 + 1/4"`).

---

## 1. Rough-crosscut, then rip to 9" width

Check usable defect-free length inside any end checks on both 7 ft boards first. **Rough-crosscut into ~20–30" blanks first** so every rip fits comfortably under the 55" rail with full lead-in/out, and keep horizontals grouped in 2- and 3-shelf blanks so you aren't ripping tiny 9-1/4" squares. Each blank carries +1/2"–1" oversize for squaring ends in Step 2, leaving all leftover contiguous at the far end.

Hook your tape at the clean left end (`0"`) and make 3 rough crosscuts per board (~1/8" kerf):

- **Board 1 (84"):** cut at **`29-3/4"`** (Stile 1 → 29-1/4"), **`59-5/8"`** (Stile 2 → 29-1/4"), **`79-1/4"`** (2 horizontals → 2 × 9-1/4"); leaves **`~4-3/4"`** spare.
- **Board 2 (84"):** cut at **`28-5/8"`** (Divider → 28-1/8"), **`52-1/4"`** (`23-1/2"` middle blank: `9-3/4"` + `~4"` junk/defect zone + `9-3/4"` → 2 × 9-1/4"), **`81-3/8"`** (3 horizontals → 3 × 9-1/4"); leaves **`~2-5/8"`** spare at the far right end.
*(If Board 1 has deeper end checks, swap one stile with the divider for balanced ~7-1/2" margins.)*

**Track-saw rules for every cut:** good face **UP**, 2 mm scoring pass before full depth, flat sacrificial backer underneath, and **caliper-matched 4/4 pine supports** beside the walnut (shim with tape/paper or plane flush so the rail cannot lift or rock).

Straight-line one edge of each blank, then rip every blank to **9"** using **two identical spacer sticks** cut to `(9" − rail width)` between the reference edge and the back of the rail. Verify matching width with calipers and **save the long edge rip offcuts** for dado test-fits.

---

## 2. Crosscut to length

Crosscut on the track saw against a fixed perpendicular fence and clamped stop block (or a tuned sliding mitre saw). Before cutting walnut: run a **flip-and-butt 90° test** on a 9"-wide pine scrap, and **chamfer the stop block's bottom inside corner** so sawdust cannot pack in and creep lengths.

| Part | Qty | Size (in) |
|---|---|---|
| A — stiles | 2 | 3/4 × 9 × **29-1/4** |
| B — horizontals (2 end rails + 5 shelves) | 7 | 3/4 × 9 × **9-1/4** |
| C — divider | 1 | 3/4 × 9 × **28-1/8** |

Cut all seven B horizontals at one stop setting. Label each part on an inside face and mark its **FRONT** edge.

---

## 3. Dial in the bushing jig & test cuts

Caliper your walnut's actual thickness (often `0.72"`–`0.74"`). Fit the **1/2" straight bit (1/2" shank)** and **3/4" OD bronze guide bushing** in the plunge router (full RPM, ~25,000). Sandwich a walnut edge rip offcut + calibrated 1/4" aluminium shim (`gap = actual stock + 1/4"`; add tape layers to 6 mm bar stock as needed) between the MDF rails and lock the knobs over fender washers.

1. **Pine/MDF scrap first:** check jig squareness and dial in fit using a walnut edge rip offcut.
2. **Walnut end offcuts last:** cut one `1/4"` dado and one test lap crossing stopped at **`4-3/4"`** on both halves. Confirm firm hand-pressure fit (no mallet — walnut splits where pine crushes) and flush front/back edges, then leave the jig width locked.

---

## 4. Rout the stiles & end rails

- **Stiles (A ×2) — `1/4"` deep in two light passes.** Gang both stiles side by side, inner faces up, bottom ends flush against a common stop. Clamp same-thickness scrap flush against both ends when routing the `0` and `28-1/2"` rabbets so the router cannot tip or tear out.
  - Lower edge positions from bottom end: **`0` (rabbet), `4-3/4`, `9-1/2`, `14-1/4`, `19`, `23-3/4`, `28-1/2` (rabbet)**.
- **End rails (2 of the B blanks) — drop depth to `3/16"`.** Rout one centred through-housing (**`4-1/4"` to `5"`** from either end) on the **top** face of the bottom rail and the **bottom** face of the top rail. **Leave the rail ends plain and square** — only the stiles are rabbeted.

---

## 5. Rout the ten lap slots

Same jig width, routed through in **3–4 stepped passes** (`~3/16"` per pass) over a flat sacrificial backer. Set the rail stop block to **`4-3/4"`** (`DEPTH / 2 + 1/4"` bit radius) on **both** shelves and divider so the straight slot walls reach the `4-1/2"` midpoint cleanly without chiseling — the extra `1/4"` pocket stays completely hidden inside the crossing core.

| Part | Enter from | Position (lower / nearer edge) |
|---|---|---|
| 5 shelves | **BACK** | `4-1/4"` to `5"` from either end (one fixed stop) |
| 1 divider | **FRONT** | Transfer directly from a routed stile (nominal: `4-3/16`, `8-15/16`, `13-11/16`, `18-7/16`, `23-3/16`) |

**Transfer divider marks directly:** dry-fit the bottom rail into one stile, seat the divider in its `3/16"` housing, and knife-mark all five shelf lower edges off the stile dadoes.

---

## 6. Dry fit & pre-sand interior

Slide the divider horizontally forward from the back into the five shelves (it cannot drop in from above), verify 4" square openings, then dry-fit the full carcass and check both front diagonals.

Disassemble and **pre-sand all inside cell faces `120 → 180 → 220`** (wear a respirator for walnut) and lightly ease inside front edges (No. 4 plane, 45° chamfer bit, or 220 grit). Keep all dado, rabbet, and lap glue faces crisp and bare.

---

## 7. Glue up in two stages

Use **Titebond Extend or liquid hide glue**.

- **Stage 1 (egg crate):** lightly glue the 10 lap cheek walls, slide together, and register front edges **face-down on a flat bench** (the `4-3/4"` over-cut slots have no flat bottom butt stop). Slip the **unglued stiles** onto the shelf ends (tape or wax paper in the dadoes) while it cures so the grid stays twist-free at exact stile pitch.
- **Stage 2 (carcass):** apply thin glue inside all 14 stile housings **and both `3/16"` end-rail divider housings**, seat the end rails and cured egg crate into one stile, lower the second stile on top, clamp across all seven housings with cauls, check diagonals, wipe squeeze-out immediately, and cure overnight.

---

## 8. Make the four tapered walnut legs

Start with four **`1-1/2" × 1-1/2" × 12"` kiln-dried walnut turning blanks** (or `6/4` S2S walnut ripped square). Clean up the four faces square to **`1-5/16"`** with your Stanley No. 4 plane and crosscut to **`10-3/4"`** (extra `3/4"` at the foot for final floor trimming). Leave the top end dead square at **90°** — do not bevel the top; the angled plate supplies the splay.

1. **Drill the hanger-bolt holes FIRST while square:** mark the center of each 90° top end, drill a plumb pilot hole (`~1/4"` in walnut for a `5/16"` / `M8` bolt), and drive the wood-screw end of the hanger bolt in using two jammed nuts on the machine-thread end (leave `~3/8"`–`1/2"` of machine thread exposed). Set aside the spare insert nuts bundled in generic kits.
2. **Mark all four legs identically:** lock your combination square at **`9/32"`**, mark the centered **`3/4"`** foot square on all four bottoms, and rule sharp pencil lines up to the top corners on all 16 faces.
3. **Hand-plane all four faces with your Stanley No. 4** *(never rip `10"` sticks lengthwise on a mitre saw)*. Use progressive strokes — bottom 3", then 6", then 8", then full 10" — stopping as the shaving splits your pencil line on both edges. Check flatness with your square blade and match all four feet with calipers.
4. **Octagonal (recommended) or chamfered square:** for a light, nearly round mid-century profile, mark **`3/8"`** in from each edge at the top and **`7/32"`** at the foot on all four faces, then plane the four corners flat down to those lines *(optional: 5 minutes with shoe-shine strips of 120 → 220 sandpaper rounds the octagon completely)*. For crisp chamfered square legs instead, just break the four corners lightly (`~1/16"`–`3/32"`).

---

## 9. Mount base & finish

- **Mount the `48–50 mm` (`~2"`) matte-black angled plates directly to the `3/4"` bottom rail (no interior cleats):** thread a hanger bolt halfway into a plate, hold it under a corner, and rotate it (usually **45°** in plan) until the bolt leans straight toward the nearest corner. Keep every mounting screw past the `1/2"` stile end-grain strip onto the bottom rail's face grain.
- **Check screw length before driving:** measure the kit's included screws against the `3/4"` bottom rail and swap to **`#8 × 3/4"`** wood screws if the kit includes longer ones so tips stop `~1/8"` shy of the cell floor. Pre-drill and drive snug without over-torquing.
- Spin on the legs, stand the rack on a flat floor, and trim the feet **flat and parallel to the floor** (`~10°–12°` on the mitre saw clamped to the fence, or with a hand plane) so all four sit rock-solid.
- Flush any slightly proud stile ends with the No. 4 smoothing plane, sand exterior faces `120 → 180 → 220`, ease remaining outer edges, and apply 2–3 thin coats of hardwax oil or wiping varnish.
