// =============================================================
//  Bar Credenza -- 42" W x 15" D x 30" H compact mid-century sideboard
//
//  Designed for a 46" wall bay between a sectional couch and baseboard
//  heater (~4" clearance). 21.5" mitred carcase on 8.5" splayed tapered
//  legs mounted via 1/8" angled steel plates (no apron).
//
//  Joinery & zoning:
//   - Outer carcase: 3/4" stock, 45-degree mitres, 1/16" front chamfers
//   - Continuous 3/4" mid-shelf in 1/4"-deep side dadoes
//   - Split center dividers (3/4") and full-height cookbook divider (1/2")
//     housed in 1/4"-deep dadoes
//   - 1/4" rabbeted back panel with open lower-left wall-outlet bay
//   - 1/2" removable false back inside cookbook bay forming a 3.5" rear
//     outlet/power-brick chase + mid-shelf cable notch into upper-left drawer
//   - Two 1/2" birch-ply drawer boxes sized for 12" side-mount slides
//   - Inset 3/4" drawer fronts & right-hinged door with 1/8" shadow reveals
//   - Optional removable 2.25" closed-front stepped bottle plinth on top
//
//  ALL DESIGN MATH IS IN INCHES. Emits millimetres (UNIT = 25.4) on output.
// =============================================================

UNIT = 25.4;

// ---------------- mode ----------------
// assembled | empty | carcass | exploded | rear_chase | joint | manifest | none
mode       = "assembled";
show_riser = true;
show_props = true;

// ---------------- overall dimensions ----------------
W         = 42.00;    // outside width (~4" clearance to baseboard heater)
D         = 15.00;    // outside depth
OVERALL_H = 30.00;    // floor to top surface (aligns with dining table & couch)
LEG_H     =  8.50;    // floor to underside of carcase
H         = OVERALL_H - LEG_H;  // 21.50" carcase height (1.95:1 box ratio)
T         =  0.75;    // primary carcase & front stock thickness
DADO      =  0.25;    // housing depth for shelves and vertical dividers

CHAMFER   =  0.0625;  // 1/16" edge break on front perimeter & faces
REVEAL    =  0.125;   // 1/8" shadow reveal around inset drawers & door
INSET_Y   =  0.1875;  // fronts recessed 3/16" from front carcase rim

// ---------------- internal zoning ----------------
W_IN       = W - 2*T;                  // 40.50"
BAY_W      = (W_IN - T) / 2;           // 19.875" clear per bay (two equal bays)
DIV_X0     = T + BAY_W;                // 20.625" left face of center divider

UPPER_H    =  5.00;                    // clear upper drawer bay height
SHELF_Z1   = OVERALL_H - T - UPPER_H;  // 24.25" top face of continuous mid-shelf
SHELF_Z0   = SHELF_Z1 - T;             // 23.50" bottom face of continuous mid-shelf
LOWER_H    = SHELF_Z0 - (LEG_H + T);   // 14.25" clear lower bay height

BOOK_DIV_T =  0.50;                    // 1/2" stock -> single-pass 1/2" dado bit
BOOK_DIV_X = T + 10.50;                // 11.25" left face (splits bay 10.50" / 8.875")

// ---------------- back panel & rear outlet/cable chase ----------------
BACK_T     =  0.25;
BACK_RAB   =  0.375;                   // 3/8" rabbet around rear inner perimeter
BACK_Y     = D - 0.50;                 // 14.50" front face of 1/4" back panel
CHASE_D    =  3.50;                    // 3.5" clear wall-to-false-back void
F_BACK_T   =  0.50;
F_BACK_Y   = D - CHASE_D - F_BACK_T;   // 11.00" front face of false back (11" book depth)

NOTCH_X0   =  2.00;                    // rear-left USB-C cord pass-through in mid-shelf
NOTCH_W    =  2.50;
NOTCH_D    =  1.25;

// ---------------- drawer boxes (12" side-mount slides) ----------------
SLIDE_CLR  =  0.50;                    // standard 1/2" side-mount slide clearance/side
DRAWER_T   =  0.50;                    // 1/2" Baltic birch drawer box walls
DRAWER_BOT =  0.25;                    // 1/4" ply drawer bottom
DRAWER_W   = BAY_W - 2*SLIDE_CLR;      // 18.875" exterior box width (17.875" clear inside)
DRAWER_D   = 12.00;                    // 12.00" exterior box depth (11.00" clear inside)
DRAWER_H   =  3.75;                    // 3.75" exterior box height
DRAWER_Y0  = INSET_Y + T;              // 0.9375" (immediately behind 3/4" inset front)
DRAWER_Z0  = SHELF_Z1 + 0.375;         // 24.625" (3/8" bottom clearance above mid-shelf)

