// Wooden kitchen tongs. Dimensions in inches; exports in millimetres.
// Confirmed arm dimensions; spacer length and tip profile remain adjustable estimates.
// Arm grain runs along X. Sanded edge rounding is intentionally not modeled.
UNIT = 25.4;
mode = "assembled"; // assembled | exploded | parts | arm | spacer | profile | metadata

LENGTH = 10;
ARM_WIDTH = 1;
ARM_THICKNESS = 2.75 / 25.4;
TAPER_LENGTH = 2.25;
TIP_WIDTH = 0.1875;
SPACER_LENGTH = 1.5;
SPACER_THICKNESS = 0.75;

PROFILE = [[0,0], [LENGTH,0], [LENGTH,TIP_WIDTH],
           [LENGTH-TAPER_LENGTH,ARM_WIDTH], [0,ARM_WIDTH]];
SPACER = [[0,-SPACER_THICKNESS/2], [SPACER_LENGTH,-SPACER_THICKNESS/2],
          [SPACER_LENGTH,SPACER_THICKNESS/2], [0,SPACER_THICKNESS/2]];

assert(LENGTH > SPACER_LENGTH && SPACER_LENGTH > 0);
assert(TAPER_LENGTH > 0 && TAPER_LENGTH < LENGTH - SPACER_LENGTH);
assert(ARM_WIDTH > TIP_WIDTH && TIP_WIDTH > 0 && ARM_THICKNESS > 0);
assert(SPACER_THICKNESS > 0);

module arm() {
    translate([0,ARM_THICKNESS,0]) rotate([90,0,0])
        linear_extrude(height=ARM_THICKNESS) polygon(PROFILE);
}

module spacer() { linear_extrude(height=ARM_WIDTH) polygon(SPACER); }

module assembly(explode=0) {
    color("#dfc7a1")
        translate([0,-SPACER_THICKNESS/2-explode,0])
            translate([0,-ARM_THICKNESS,0]) arm();
    color("#dfc7a1")
        translate([0,SPACER_THICKNESS/2+explode,0]) arm();
    color("#bfd7dc") spacer();
}

if (mode == "metadata") {
    // Python's literal reader accepts this numeric/list-only OpenSCAD export.
    echo([LENGTH,ARM_WIDTH,ARM_THICKNESS,TAPER_LENGTH,TIP_WIDTH,
          SPACER_LENGTH,SPACER_THICKNESS,PROFILE,SPACER]);
} else scale(UNIT) {
    if (mode == "profile") polygon(PROFILE);
    else if (mode == "arm") arm();
    else if (mode == "spacer") spacer();
    else if (mode == "assembled") assembly();
    else if (mode == "exploded") assembly(0.6);
    else if (mode == "parts") {
        arm();
        translate([0,0.5,0]) arm();
        translate([0,1.25,0]) spacer();
    } else assert(false, str("Unknown mode: ", mode));
}
