// Per-part STL exporter for Blender Cycles rendering.
// Invoked as: openscad -o out.stl -D 'mode="none"' -D 'PART="top"' export_parts.scad

include <bar_credenza.scad>

PART = "";

scale([UNIT, UNIT, UNIT]) {
    if (PART == "top")               part_top();
    if (PART == "bottom")            part_bottom();
    if (PART == "left")              part_left();
    if (PART == "right")             part_right();
    if (PART == "mid_shelf")         part_mid_shelf();
    if (PART == "divider")           part_divider();
    if (PART == "book_divider")      part_book_divider();
    if (PART == "back")              part_back();
    if (PART == "false_back")        part_false_back();
    if (PART == "drawer_box_left")   part_drawer_box_left();
    if (PART == "drawer_box_right")  part_drawer_box_right();
    if (PART == "drawer_left")       part_drawer_left();
    if (PART == "drawer_right")      part_drawer_right();
    if (PART == "door_right")        part_door_right();
    if (PART == "plates")            part_plates();
    if (PART == "leg0")              part_leg(0);
    if (PART == "leg1")              part_leg(1);
    if (PART == "leg2")              part_leg(2);
    if (PART == "leg3")              part_leg(3);
    if (PART == "brass")             part_brass();
    if (PART == "riser_top")         part_riser_top();
    if (PART == "bottles_green")     part_bottles(0);
    if (PART == "bottles_amber")     part_bottles(1);
    if (PART == "bottles_clear")     part_bottles(2);
    if (PART == "caps")              part_caps();
    if (PART == "books_dark")        part_books(0);
    if (PART == "books_cream")       part_books(1);
    if (PART == "books_rust")        part_books(2);
}
