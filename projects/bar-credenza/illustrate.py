"""Dimensioned layout, cable-chase section, and joinery detail SVGs derived from bar_credenza.scad."""
from fractions import Fraction
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
RENDERS = HERE / "renders"
RENDERS.mkdir(parents=True, exist_ok=True)


def fmt_in(val):
    f = Fraction(val).limit_denominator(16)
    whole, rem = divmod(f.numerator, f.denominator)
    if rem == 0:
        return f"{whole}"
    return f"{whole}-{rem}/{f.denominator}" if whole else f"{rem}/{f.denominator}"


with tempfile.TemporaryDirectory() as tmp:
    res = subprocess.run(
        ["openscad", "-o", str(Path(tmp) / "manifest.csg"),
         "-D", 'mode="manifest"', str(HERE / "bar_credenza.scad")],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"CREDENZA\|([0-9.|]+)", res.stderr)
    if not m:
        raise RuntimeError(res.stderr)
    (W, D, OVERALL_H, LEG_H, T, DADO, BAY_W, UPPER_H, LOWER_H, CHASE_D,
     SLIDE_CLR, DRAWER_D, BOOK_DIV_T, PLATE_W, LEG_IN_X, LEG_IN_Y,
     RISER_W, RISER_D, RISER_H, REVEAL, CHAMFER) = map(float, m[1].split("|"))

H = OVERALL_H - LEG_H
DRAWER_W = BAY_W - 2 * SLIDE_CLR

# ------------------------------------------------------------------
# 1. layout_section.svg: Front carcase zoning + Side section (cable chase)
# ------------------------------------------------------------------
sc = 11.5  # px per inch
fx0, fy0 = 56.0, 96.0  # front elevation carcase top-left
fw, fh, ft = W * sc, H * sc, T * sc
fleg = LEG_H * sc
floor_y = fy0 + fh + fleg

shelf_top_y = fy0 + ft + UPPER_H * sc
shelf_bot_y = shelf_top_y + ft
div_x = fx0 + ft + BAY_W * sc
bdiv_x = fx0 + (T + 10.50) * sc

# Side section (right half)
sx0, sy0 = 670.0, fy0
sd = D * sc
fback_x = sx0 + (D - CHASE_D - 0.50) * sc  # wall is on RIGHT (sx0 + sd), front is on LEFT (sx0)
# Actually put wall on LEFT (sx0) and front on RIGHT (sx0 + sd) so cord goes cleanly left-to-right!
wall_x = sx0
front_x = sx0 + sd
back_x = wall_x + 0.25 * sc
fback_front_x = wall_x + (CHASE_D + 0.50) * sc  # 4.0" from wall
fback_rear_x = wall_x + CHASE_D * sc            # 3.5" clear chase from wall
drw_front_x = front_x - (0.1875 + T) * sc
drw_rear_x = drw_front_x - DRAWER_D * sc

