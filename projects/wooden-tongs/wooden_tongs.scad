// Wooden kitchen tongs. Dimensions in inches; exports in millimetres.
// Adjustable reconstruction of the photographed build, not measured as-built CAD.
// Arm grain runs along X. Sanded edge rounding is intentionally not modeled.
UNIT = 25.4;
mode = "assembled"; // assembled | exploded | parts | profile | metadata

LENGTH = 12;
ARM_WIDTH = 0.875;
ARM_THICKNESS = 0.125;
TAPER_LENGTH = 2.25;
TIP_WIDTH = 0.1875;
SPACER_LENGTH = 1.5;
HEEL_GAP = 0.375;
SPACER_FRONT_GAP = 0.5;

ANGLE = atan((SPACER_FRONT_GAP - HEEL_GAP) / (2 * SPACER_LENGTH));
TIP_GAP = HEEL_GAP + 2 * LENGTH * sin(ANGLE);
PROFILE = [[0,0], [LENGTH,0], [LENGTH,TIP_WIDTH],
           [LENGTH-TAPER_LENGTH,ARM_WIDTH], [0,ARM_WIDTH]];
SPACER = [[0,-HEEL_GAP/2], [SPACER_LENGTH,-SPACER_FRONT_GAP/2],
          [SPACER_LENGTH,SPACER_FRONT_GAP/2], [0,HEEL_GAP/2]];

assert(LENGTH > SPACER_LENGTH && SPACER_LENGTH > 0);
assert(TAPER_LENGTH > 0 && TAPER_LENGTH < LENGTH - SPACER_LENGTH);
assert(ARM_WIDTH > TIP_WIDTH && TIP_WIDTH > 0 && ARM_THICKNESS > 0);
assert(HEEL_GAP > 0 && SPACER_FRONT_GAP >= HEEL_GAP);

module arm() {
    translate([0,ARM_THICKNESS,0]) rotate([90,0,0])
        linear_extrude(height=ARM_THICKNESS) polygon(PROFILE);
}

module spacer() { linear_extrude(height=ARM_WIDTH) polygon(SPACER); }

module assembly(explode=0) {
    color("#dfc7a1")
        translate([0,-HEEL_GAP/2-explode,0]) rotate([0,0,-ANGLE])
            translate([0,-ARM_THICKNESS,0]) arm();
    color("#dfc7a1")
        translate([0,HEEL_GAP/2+explode,0]) rotate([0,0,ANGLE]) arm();
    color("#bfd7dc") spacer();
}

if (mode == "metadata") {
    // Python's literal reader accepts this numeric/list-only OpenSCAD export.
    echo([LENGTH,ARM_WIDTH,ARM_THICKNESS,TAPER_LENGTH,TIP_WIDTH,
          SPACER_LENGTH,HEEL_GAP,SPACER_FRONT_GAP,ANGLE,TIP_GAP,PROFILE,SPACER]);
} else scale(UNIT) {
    if (mode == "profile") polygon(PROFILE);
    else if (mode == "assembled") assembly();
    else if (mode == "exploded") assembly(0.6);
    else if (mode == "parts") {
        arm();
        translate([0,0.5,0]) arm();
        translate([0,1.25,0]) spacer();
    } else assert(false, str("Unknown mode: ", mode));
}
