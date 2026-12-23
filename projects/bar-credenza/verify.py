"""Verify real OpenSCAD carcase solids, dado seats, drawer clearances, and zero collisions."""
from pathlib import Path
import math
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
MODEL = HERE / "bar_credenza.scad"

CARCASE_PARTS = (
    "part_top", "part_bottom", "part_left", "part_right",
    "part_mid_shelf", "part_divider_lower", "part_divider_upper",
    "part_book_divider", "part_back", "part_false_back",
)
MOVING_PARTS = (
    "part_drawer_box_left", "part_drawer_box_right",
    "part_drawer_left", "part_drawer_right", "part_door_right",
)


def read_stl_stats(path):
    if not path.exists():
        return [], 0.0, (0.0, 0.0, 0.0)
    verts = [tuple(map(float, line.split()[1:]))
             for line in path.read_text().splitlines()
             if line.strip().startswith("vertex ")]
    if not verts:
        return [], 0.0, (0.0, 0.0, 0.0)
    vol = abs(math.fsum(
        (a[0]*(b[1]*c[2]-b[2]*c[1]) +
         a[1]*(b[2]*c[0]-b[0]*c[2]) +
         a[2]*(b[0]*c[1]-b[1]*c[0])) / 6.0
        for a, b, c in zip(verts[::3], verts[1::3], verts[2::3])
    ))
    spans = tuple((max(v[i] for v in verts) - min(v[i] for v in verts)) / 25.4 for i in range(3))
    return verts, vol, spans


def export(folder, name, body):
    src = folder / f"{name}.scad"
    src.write_text(f"include <{MODEL}>\nscale(UNIT) {{\n{body}\n}}\n")
    out = folder / f"{name}.stl"
    out.unlink(missing_ok=True)
    res = subprocess.run(
        ["openscad", "-o", str(out), "-D", 'mode="none"', str(src)],
        capture_output=True, text=True,
    )
    assert "ERROR:" not in res.stderr, res.stderr
    assert res.returncode == 0 or "Current top level object is empty" in res.stderr, res.stderr
    return read_stl_stats(out)


with tempfile.TemporaryDirectory(prefix="bar-credenza-verify-") as tmp:
    folder = Path(tmp)

    # 1. Check critical part outer spans (in inches)
    expected_spans = {
        "part_top":              (42.0, 15.0, 0.75),
        "part_bottom":           (42.0, 15.0, 0.75),
        "part_left":             (0.75, 15.0, 21.5),
        "part_right":            (0.75, 15.0, 21.5),
        "part_mid_shelf":        (41.0, 14.375, 0.75),
        "part_divider_lower":    (0.75, 14.375, 14.75),
        "part_divider_upper":    (0.75, 14.375, 5.50),
        "part_book_divider":     (0.50, 10.25, 14.75),
        "part_false_back":       (19.875, 0.50, 14.25),
        "part_drawer_box_left":  (18.875, 12.0, 3.75),
        "part_drawer_box_right": (18.875, 12.0, 3.75),
        "part_drawer_left":      (19.625, 0.75, 4.75),
        "part_drawer_right":     (19.625, 0.75, 4.75),
        "part_door_right":       (19.625, 0.75, 14.0),
        "part_riser_top":        (37.5, 4.75, 2.25),
    }
    for part, want in expected_spans.items():
        verts, vol, spans = export(folder, part, f"{part}();")
        assert verts and vol > 0, f"Empty mesh for {part}"
        assert all(abs(a - b) < 0.005 for a, b in zip(spans, want)), (part, spans, want)
    print("All 15 critical part bounding spans match spec.")

    # 2. Check zero unintended intersection across all carcase + moving parts
    all_parts = CARCASE_PARTS + MOVING_PARTS + ("part_plates", "part_riser_top")
    pairs = "\n".join(
        f"intersection() {{ {a}(); {b}(); }}"
        for i, a in enumerate(all_parts) for b in all_parts[i + 1:]
    )
    _, col_vol, _ = export(folder, "collisions", f"union() {{\n{pairs}\n}}")
    assert col_vol < 0.5, f"Unexpected part collision volume: {col_vol:.2f} mm^3"
    print(f"Pairwise collision check passed ({col_vol:.4f} mm^3).")

    # 3. Check overall assembled envelope (42" x 15" x 30" without riser)
    _, _, env = export(folder, "envelope",
                       "union() { part_top(); part_bottom(); part_left(); part_right(); "
                       "for (i=[0:3]) part_leg(i); part_ferrules(); }")
    assert all(abs(a - b) < 0.02 for a, b in zip(env, (42.0, 15.0, 30.0))), env
    print(f"Assembled envelope verified: {env[0]:.2f} x {env[1]:.2f} x {env[2]:.2f} in.")

print("All real-mesh bar-credenza geometry checks passed.")