// ---------------- steel leg mounting plates & splayed legs ----------------
PLATE_W    =  2.75;                    // ~70mm square 10-deg angled steel plate
PLATE_L    =  2.75;
PLATE_T    =  0.125;                   // 1/8" stamped steel plate

LEG_TOP_D  =  1.48;
LEG_BOT_D  =  0.80;
LEG_IN_X   =  2.65;
LEG_IN_Y   =  2.35;
LEG_TILT_X =  7.5;                     // outward splay in X (deg)
LEG_TILT_Y =  5.0;                     // outward splay in Y (deg)
FERRULE_H  =  0.75;                    // brushed brass foot ferrule height

// ---------------- brass hardware ----------------
PULL_LEN   =  6.50;
PULL_D     =  0.21;
PULL_PROJ  =  0.62;

// ---------------- removable closed-front bottle plinth ----------------
RISER_W    = 37.50;
RISER_D    =  4.75;
RISER_H    =  2.25;
RISER_Y0   = D - 0.55 - RISER_D;       // 9.70"
RISER_X0   = (W - RISER_W) / 2;        // 2.25"

// ---------------- publication colors (matching drawing_theme.json) ----------------
COL_STOCK  = "#dfc7a1";
COL_ACCENT = "#bfd7dc";
COL_TEAL   = "#4b7b85";
COL_METAL  = "#3e4b4f";
COL_BRASS  = "#caa355";

EPS = 0.01;
$fn = 48;

// =============================================================
//  Helpers
// =============================================================
module chamfered_front_box(x0, y0, z0, dx, dy, dz, c = CHAMFER) {
    translate([x0, y0, z0])
    hull() {
        translate([c, 0, c])
            cube([dx - 2*c, dy, dz - 2*c]);
        translate([0, c, 0])
            cube([dx, dy - c, dz]);
    }
}

module carcase_panel_x(is_top) {
    pts = is_top
        ? [[0, OVERALL_H], [T, OVERALL_H - T], [W - T, OVERALL_H - T], [W, OVERALL_H]]
        : [[0, LEG_H], [W, LEG_H], [W - T, LEG_H + T], [T, LEG_H + T]];
    difference() {
        rotate([90, 0, 0])
        translate([0, 0, -D])
            linear_extrude(height = D)
                polygon(pts);
        // Subtle 1/16" front chamfer along outer edge
        if (is_top) {
            translate([-EPS, -CHAMFER, OVERALL_H - CHAMFER])
                rotate([45, 0, 0]) cube([W + 2*EPS, CHAMFER*2.2, CHAMFER*2.2]);
            // Center upper-divider dado (1/4" deep)
            translate([DIV_X0, 0.125 - EPS, OVERALL_H - T - EPS])
                cube([T, BACK_Y - 0.125 + EPS, DADO + EPS]);
            // Rear 1/4" x 3/8" back-panel rabbet
            translate([BACK_RAB - EPS, BACK_Y, OVERALL_H - T - EPS])
                cube([W - 2*BACK_RAB + 2*EPS, D - BACK_Y + EPS, BACK_RAB + EPS]);
        } else {
            translate([-EPS, -CHAMFER, LEG_H - CHAMFER])
                rotate([45, 0, 0]) cube([W + 2*EPS, CHAMFER*2.2, CHAMFER*2.2]);
            // Center lower-divider dado (1/4" deep)
            translate([DIV_X0, 0.125 - EPS, LEG_H + T - DADO])
                cube([T, BACK_Y - 0.125 + EPS, DADO + EPS]);
            // Cookbook 1/2" divider dado (1/4" deep)
            translate([BOOK_DIV_X, 0.75 - EPS, LEG_H + T - DADO])
                cube([BOOK_DIV_T, F_BACK_Y - 0.75 + EPS, DADO + EPS]);
            // Rear 1/4" x 3/8" back-panel rabbet
            translate([BACK_RAB - EPS, BACK_Y, LEG_H + T - BACK_RAB])
                cube([W - 2*BACK_RAB + 2*EPS, D - BACK_Y + EPS, BACK_RAB + EPS]);
        }
    }
}

