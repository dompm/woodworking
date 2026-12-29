# Build guide

**Tools:** Makita SP6000 track saw (55" rail), plunge router (1/2" straight bit + 3/4" bronze guide bushing + adjustable two-fence jig), No. 4 smoothing plane, clamps + cauls.
**Stock:** 2 × 7 ft (84") boards of 4/4 surfaced walnut (~9-1/2" wide ripped to **9"**; 151-3/8" net parts out of 168" — zero spare for a miscut shelf).
**Hardware:** 4 × 10" tapered legs + 8° angled plates + hanger bolts, 16 × `#8 × 3/4"` wood screws, long-open-time glue (Titebond Extend or liquid hide), 120/180/220 grit, hardwax oil or wiping varnish.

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

## 8. Base & finish

- **Mount the 8° plates straight to the `3/4"` bottom rail (no interior cleats):** inset **`1/2"` from left/right side edges** (`3/8"`–`1/2"` front/back) so the plate stays cleanly on the bottom rail's face grain, clear of the `1/2"` stile end grain. Orient so each leg leans toward the nearest corner (check whether your plates mount square or rotated 45°).
- **Fasten with `#8 × 3/4"` wood screws:** verify protrusion through your actual plate first so tips stop ~`1/8"` shy of the cell floor, pre-drill, and drive snug without over-torquing.
- Screw in the legs; if the rack rocks on a flat floor, trim or sand the long foot **flat and parallel to the floor**.
- Flush any slightly proud stile ends with the No. 4 smoothing plane, sand exterior faces `120 → 180 → 220`, ease remaining outer edges, and apply 2–3 thin coats of hardwax oil or wiping varnish.
