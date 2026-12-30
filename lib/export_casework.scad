// Export one part of the rack at a time, so the renderer can treat each board
// as its own object and give it its own grain.
//
// Drive it from the command line, and set mode="none" so including the main
// model does not also draw the whole assembly:
//
//   openscad -o out.stl -D 'mode="none"' \
//            -D 'PART="stile"' -D 'PART_I=0' lib/export_casework.scad
//
// PART is one of: stile | horiz | divider | leg | brass | steel | bottles

include <casework.scad>

PART   = "stile";
PART_I = 0;

// leg index 0..3 -> corner (sx, sy)
LEG_CORNER = [[-1, -1], [-1, 1], [1, -1], [1, 1]];

module leg_plate(sx, sy) {
    px = (sx < 0) ? MOUNT_IN : W - MOUNT_IN - MOUNT_XY;
    py = (sy < 0) ? MOUNT_IN : DEPTH - MOUNT_IN - MOUNT_XY;
    if (METAL) {
        metal_plate(sx, sy);
    } else if (PLATED) {
        if (COMPACT_PLATE) {
            cx = (sx < 0) ? LEG_CENTER_IN : W - LEG_CENTER_IN;
            cy = (sy < 0) ? LEG_CENTER_IN : DEPTH - LEG_CENTER_IN;
            translate([cx, cy, -PLATE_T_EFF/2]) rotate([0, 0, 45])
                cube([MOUNT_XY, MOUNT_XY, PLATE_T_EFF], center = true);
        } else {
            translate([px, py, -PLATE_T_EFF]) cube([MOUNT_XY, MOUNT_XY, PLATE_T_EFF]);
        }
        intersection() {
            at_leg(sx, sy) cylinder(h = 3, d = (SQUARE || OCTAG) ? 1.12 : LEG_TOP_D_EFF);
            translate([-60, -60, -60 - PLATE_T_EFF]) cube([120, 120, 60]);
        }
    } else {
        difference() {
            translate([px, py, -MOUNT_H]) cube([MOUNT_XY, MOUNT_XY, MOUNT_H]);
            at_leg(sx, sy) leg_tenon(0.03, 0.2);
        }
    }
}

scale(UNIT) {
    if      (PART == "stile")   stile(PART_I);
    else if (PART == "horiz")   horizontal(PART_I);
    else if (PART == "divider") dividers(PART_I);
    else if (PART == "leg")
        if      (OCTAG)  leg_octagonal_plated(LEG_CORNER[PART_I][0], LEG_CORNER[PART_I][1]);
        else if (SQUARE) leg_square(LEG_CORNER[PART_I][0], LEG_CORNER[PART_I][1]);
        else if (METAL)  leg_metal (LEG_CORNER[PART_I][0], LEG_CORNER[PART_I][1]);
        else             leg_wood  (LEG_CORNER[PART_I][0], LEG_CORNER[PART_I][1]);
    else if (PART == "blocks")
        for (k = [0 : 3]) leg_blocks_fitted(LEG_CORNER[k][0], LEG_CORNER[k][1]);
    else if (PART == "frame")   base_frame();
    else if (PART == "frame_x") base_frame_x();
    else if (PART == "frame_y") base_frame_y();
    else if (PART == "brass")
        for (k = [0 : 3]) leg_ferrule(LEG_CORNER[k][0], LEG_CORNER[k][1]);
    else if (PART == "steel")
        for (k = [0 : 3]) leg_plate(LEG_CORNER[k][0], LEG_CORNER[k][1]);
    else if (PART == "bottles") bottles();
}