module carcase_panel_z(is_right) {
    pts = is_right
        ? [[W - T, LEG_H + T], [W, LEG_H], [W, OVERALL_H], [W - T, OVERALL_H - T]]
        : [[0, LEG_H], [T, LEG_H + T], [T, OVERALL_H - T], [0, OVERALL_H]];
    difference() {
        rotate([90, 0, 0])
        translate([0, 0, -D])
            linear_extrude(height = D)
                polygon(pts);
        // Subtle 1/16" vertical chamfer on front outer corner
        cx = is_right ? W : 0;
        translate([cx, 0, LEG_H - EPS])
            rotate([0, 0, 45])
                translate([-CHAMFER*0.95, -CHAMFER*0.95, 0])
                    cube([CHAMFER*1.9, CHAMFER*1.9, H + 2*EPS]);
        // Continuous mid-shelf dado (1/4" deep)
        dx0 = is_right ? W - T - EPS : T - DADO;
        translate([dx0, 0.125 - EPS, SHELF_Z0])
            cube([DADO + EPS, BACK_Y - 0.125 + EPS, T]);
        // Rear 1/4" x 3/8" back-panel rabbet
        rx0 = is_right ? W - T - EPS : T - BACK_RAB;
        translate([rx0, BACK_Y, LEG_H + BACK_RAB - EPS])
            cube([BACK_RAB + EPS, D - BACK_Y + EPS, H - 2*BACK_RAB + 2*EPS]);
    }
}

// ---------------- carcase parts ----------------
module part_top()    { carcase_panel_x(true); }
module part_bottom() { carcase_panel_x(false); }
module part_left()   { carcase_panel_z(false); }
module part_right()  { carcase_panel_z(true); }

// Continuous unbroken horizontal shelf housed 1/4" into both sides
module part_mid_shelf() {
    difference() {
        chamfered_front_box(T - DADO, 0.125, SHELF_Z0, W_IN + 2*DADO, BACK_Y - 0.125, T, CHAMFER * 0.75);
        // Upper center divider dado (top face, 1/4" deep)
        translate([DIV_X0, 0.125 - EPS, SHELF_Z1 - DADO])
            cube([T, BACK_Y - 0.125 + EPS, DADO + EPS]);
        // Lower center divider dado (bottom face, 1/4" deep)
        translate([DIV_X0, 0.125 - EPS, SHELF_Z0 - EPS])
            cube([T, BACK_Y - 0.125 + EPS, DADO + EPS]);
        // Cookbook 1/2" divider dado (bottom face, 1/4" deep)
        translate([BOOK_DIV_X, 0.75 - EPS, SHELF_Z0 - EPS])
            cube([BOOK_DIV_T, F_BACK_Y - 0.75 + EPS, DADO + EPS]);
        // Rear-left USB-C cable pass-through notch from outlet chase into drawer bay
        translate([NOTCH_X0, BACK_Y - NOTCH_D, SHELF_Z0 - EPS])
            cube([NOTCH_W, NOTCH_D + EPS, T + 2*EPS]);
    }
}

module part_divider_lower() {
    chamfered_front_box(DIV_X0, 0.125, LEG_H + T - DADO, T, BACK_Y - 0.125, LOWER_H + 2*DADO, CHAMFER * 0.75);
}

module part_divider_upper() {
    chamfered_front_box(DIV_X0, 0.125, SHELF_Z1 - DADO, T, BACK_Y - 0.125, UPPER_H + 2*DADO, CHAMFER * 0.75);
}

module part_divider() {
    part_divider_lower();
    part_divider_upper();
}

module part_book_divider() {
    chamfered_front_box(BOOK_DIV_X, 0.75, LEG_H + T - DADO, BOOK_DIV_T, F_BACK_Y - 0.75, LOWER_H + 2*DADO, CHAMFER * 0.6);
}

module part_back() {
    // 1/4" ply back sitting in rear perimeter rabbet, with lower-left bay open for wall outlet
    difference() {
        translate([BACK_RAB, BACK_Y, LEG_H + BACK_RAB])
            cube([W - 2*BACK_RAB, BACK_T, H - 2*BACK_RAB]);
        translate([T, BACK_Y - EPS, LEG_H + T])
            cube([BAY_W, BACK_T + 2*EPS, LOWER_H]);
    }
}