svg1 = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 520" role="img" aria-labelledby="t1 d1">
<title id="t1">Bar credenza zoning and rear cable-chase section</title>
<desc id="d1">Dimensioned front carcase zoning ({fmt_in(W)} x {fmt_in(OVERALL_H)} in) and side section ({fmt_in(D)} in deep) showing the {fmt_in(DRAWER_D)}-in drawer box and {fmt_in(CHASE_D)}-in rear outlet and power-brick chase.</desc>
<style>
  text {{ font-family: system-ui, -apple-system, sans-serif; fill: #263a3b; font-size: 14px; }}
  .hdr {{ font-size: 16px; font-weight: 600; }}
  .sub {{ font-size: 12.5px; fill: #53696a; }}
  .accent-txt {{ font-size: 12.5px; fill: #315d6a; font-weight: 600; }}
  .stock {{ fill: #dfc7a1; stroke: #476368; stroke-width: 1.4; }}
  .inner {{ fill: #faf8f3; stroke: #476368; stroke-width: 1.2; }}
  .teal {{ fill: #bfd7dc; stroke: #315d6a; stroke-width: 1.4; }}
  .dim {{ fill: none; stroke: #53696a; stroke-width: 1.1; }}
  .dash {{ fill: none; stroke: #315d6a; stroke-width: 1.8; stroke-dasharray: 5 4; }}
  .metal {{ fill: #476368; }}
</style>
<rect width="1120" height="520" fill="#faf8f3"/>

<!-- Headers -->
<text x="{fx0}" y="40" class="hdr">Front carcase layout ({fmt_in(W)} × {fmt_in(OVERALL_H)} in)</text>
<text x="{wall_x - 16}" y="40" class="hdr">Side section ({fmt_in(D)} in deep)</text>

<!-- Floor line -->
<line x1="30" y1="{floor_y:.1f}" x2="585" y2="{floor_y:.1f}" stroke="#476368" stroke-width="1.4"/>
<line x1="635" y1="{floor_y:.1f}" x2="1080" y2="{floor_y:.1f}" stroke="#476368" stroke-width="1.4"/>

<!-- FRONT ELEVATION -->
<!-- Splayed legs + steel plates -->
<rect x="{fx0 + (LEG_IN_X - PLATE_W/2)*sc:.1f}" y="{fy0 + fh:.1f}" width="{PLATE_W*sc:.1f}" height="3" class="metal"/>
<rect x="{fx0 + (W - LEG_IN_X - PLATE_W/2)*sc:.1f}" y="{fy0 + fh:.1f}" width="{PLATE_W*sc:.1f}" height="3" class="metal"/>
<polygon points="{fx0 + (LEG_IN_X - 0.74)*sc:.1f},{fy0 + fh + 3:.1f} {fx0 + (LEG_IN_X + 0.74)*sc:.1f},{fy0 + fh + 3:.1f} {fx0 + (LEG_IN_X - 0.65)*sc:.1f},{floor_y:.1f} {fx0 + (LEG_IN_X - 1.45)*sc:.1f},{floor_y:.1f}" class="stock"/>
<polygon points="{fx0 + (W - LEG_IN_X - 0.74)*sc:.1f},{fy0 + fh + 3:.1f} {fx0 + (W - LEG_IN_X + 0.74)*sc:.1f},{fy0 + fh + 3:.1f} {fx0 + (W - LEG_IN_X + 1.45)*sc:.1f},{floor_y:.1f} {fx0 + (W - LEG_IN_X + 0.65)*sc:.1f},{floor_y:.1f}" class="stock"/>

<!-- Outer carcase -->
<rect x="{fx0:.1f}" y="{fy0:.1f}" width="{fw:.1f}" height="{fh:.1f}" class="stock"/>
<!-- Four interior openings -->
<rect x="{fx0 + ft:.1f}" y="{fy0 + ft:.1f}" width="{BAY_W*sc:.1f}" height="{UPPER_H*sc:.1f}" class="inner"/>
<rect x="{div_x + ft:.1f}" y="{fy0 + ft:.1f}" width="{BAY_W*sc:.1f}" height="{UPPER_H*sc:.1f}" class="inner"/>
<rect x="{fx0 + ft:.1f}" y="{shelf_bot_y:.1f}" width="{BAY_W*sc:.1f}" height="{LOWER_H*sc:.1f}" class="inner"/>
<rect x="{div_x + ft:.1f}" y="{shelf_bot_y:.1f}" width="{BAY_W*sc:.1f}" height="{LOWER_H*sc:.1f}" fill="#f1eadb" stroke="#476368" stroke-width="1.2"/>

<!-- Continuous mid-shelf highlighted lightly + split center divider + slim cookbook divider -->
<rect x="{fx0 + (T - DADO)*sc:.1f}" y="{shelf_top_y:.1f}" width="{(W - 2*T + 2*DADO)*sc:.1f}" height="{ft:.1f}" class="teal"/>
<rect x="{bdiv_x:.1f}" y="{shelf_bot_y - DADO*sc:.1f}" width="{BOOK_DIV_T*sc:.1f}" height="{(LOWER_H + 2*DADO)*sc:.1f}" class="teal"/>

<!-- Front labels -->
<text x="{fx0 + ft + BAY_W*sc/2:.1f}" y="{fy0 + ft + UPPER_H*sc/2 - 4:.1f}" text-anchor="middle" class="accent-txt">Work drawer ({fmt_in(BAY_W)} × {fmt_in(UPPER_H)} in)</text>
<text x="{fx0 + ft + BAY_W*sc/2:.1f}" y="{fy0 + ft + UPPER_H*sc/2 + 13:.1f}" text-anchor="middle" class="sub">15" laptop + KYY monitor + mouse</text>
<text x="{div_x + ft + BAY_W*sc/2:.1f}" y="{fy0 + ft + UPPER_H*sc/2 - 4:.1f}" text-anchor="middle" class="sub">Bar tools drawer</text>
<text x="{div_x + ft + BAY_W*sc/2:.1f}" y="{fy0 + ft + UPPER_H*sc/2 + 13:.1f}" text-anchor="middle" class="sub">{fmt_in(DRAWER_W)} × {fmt_in(DRAWER_D)} in box</text>

<text x="{fx0 + ft + 10.5*sc/2:.1f}" y="{shelf_bot_y + LOWER_H*sc/2 - 4:.1f}" text-anchor="middle" class="sub">Upright</text>
<text x="{fx0 + ft + 10.5*sc/2:.1f}" y="{shelf_bot_y + LOWER_H*sc/2 + 13:.1f}" text-anchor="middle" class="sub">cookbooks</text>
<text x="{bdiv_x + BOOK_DIV_T*sc + 8.875*sc/2:.1f}" y="{shelf_bot_y + LOWER_H*sc/2 - 4:.1f}" text-anchor="middle" class="sub">{fmt_in(LOWER_H)} in</text>
<text x="{bdiv_x + BOOK_DIV_T*sc + 8.875*sc/2:.1f}" y="{shelf_bot_y + LOWER_H*sc/2 + 13:.1f}" text-anchor="middle" class="sub">clear</text>

<text x="{div_x + ft + BAY_W*sc/2:.1f}" y="{shelf_bot_y + LOWER_H*sc/2 - 6:.1f}" text-anchor="middle" class="sub">Inset door (hinged right)</text>
<text x="{div_x + ft + BAY_W*sc/2:.1f}" y="{shelf_bot_y + LOWER_H*sc/2 + 12:.1f}" text-anchor="middle" class="sub">Overflow bottles + glassware</text>

<!-- Front dimension lines -->
<path d="M{fx0:.1f},{fy0-18:.1f} H{fx0+fw:.1f} M{fx0:.1f},{fy0-24:.1f} V{fy0-10:.1f} M{fx0+fw:.1f},{fy0-24:.1f} V{fy0-10:.1f}" class="dim"/>
<text x="{fx0+fw/2:.1f}" y="{fy0-26:.1f}" text-anchor="middle">{fmt_in(W)} in overall width (~4 in off heater)</text>

<path d="M{fx0+fw+18:.1f},{fy0:.1f} V{fy0+fh:.1f} M{fx0+fw+12:.1f},{fy0:.1f} H{fx0+fw+24:.1f} M{fx0+fw+12:.1f},{fy0+fh:.1f} H{fx0+fw+24:.1f}" class="dim"/>
<text x="{fx0+fw+30:.1f}" y="{fy0+fh/2+5:.1f}" class="sub">{fmt_in(H)} in</text>
<path d="M{fx0+fw+18:.1f},{fy0+fh:.1f} V{floor_y:.1f} M{fx0+fw+12:.1f},{floor_y:.1f} H{fx0+fw+24:.1f}" class="dim"/>
<text x="{fx0+fw+30:.1f}" y="{fy0+fh+fleg/2+5:.1f}" class="sub">{fmt_in(LEG_H)} in</text>

<text x="{fx0:.1f}" y="{floor_y+30:.1f}" class="sub">Continuous {fmt_in(T)}-in mid-shelf in {fmt_in(DADO)}-in dadoes; {fmt_in(BOOK_DIV_T)}-in cookbook divider routed in one pass.</text>

<!-- SIDE CROSS-SECTION (wall on left, front on right) -->
<!-- Wall strip -->
<rect x="{wall_x-14:.1f}" y="68" width="14" height="{floor_y-68:.1f}" fill="#ece7dc" stroke="#53696a" stroke-width="1"/>
<!-- Wall outlet at ~13" off floor -->
<rect x="{wall_x-4:.1f}" y="{floor_y - 14.5*sc:.1f}" width="6" height="{3.0*sc:.1f}" fill="#315d6a"/>
<text x="{wall_x-18:.1f}" y="{floor_y - 12.6*sc:.1f}" text-anchor="end" class="accent-txt">Wall</text>
<text x="{wall_x-18:.1f}" y="{floor_y - 11.2*sc:.1f}" text-anchor="end" class="accent-txt">outlet</text>

<!-- Carcase outer section -->
<rect x="{wall_x:.1f}" y="{fy0:.1f}" width="{sd:.1f}" height="{fh:.1f}" class="stock"/>
<rect x="{wall_x + 0.5*sc:.1f}" y="{fy0 + ft:.1f}" width="{(D - 0.5)*sc:.1f}" height="{UPPER_H*sc:.1f}" class="inner"/>
<rect x="{wall_x:.1f}" y="{shelf_bot_y:.1f}" width="{sd:.1f}" height="{LOWER_H*sc:.1f}" class="inner"/>

<!-- Continuous mid-shelf + rear USB-C notch -->
<rect x="{wall_x + 0.5*sc:.1f}" y="{shelf_top_y:.1f}" width="{(D - 0.625)*sc:.1f}" height="{ft:.1f}" class="teal"/>
<rect x="{wall_x + 0.5*sc:.1f}" y="{shelf_top_y:.1f}" width="{1.25*sc:.1f}" height="{ft:.1f}" fill="#faf8f3" stroke="#315d6a" stroke-width="1" stroke-dasharray="3 2"/>

<!-- Upper 1/4" back panel + lower removable 1/2" false back -->
<rect x="{wall_x + 0.25*sc:.1f}" y="{fy0 + 0.375*sc:.1f}" width="{0.25*sc:.1f}" height="{(UPPER_H + T + 0.375)*sc:.1f}" fill="#9ea8a8"/>
<rect x="{fback_rear_x:.1f}" y="{shelf_bot_y:.1f}" width="{0.5*sc:.1f}" height="{LOWER_H*sc:.1f}" class="teal"/>

<!-- 3.5" Rear cable chase shaded + power brick + cord path -->
<rect x="{wall_x + 1:.1f}" y="{shelf_bot_y + 1:.1f}" width="{CHASE_D*sc - 2:.1f}" height="{LOWER_H*sc - 2:.1f}" fill="#bfd7dc" fill-opacity="0.35"/>
<rect x="{wall_x + 0.9*sc:.1f}" y="{floor_y - 14.0*sc:.1f}" width="{1.5*sc:.1f}" height="{3.8*sc:.1f}" rx="2" fill="#315d6a"/>
<path d="M{wall_x+2:.1f},{floor_y - 13.0*sc:.1f} C{wall_x+14:.1f},{floor_y-13.0*sc:.1f} {wall_x+14:.1f},{shelf_top_y-8:.1f} {drw_rear_x-6:.1f},{fy0+ft+UPPER_H*sc/2:.1f} L{front_x+26:.1f},{fy0+ft+UPPER_H*sc/2:.1f}" class="dash"/>

<!-- 12" Drawer box + inset front -->
<rect x="{drw_rear_x:.1f}" y="{fy0 + ft + 0.875*sc:.1f}" width="{DRAWER_D*sc:.1f}" height="{3.75*sc:.1f}" fill="#faf8f3" stroke="#476368" stroke-width="1.3"/>
<rect x="{front_x - (0.1875+T)*sc:.1f}" y="{fy0 + ft + REVEAL*sc:.1f}" width="{ft:.1f}" height="{(UPPER_H - 2*REVEAL)*sc:.1f}" class="stock"/>

<!-- Cookbook block in front of false back -->
<rect x="{fback_front_x + 0.15*sc:.1f}" y="{fy0 + fh - ft - 11.8*sc:.1f}" width="{9.6*sc:.1f}" height="{11.8*sc:.1f}" fill="#ece3d1" stroke="#53696a" stroke-width="1.1"/>
<text x="{fback_front_x + 4.95*sc:.1f}" y="{fy0 + fh - ft - 5.5*sc:.1f}" text-anchor="middle" class="sub">Cookbook</text>
<text x="{fback_front_x + 4.95*sc:.1f}" y="{fy0 + fh - ft - 4.0*sc:.1f}" text-anchor="middle" class="sub">(9.5 × 12 in)</text>

<!-- Side legs & steel plates -->
<rect x="{wall_x + (LEG_IN_Y - PLATE_W/2)*sc:.1f}" y="{fy0 + fh:.1f}" width="{PLATE_W*sc:.1f}" height="3" class="metal"/>
<rect x="{front_x - (LEG_IN_Y + PLATE_W/2)*sc:.1f}" y="{fy0 + fh:.1f}" width="{PLATE_W*sc:.1f}" height="3" class="metal"/>
<polygon points="{wall_x + (LEG_IN_Y - 0.7)*sc:.1f},{fy0 + fh + 3:.1f} {wall_x + (LEG_IN_Y + 0.7)*sc:.1f},{fy0 + fh + 3:.1f} {wall_x + (LEG_IN_Y - 0.3)*sc:.1f},{floor_y:.1f} {wall_x + (LEG_IN_Y - 1.1)*sc:.1f},{floor_y:.1f}" class="stock"/>
<polygon points="{front_x - (LEG_IN_Y + 0.7)*sc:.1f},{fy0 + fh + 3:.1f} {front_x - (LEG_IN_Y - 0.7)*sc:.1f},{fy0 + fh + 3:.1f} {front_x - (LEG_IN_Y - 1.1)*sc:.1f},{floor_y:.1f} {front_x - (LEG_IN_Y - 0.3)*sc:.1f},{floor_y:.1f}" class="stock"/>

<!-- Side callouts (external, on right) -->
<path d="M{wall_x:.1f},{fy0-18:.1f} H{front_x:.1f} M{wall_x:.1f},{fy0-24:.1f} V{fy0-10:.1f} M{front_x:.1f},{fy0-24:.1f} V{fy0-10:.1f}" class="dim"/>
<text x="{wall_x+sd/2:.1f}" y="{fy0-26:.1f}" text-anchor="middle">{fmt_in(D)} in deep</text>

<text x="{front_x+32:.1f}" y="{fy0 + ft + UPPER_H*sc/2 + 4:.1f}" class="accent-txt">Single USB-C cord</text>
<text x="{front_x+32:.1f}" y="{fy0 + ft + UPPER_H*sc/2 + 21:.1f}" class="sub">12-in drawer slides leave</text>
<text x="{front_x+32:.1f}" y="{fy0 + ft + UPPER_H*sc/2 + 37:.1f}" class="sub">1-9/16 in rear cord loop</text>

<line x1="{fback_rear_x + 3:.1f}" y1="{shelf_bot_y + 18:.1f}" x2="{front_x + 28:.1f}" y2="{shelf_bot_y + 18:.1f}" class="dim"/>
<text x="{front_x+32:.1f}" y="{shelf_bot_y + 22:.1f}" class="accent-txt">Removable 1/2-in false back</text>
<text x="{front_x+32:.1f}" y="{shelf_bot_y + 39:.1f}" class="sub">3-1/2 in void hides brick + strip</text>

<line x1="{front_x - LEG_IN_Y*sc + 10:.1f}" y1="{fy0 + fh + 2:.1f}" x2="{front_x + 28:.1f}" y2="{fy0 + fh + 2:.1f}" class="dim"/>
<text x="{front_x+32:.1f}" y="{fy0 + fh + 6:.1f}" class="sub">1/8-in angled steel plate</text>
<text x="{front_x+32:.1f}" y="{fy0 + fh + 23:.1f}" class="sub">inset {fmt_in(LEG_IN_Y)} in from front</text>

<text x="{wall_x:.1f}" y="{floor_y+30:.1f}" class="sub">Wall outlet sits inside open lower-left back bay; cord rises through mid-shelf notch.</text>
</svg>'''

out1 = RENDERS / "layout_section.svg"
out1.write_text(svg1)
print(out1)

# ------------------------------------------------------------------
# 2. joinery_detail.svg: Mitre + 1/4" mid-shelf dado + inset drawer reveal
# ------------------------------------------------------------------
q = 120.0  # 1 in = 120 px
# Left panel: 45-deg mitre + 1/16" front chamfer (zoomed top-left corner)
mx, my = 80.0, 100.0
tq = T * q
cq = CHAMFER * q

# Right panel: Side wall with 1/4" mid-shelf dado + inset drawer front reveal
dx, dy = 600.0, 95.0
dq = DADO * q
rq = REVEAL * q

svg2 = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 430" role="img" aria-labelledby="t2 d2">
<title id="t2">Outer mitre, shelf dado, and inset front reveal details</title>
<desc id="d2">Enlarged cross-sections of the 45-degree outer mitre with {fmt_in(CHAMFER)}-in front chamfer and the {fmt_in(DADO)}-in mid-shelf housing with {fmt_in(REVEAL)}-in inset drawer reveal.</desc>
<style>
  text {{ font-family: system-ui, -apple-system, sans-serif; fill: #263a3b; font-size: 14px; }}
  .hdr {{ font-size: 16px; font-weight: 600; }}
  .sub {{ font-size: 12.5px; fill: #53696a; }}
  .accent-txt {{ font-size: 12.5px; fill: #315d6a; font-weight: 600; }}
  .stock {{ fill: #dfc7a1; stroke: #476368; stroke-width: 1.5; }}
  .teal {{ fill: #bfd7dc; stroke: #315d6a; stroke-width: 1.5; }}
  .dim {{ fill: none; stroke: #53696a; stroke-width: 1.1; }}
  .hl {{ fill: none; stroke: #315d6a; stroke-width: 2.6; }}
</style>
<rect width="1120" height="430" fill="#faf8f3"/>

<text x="{mx}" y="42" class="hdr">Top-left 45° mitre &amp; front chamfer</text>
<text x="{dx}" y="42" class="hdr">Mid-shelf dado &amp; inset front reveal</text>

<!-- LEFT DETAIL: Top & Left mitred corner -->
<polygon points="{mx+cq:.1f},{my:.1f} {mx+3.0*q:.1f},{my:.1f} {mx+3.0*q:.1f},{my+tq:.1f} {mx+tq:.1f},{my+tq:.1f} {mx+cq/2:.1f},{my+cq/2:.1f}" class="stock"/>
<polygon points="{mx:.1f},{my+cq:.1f} {mx+cq/2:.1f},{my+cq/2:.1f} {mx+tq:.1f},{my+tq:.1f} {mx+tq:.1f},{my+2.2*q:.1f} {mx:.1f},{my+2.2*q:.1f}" class="teal"/>
<line x1="{mx+cq:.1f}" y1="{my:.1f}" x2="{mx:.1f}" y2="{my+cq:.1f}" class="hl"/>

<text x="{mx+1.8*q:.1f}" y="{my+0.42*q:.1f}" text-anchor="middle">Top ({fmt_in(T)} in)</text>
<text x="{mx+0.38*q:.1f}" y="{my+1.55*q:.1f}" text-anchor="middle">Side</text>
<path d="M{mx+cq/2:.1f},{my+cq/2:.1f} L{mx-18:.1f},{my-22:.1f} H{mx+90:.1f}" class="dim"/>
<text x="{mx+95:.1f}" y="{my-18:.1f}" class="accent-txt">{fmt_in(CHAMFER)}-in chamfer after glue-up</text>
<path d="M{mx+0.55*tq:.1f},{my+0.55*tq:.1f} L{mx+1.4*q:.1f},{my+1.4*q:.1f} H{mx+2.7*q:.1f}" class="dim"/>
<text x="{mx+1.45*q:.1f}" y="{my+1.33*q:.1f}" class="sub">45° bevel cut on track saw</text>
<text x="{mx:.1f}" y="395" class="sub">Keep edges square through tape-fold glue-up; route chamfer last.</text>

<!-- RIGHT DETAIL: Left side wall with 1/4" dado holding continuous mid-shelf + inset drawer front above -->
<!-- Side wall with dado cut -->
<polygon points="{dx:.1f},{dy:.1f} {dx+tq:.1f},{dy:.1f} {dx+tq:.1f},{dy+1.15*q:.1f} {dx+tq-dq:.1f},{dy+1.15*q:.1f} {dx+tq-dq:.1f},{dy+1.15*q+tq:.1f} {dx+tq:.1f},{dy+1.15*q+tq:.1f} {dx+tq:.1f},{dy+2.35*q:.1f} {dx:.1f},{dy+2.35*q:.1f}" class="stock"/>
<!-- Mid-shelf seated 1/4" into side dado -->
<rect x="{dx+tq-dq:.1f}" y="{dy+1.15*q:.1f}" width="{2.2*q:.1f}" height="{tq:.1f}" class="teal"/>
<!-- Inset drawer front sitting 1/8" above shelf and 1/8" right of side -->
<rect x="{dx+tq+rq:.1f}" y="{dy+0.05*q:.1f}" width="{1.85*q:.1f}" height="{1.10*q-rq:.1f}" class="stock"/>

<!-- Highlight reveal gap -->
<rect x="{dx+tq:.1f}" y="{dy+0.05*q:.1f}" width="{rq:.1f}" height="{1.10*q:.1f}" fill="#315d6a" fill-opacity="0.22"/>
<rect x="{dx+tq:.1f}" y="{dy+1.15*q-rq:.1f}" width="{1.98*q:.1f}" height="{rq:.1f}" fill="#315d6a" fill-opacity="0.22"/>

<text x="{dx+0.38*q:.1f}" y="{dy+0.58*q:.1f}" text-anchor="middle">Side</text>
<text x="{dx+tq+1.0*q:.1f}" y="{dy+0.58*q:.1f}" text-anchor="middle">Inset drawer front</text>
<text x="{dx+tq+1.0*q:.1f}" y="{dy+1.15*q+0.42*q:.1f}" text-anchor="middle">Continuous mid-shelf</text>

<!-- Dado depth callout -->
<path d="M{dx+tq-dq:.1f},{dy+1.15*q+tq+16:.1f} H{dx+tq:.1f} M{dx+tq-dq:.1f},{dy+1.15*q+tq+10:.1f} V{dy+1.15*q+tq+22:.1f} M{dx+tq:.1f},{dy+1.15*q+tq+10:.1f} V{dy+1.15*q+tq+22:.1f}" class="dim"/>
<text x="{dx+tq+12:.1f}" y="{dy+1.15*q+tq+21:.1f}" class="accent-txt">{fmt_in(DADO)}-in dado (bushing jig)</text>

<!-- Reveal callout -->
<path d="M{dx+tq+rq/2:.1f},{dy+0.12*q:.1f} L{dx+tq+rq/2:.1f},{dy-20:.1f} H{dx+tq+1.2*q:.1f}" class="dim"/>
<text x="{dx+tq+1.25*q:.1f}" y="{dy-16:.1f}" class="accent-txt">{fmt_in(REVEAL)}-in uniform shadow reveal</text>

<text x="{dx:.1f}" y="395" class="sub">Faces sit 3/16 in back from the front rim; continuous shelf locks side panels square.</text>
</svg>'''

out2 = RENDERS / "joinery_detail.svg"
out2.write_text(svg2)
print(out2)
