// Wooden kitchen tongs. Dimensions in inches; exports in millimetres.
// Confirmed arm dimensions; spacer length and tip profile remain adjustable estimates.
// Arm grain runs along X. The four joined-handle end edges are rounded after glue-up.
UNIT = 25.4;
mode = "assembled"; // assembled | exploded | parts | arm | spacer | profile | metadata

LENGTH = 10;
ARM_WIDTH = 1;
ARM_THICKNESS = 2.75 / 25.4;
TAPER_LENGTH = 2.25;
TIP_WIDTH = 0.1875;
SPACER_LENGTH = 1.5;
SPACER_THICKNESS = 0.75;
HANDLE_ROUNDOVER = 0.125;

PROFILE = [[0,0], [LENGTH,0], [LENGTH,TIP_WIDTH],
           [LENGTH-TAPER_LENGTH,ARM_WIDTH], [0,ARM_WIDTH]];
SPACER = [[0,-SPACER_THICKNESS/2], [SPACER_LENGTH,-SPACER_THICKNESS/2],
          [SPACER_LENGTH,SPACER_THICKNESS/2], [0,SPACER_THICKNESS/2]];

assert(LENGTH > SPACER_LENGTH && SPACER_LENGTH > 0);
assert(TAPER_LENGTH > 0 && TAPER_LENGTH < LENGTH - SPACER_LENGTH);
assert(ARM_WIDTH > TIP_WIDTH && TIP_WIDTH > 0 && ARM_THICKNESS > 0);
assert(SPACER_THICKNESS > 0);
assert(HANDLE_ROUNDOVER >= 0 && HANDLE_ROUNDOVER < min(ARM_WIDTH,SPACER_THICKNESS)/2);

module arm_blank() {
    translate([0,ARM_THICKNESS,0]) rotate([90,0,0])
        linear_extrude(height=ARM_THICKNESS) polygon(PROFILE);
}

// Round only the two corners at the heel of this outline. The long edges and
// gripping tips are left alone. Intersect XY and XZ envelopes to round the four
// edges around the joined end face, across the glue lines.
module heel_outline(breadth) {
    r=HANDLE_ROUNDOVER;
    if (r == 0) square([LENGTH+1,breadth]);
    else union() {
        translate([r,0]) square([LENGTH+1,breadth]);
        translate([0,r]) square([r,breadth-2*r]);
        for (y=[r,breadth-r]) translate([r,y]) circle(r=r,$fn=64);
    }
}

module handle_envelope() {
    breadth=SPACER_THICKNESS+2*ARM_THICKNESS;
    intersection() {
        linear_extrude(height=ARM_WIDTH)
            translate([0,-breadth/2]) heel_outline(breadth);
        translate([0,breadth/2,0]) rotate([90,0,0])
            linear_extrude(height=breadth) heel_outline(ARM_WIDTH);
    }
}

module right_arm() {
    intersection() {
        translate([0,SPACER_THICKNESS/2,0]) arm_blank();
        handle_envelope();
    }
}

module spacer() {
    intersection() {
        linear_extrude(height=ARM_WIDTH) polygon(SPACER);
        handle_envelope();
    }
}

module assembly(explode=0) {
    color("#dfc7a1")
        translate([0,-explode,0]) mirror([0,1,0]) right_arm();
    color("#dfc7a1")
        translate([0,explode,0]) right_arm();
    color("#bfd7dc") spacer();
}

if (mode == "metadata") {
    // Python's literal reader accepts this numeric/list-only OpenSCAD export.
    echo([LENGTH,ARM_WIDTH,ARM_THICKNESS,TAPER_LENGTH,TIP_WIDTH,
          SPACER_LENGTH,SPACER_THICKNESS,HANDLE_ROUNDOVER,PROFILE,SPACER]);
} else scale(UNIT) {
    if (mode == "profile") polygon(PROFILE);
    else if (mode == "arm") right_arm();
    else if (mode == "spacer") spacer();
    else if (mode == "assembled") assembly();
    else if (mode == "exploded") assembly(0.6);
    else if (mode == "parts") {
        right_arm();
        translate([0,0.5,0]) right_arm();
        translate([0,1.25,0]) spacer();
    } else assert(false, str("Unknown mode: ", mode));
}