module part_false_back() {
    // Removable 1/2" panel inside cookbook bay -> leaves 3.5" clear chase behind it to wall
    translate([T, F_BACK_Y, LEG_H + T])
        cube([BAY_W, F_BACK_T, LOWER_H]);
}

// ---------------- drawer boxes (1/2" birch ply, 12" side-mount slides) ----------------
module drawer_box_at(x0) {
    // Four walls
    translate([x0, DRAWER_Y0, DRAWER_Z0]) {
        // Left & right sides
        cube([DRAWER_T, DRAWER_D, DRAWER_H]);
        translate([DRAWER_W - DRAWER_T, 0, 0])
            cube([DRAWER_T, DRAWER_D, DRAWER_H]);
        // Front & back sub-panels
        translate([DRAWER_T, 0, 0])
            cube([DRAWER_W - 2*DRAWER_T, DRAWER_T, DRAWER_H]);
        translate([DRAWER_T, DRAWER_D - DRAWER_T, 0])
            cube([DRAWER_W - 2*DRAWER_T, DRAWER_T, DRAWER_H]);
        // 1/4" bottom panel recessed 1/4" up from bottom edge
        translate([DRAWER_T - 0.125, DRAWER_T - 0.125, 0.25])
            cube([DRAWER_W - 2*DRAWER_T + 0.25, DRAWER_D - 2*DRAWER_T + 0.25, DRAWER_BOT]);
    }
}

module part_drawer_box_left()  { drawer_box_at(T + SLIDE_CLR); }
module part_drawer_box_right() { drawer_box_at(DIV_X0 + T + SLIDE_CLR); }

// ---------------- inset fronts & right door ----------------
module part_drawer_left() {
    chamfered_front_box(
        T + REVEAL, INSET_Y, SHELF_Z1 + REVEAL,
        BAY_W - 2*REVEAL, T, UPPER_H - 2*REVEAL
    );
}

module part_drawer_right() {
    chamfered_front_box(
        DIV_X0 + T + REVEAL, INSET_Y, SHELF_Z1 + REVEAL,
        BAY_W - 2*REVEAL, T, UPPER_H - 2*REVEAL
    );
}

module part_door_right() {
    chamfered_front_box(
        DIV_X0 + T + REVEAL, INSET_Y, LEG_H + T + REVEAL,
        BAY_W - 2*REVEAL, T, LOWER_H - 2*REVEAL
    );
}

// ---------------- steel leg mounting plates & splayed tapered legs ----------------
LEG_SPECS = [
    [LEG_IN_X,       LEG_IN_Y,       -1, -1],
    [W - LEG_IN_X,   LEG_IN_Y,        1, -1],
    [LEG_IN_X,       D - LEG_IN_Y,   -1,  1],
    [W - LEG_IN_X,   D - LEG_IN_Y,    1,  1],
];

module part_plates() {
    for (i = [0:3]) {
        s = LEG_SPECS[i];
        translate([s[0] - PLATE_W/2, s[1] - PLATE_L/2, LEG_H - PLATE_T])
            cube([PLATE_W, PLATE_L, PLATE_T]);
    }
}

module raw_leg(idx, extra_r = 0) {
    s = LEG_SPECS[idx];
    tx = s[0]; ty = s[1]; sx = s[2]; sy = s[3];
    translate([tx, ty, LEG_H - PLATE_T])
    rotate([sy * LEG_TILT_Y, -sx * LEG_TILT_X, 0])
    translate([0, 0, -(LEG_H + 1.0)])
        cylinder(h = LEG_H + 1.15, d1 = LEG_BOT_D + 2*extra_r, d2 = LEG_TOP_D + 2*extra_r);
}

module part_leg(idx) {
    intersection() {
        raw_leg(idx, 0);
        translate([-5, -5, FERRULE_H - 0.01])
            cube([W + 10, D + 10, (LEG_H - PLATE_T) - FERRULE_H + 0.02]);
    }
}

module part_ferrules() {
    for (i = [0:3]) {
        intersection() {
            raw_leg(i, 0.018);
            translate([-5, -5, 0])
                cube([W + 10, D + 10, FERRULE_H]);
        }
    }
}

// ---------------- brass pulls ----------------
module bar_pull_horiz(cx, cz) {
    y_face = INSET_Y;
    translate([cx - PULL_LEN/2, y_face - PULL_PROJ, cz])
        rotate([0, 90, 0])
            cylinder(h = PULL_LEN, d = PULL_D);
    for (side = [-1, 1]) {
        translate([cx + side * PULL_LEN/2, y_face - PULL_PROJ, cz])
            sphere(d = PULL_D);
        translate([cx + side * (PULL_LEN/2 - 0.55), y_face - PULL_PROJ, cz])
            rotate([-90, 0, 0])
                cylinder(h = PULL_PROJ + 0.05, d = PULL_D * 0.78);
    }
}

module bar_pull_vert(cx, cz) {
    y_face = INSET_Y;
    translate([cx, y_face - PULL_PROJ, cz - PULL_LEN/2])
        cylinder(h = PULL_LEN, d = PULL_D);
    for (side = [-1, 1]) {
        translate([cx, y_face - PULL_PROJ, cz + side * PULL_LEN/2])
            sphere(d = PULL_D);
        translate([cx, y_face - PULL_PROJ, cz + side * (PULL_LEN/2 - 0.55)])
            rotate([-90, 0, 0])
                cylinder(h = PULL_PROJ + 0.05, d = PULL_D * 0.78);
    }
}

module part_brass() {
    part_ferrules();
    bar_pull_horiz(T + BAY_W/2, SHELF_Z1 + UPPER_H * 0.56);
    bar_pull_horiz(DIV_X0 + T + BAY_W/2, SHELF_Z1 + UPPER_H * 0.56);
    bar_pull_vert(DIV_X0 + T + 1.30, SHELF_Z0 - 4.35);
}

// ---------------- removable closed-front bottle plinth ----------------
module part_riser_top() {
    translate([RISER_X0, RISER_Y0, OVERALL_H])
    hull() {
        translate([CHAMFER, CHAMFER, 0])
            cube([RISER_W - 2*CHAMFER, RISER_D - 2*CHAMFER, RISER_H]);
        cube([RISER_W, RISER_D, RISER_H - CHAMFER]);
    }
}

// =============================================================
//  Staged props (bottles + upright cookbooks for scale renders)
// =============================================================
module spirit_bottle(x, y, z0, body_d, body_h, shoulder_h, neck_d, neck_h, square=false) {
    translate([x, y, z0]) {
        if (square) {
            hull() {
                translate([-body_d/2 + 0.22, -body_d/2 + 0.22, 0])
                    minkowski() {
                        cube([body_d - 0.44, body_d - 0.44, body_h]);
                        cylinder(r = 0.22, h = 0.01);
                    }
            }
            translate([0, 0, body_h])
                cylinder(h = shoulder_h, d1 = body_d * 0.85, d2 = neck_d);
        } else {
            cylinder(h = body_h, d = body_d);
            translate([0, 0, body_h])
                cylinder(h = shoulder_h, d1 = body_d, d2 = neck_d);
        }
        translate([0, 0, body_h + shoulder_h - 0.05])
            cylinder(h = neck_h, d = neck_d);
    }
}

module bottle_cap(x, y, z0, h_total, neck_d) {
    translate([x, y, z0 + h_total - 0.05])
        cylinder(h = 0.65, d = neck_d * 1.12);
}

BOTTLE_Z_BACK  = show_riser ? OVERALL_H + RISER_H : OVERALL_H;
BOTTLE_Z_FRONT = OVERALL_H;

BOTTLES = [
    [ 5.6, 12.1, BOTTLE_Z_BACK, 3.0, 6.8, 2.0, 1.05, 2.7, false, 0],
    [ 9.4, 12.0, BOTTLE_Z_BACK, 2.9, 6.4, 1.9, 1.05, 2.4, false, 2],
    [13.4, 12.2, BOTTLE_Z_BACK, 3.1, 6.1, 1.9, 1.10, 2.3, false, 1],
    [17.4, 12.0, BOTTLE_Z_BACK, 2.8, 7.2, 1.9, 1.02, 2.7, false, 0],
    [21.4, 12.1, BOTTLE_Z_BACK, 3.2, 5.8, 1.8, 1.15, 2.2, false, 1],
    [25.6, 12.2, BOTTLE_Z_BACK, 2.9, 6.7, 2.0, 1.05, 2.5, false, 2],
    [29.6, 12.0, BOTTLE_Z_BACK, 3.2, 5.9, 1.8, 1.12, 2.3, false, 1],
    [33.4, 12.2, BOTTLE_Z_BACK, 2.9, 7.0, 2.0, 1.05, 2.6, false, 0],
    [37.0, 12.1, BOTTLE_Z_BACK, 3.0, 6.2, 1.9, 1.08, 2.4, false, 0],
    [ 7.4,  6.4, BOTTLE_Z_FRONT, 3.0, 4.8, 1.2, 1.12, 1.5, true,  1],
    [11.4,  6.7, BOTTLE_Z_FRONT, 2.7, 4.4, 1.1, 1.02, 1.4, false, 2],
    [15.6,  6.3, BOTTLE_Z_FRONT, 3.0, 5.3, 1.3, 1.10, 1.6, false, 2],
    [19.8,  6.8, BOTTLE_Z_FRONT, 3.0, 5.1, 1.3, 1.10, 1.6, true,  1],
    [23.8,  6.2, BOTTLE_Z_FRONT, 2.2, 4.0, 0.9, 0.88, 1.2, false, 1],
    [28.0,  6.6, BOTTLE_Z_FRONT, 3.0, 5.4, 1.4, 1.10, 1.6, false, 2],
    [32.2,  6.4, BOTTLE_Z_FRONT, 2.9, 5.0, 1.3, 1.08, 1.5, false, 0],
];

module part_bottles(grp) {
    for (b = BOTTLES) if (b[9] == grp)
        spirit_bottle(b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8]);
}

module part_caps() {
    for (b = BOTTLES)
        bottle_cap(b[0], b[1], b[2], b[4] + b[5] + b[7], b[6]);
}

BOOKS = [
    [ 0.18, 1.55, 9.6, 11.4, 0, 0.00],
    [ 1.79, 1.35, 9.3, 11.0, 1, 0.25],
    [ 3.20, 1.65, 9.7, 12.1, 2, 0.05],
    [ 4.91, 1.25, 9.0, 10.6, 0, 0.35],
    [ 6.22, 1.40, 9.5, 11.6, 1, 0.10],
    [ 7.68, 1.20, 9.2, 10.9, 2, 0.28],
    [ 8.94, 1.15, 9.4, 11.2, 0, 0.12],
    // Past 1/2" divider at X = 11.25..11.75 (offset 10.50..11.00)
    [11.20, 1.45, 9.6, 11.8, 1, 0.05],
    [12.71, 1.30, 9.2, 10.8, 2, 0.30],
    [14.07, 1.50, 9.5, 11.3, 0, 0.12],
    [15.63, 1.25, 9.1, 10.5, 1, 0.22],
];

module part_books(grp) {
    for (bk = BOOKS) if (bk[4] == grp) {
        x0 = T + bk[0]; w = bk[1]; d = bk[2]; h = bk[3];
        y0 = F_BACK_Y - d - 0.10 - bk[5];
        chamfered_front_box(x0, y0, LEG_H + T, w, d, h, 0.05);
    }
}

// =============================================================
//  Drawing & assembly modes
// =============================================================
module full_assembly(with_props = true) {
    color(COL_STOCK) {
        part_top(); part_bottom(); part_left(); part_right();
        part_mid_shelf(); part_divider(); part_book_divider();
        part_back(); part_false_back();
        part_drawer_left(); part_drawer_right(); part_door_right();
        for (i = [0:3]) part_leg(i);
        if (show_riser) part_riser_top();
    }
    color(COL_ACCENT) { part_drawer_box_left(); part_drawer_box_right(); }
    color(COL_METAL)  part_plates();
    color(COL_BRASS)  part_brass();
    if (with_props && show_props) {
        color("#2d5a3c", 0.7) part_bottles(0);
        color("#7c471e", 0.7) part_bottles(1);
        color("#b8c8cc", 0.5) part_bottles(2);
        color("#333333") part_caps();
        color("#3d464d") part_books(0);
        color("#d8d0c0") part_books(1);
        color("#8d4b3a") part_books(2);
    }
}

module carcass_view() {
    color(COL_STOCK) { part_top(); part_bottom(); part_left(); part_right(); }
    color(COL_ACCENT) { part_mid_shelf(); part_divider(); part_book_divider(); }
    color(COL_TEAL)   { part_false_back(); }
    color("#c7c2b6")  { part_back(); }
}

module exploded_view() {
    // Carcase panels pushed outward
    color(COL_STOCK) {
        translate([0, 0,  4.0]) part_top();
        translate([0, 0, -3.5]) part_bottom();
        translate([-4.0, 0, 0]) part_left();
        translate([ 4.0, 0, 0]) part_right();
    }
    // Internal dadoed frame in muted teal highlight
    color(COL_ACCENT) {
        part_mid_shelf();
        translate([0, 0, -1.6]) part_divider_lower();
        translate([0, 0,  1.8]) part_divider_upper();
        translate([0, 0, -1.6]) part_book_divider();
    }
    // Back & false back pulled rearward
    color("#c7c2b6") translate([0, 5.5, 0]) part_back();
    color(COL_TEAL)  translate([0, 2.5, 0]) part_false_back();
    // Drawer boxes + inset fronts + door pulled forward
    color("#e8ddc8") {
        translate([0, -5.5, 0]) part_drawer_box_left();
        translate([0, -5.5, 0]) part_drawer_box_right();
    }
    color(COL_STOCK) {
        translate([0, -8.5, 0]) part_drawer_left();
        translate([0, -8.5, 0]) part_drawer_right();
        translate([0, -5.5, 0]) part_door_right();
        translate([0,  0.0, 7.5]) part_riser_top();
    }
    // Hardware & legs dropped below
    color(COL_METAL) translate([0, 0, -5.2]) part_plates();
    color(COL_STOCK) translate([0, 0, -7.2]) for (i = [0:3]) part_leg(i);
    color(COL_BRASS) translate([0, 0, -7.2]) part_ferrules();
}

module rear_chase_view() {
    // Viewed from rear-left: shows open outlet bay, false back, cable notch & drawer box clearance
    color(COL_STOCK)  { part_top(); part_bottom(); part_left(); part_right(); }
    color(COL_ACCENT) { part_mid_shelf(); part_divider(); part_book_divider(); }
    color(COL_TEAL)   { part_false_back(); }
    color("#c7c2b6")  { part_back(); }
    color("#e8ddc8")  { part_drawer_box_left(); part_drawer_box_right(); }
    color(COL_METAL)  { part_plates(); }
    color(COL_STOCK)  { for (i = [0:3]) part_leg(i); }
    color(COL_BRASS)  { part_ferrules(); }
}

module joint_view() {
    // Separated top-left corner showing 45-deg mitre + 1/4" mid-shelf dado
    intersection() {
        union() {
            color(COL_STOCK) translate([0, 0, 1.2]) part_top();
            color(COL_STOCK) translate([-1.2, 0, 0]) part_left();
            color(COL_ACCENT) translate([0.8, 0, 0]) part_mid_shelf();
        }
        translate([-2.5, -1, SHELF_Z0 - 2.5]) cube([11, 10, 11]);
    }
}

if (mode == "manifest") {
    echo(str("CREDENZA|", W, "|", D, "|", OVERALL_H, "|", LEG_H, "|", T, "|", DADO, "|",
             BAY_W, "|", UPPER_H, "|", LOWER_H, "|", CHASE_D, "|", SLIDE_CLR, "|",
             DRAWER_D, "|", BOOK_DIV_T, "|", PLATE_W, "|", LEG_IN_X, "|", LEG_IN_Y, "|",
             RISER_W, "|", RISER_D, "|", RISER_H, "|", REVEAL, "|", CHAMFER));
} else if (mode == "assembled") {
    scale([UNIT, UNIT, UNIT]) full_assembly(true);
} else if (mode == "empty") {
    scale([UNIT, UNIT, UNIT]) full_assembly(false);
} else if (mode == "carcass") {
    scale([UNIT, UNIT, UNIT]) carcass_view();
} else if (mode == "exploded") {
    scale([UNIT, UNIT, UNIT]) exploded_view();
} else if (mode == "rear_chase") {
    scale([UNIT, UNIT, UNIT]) rear_chase_view();
} else if (mode == "joint") {
    scale([UNIT, UNIT, UNIT]) joint_view();
}
