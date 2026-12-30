#!/usr/bin/env python3
"""
Build the illustrated shop guide.

Every dimension and every drawing below is derived from the same constants the
OpenSCAD model uses, so the guide can't drift from the design. Renders are
downscaled and inlined as data URIs -- the published page has to be
self-contained.

    python3 lib/guide.py             ->  projects/wine-rack/guide.html
    python3 lib/guide.py documents   ->  projects/document-unit/guide.html

Both pieces come out of one OpenSCAD model, so they come out of one generator
too -- the joinery is identical and only the cell proportions differ.  For the
same reason both guides share illustrations: the jig drawings live under lib/,
and the joinery renders live with the wine rack because that is where they were
made, not because they only apply there.  img() searches for a name across all
of those directories rather than encoding which piece owns which picture.
"""
import base64
import io
import math
import os
import sys
from fractions import Fraction

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- which piece
PIECE = sys.argv[1] if len(sys.argv) > 1 else "winerack"
PIECES = {
    "winerack":  dict(open_w=4.0,  open_h=4.0,  rows=6, depth=9.00, legs=True,
                      board_len=84.0, end_trim=0.5,
                      title="Mid-century wine rack",
                      lede="Build notes and drawings for a twelve-bottle rack "
                           "in walnut or cherry, with splayed legs.",
                      stock="4/4 walnut, ~9-1/2 in ripped to 9 in",
                      hero="renders/beauty_walnut.png"),
    "documents": dict(open_w=12.0, open_h=3.5,  rows=5, depth=11.0, legs=False,
                      board_len=96.0, end_trim=1.0,
                      title="Document unit",
                      lede="Build notes and drawings for a pine unit with ten "
                           "compartments for letter and A4 folders.",
                      stock="1x12 pine, ripped to 11 in",
                      hero="renders/beauty_documents.png"),
}
if PIECE not in PIECES:
    raise SystemExit("piece must be one of: " + ", ".join(PIECES))
P = PIECES[PIECE]
DOCS = (PIECE == "documents")
PROJECT = "document-unit" if DOCS else "wine-rack"

# Where img() looks, in order.  Both guides share illustrations, and now that
# each project owns its renders/ the short names collide on purpose --
# exploded.png exists for both pieces.  So: this piece first, then the wine rack
# as the fallback (the joinery drawings were all made there), then lib for the
# jigs.  No unrelated project directories are searched, so a same-named render
# from another project cannot shadow one of these guide assets.
IMG_ROOTS = [
    "projects/%s/renders" % PROJECT,
    "projects/wine-rack/renders",
    "lib/renders",
]

# ---------------------------------------------------------------- model facts
T          = 0.75
DEPTH      = P["depth"]
OPENING_W  = P["open_w"]
OPENING_H  = P["open_h"]
COLS, ROWS = 2, P["rows"]
DADO       = 0.25
DADO_DIV   = 0.1875
BIT_D      = 0.50
LAP_DEPTH  = DEPTH / 2
LAP_STOP   = LAP_DEPTH + BIT_D / 2   # clears the 1/2" bit's corner radius inside the hidden crossing core
LEG_LENGTH = 10.0
LEG_TILT   = 10.0
# shop-made hand-planed walnut legs (mounted on compact ~2" angled steel plates)
SQ_TOP   = 1.3125   # 1-5/16" top across flats
SQ_BOT   = 0.75     # 3/4" foot across flats
SQ_SPLAY = 10.0

W = COLS * OPENING_W + (COLS + 1) * T
H = ROWS * OPENING_H + (ROWS + 1) * T
hz = lambda j: j * (OPENING_H + T)

STILE_LEN  = H
HORIZ_LEN  = W - 2 * T + 2 * DADO
DIV_Z0     = hz(0) + T - DADO_DIV
DIV_LEN    = hz(ROWS) + DADO_DIV - DIV_Z0
DIV_SLOTS  = [hz(j) - DIV_Z0 for j in range(1, ROWS)]
STILE_DADO = [hz(j) for j in range(ROWS + 1)]
SHELF_SLOT_X = (T - DADO)
SLOT_FROM_END = W / 2 - T / 2 - SHELF_SLOT_X

PARTS_LEN = 2 * STILE_LEN + (ROWS + 1) * HORIZ_LEN + DIV_LEN
MATERIAL_FT = PARTS_LEN / 12 * 1.35 + 2      # parts, waste, test offcuts

LEG_RISE  = LEG_LENGTH * math.cos(math.radians(LEG_TILT)) + 0.325
OVERALL_H = H + (LEG_RISE if P["legs"] else 0.0)


def frac(x, denom=16):
    """2.1875 -> '2-3/16'.  Shop notation, not decimals."""
    f = Fraction(x).limit_denominator(denom)
    whole, rem = divmod(f, 1)
    if rem == 0:
        return str(int(whole))
    if whole == 0:
        return f"{rem.numerator}/{rem.denominator}"
    return f"{int(whole)}-{rem.numerator}/{rem.denominator}"


# ---------------------------------------------------------------- images
def find_img(rel):
    """Resolve "renders/jigs/dado.png" against every project's renders/ dir.

    Fails loudly.  A missing illustration used to sail through as a broken
    <img> in the published page, which is exactly the sort of thing nobody
    notices until they are standing at the bench.
    """
    tail = rel[len("renders/"):] if rel.startswith("renders/") else rel
    for root in IMG_ROOTS:
        path = os.path.join(ROOT, root, tail)
        if os.path.exists(path):
            return path
    raise SystemExit(
        "guide: no such render %r -- looked in %s"
        % (tail, ", ".join(IMG_ROOTS))
    )


def img(rel, width=900, quality=78):
    im = Image.open(find_img(rel)).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/jpeg;base64,{b64}"


# ---------------------------------------------------------------- drawings
def svg_stile():
    """The stile lying flat, as you actually rout it, with the seven housings
    dimensioned from the bottom end."""
    s = 25.0
    pad_l, pad_t, pad_b, pad_r = 16, 26, 78, 22
    bw, bh = STILE_LEN * s, DEPTH * s
    ww, hh = bw + pad_l + pad_r, bh + pad_t + pad_b
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Stile laid flat showing seven housing positions">']
    o.append(f'<rect class="wp" x="{pad_l}" y="{pad_t}" width="{bw:.1f}" height="{bh:.1f}"/>')
    for i, p in enumerate(STILE_DADO):
        x = pad_l + p * s
        cls = "cut end" if i in (0, len(STILE_DADO) - 1) else "cut"
        o.append(f'<rect class="{cls}" x="{x:.1f}" y="{pad_t}" '
                 f'width="{T*s:.1f}" height="{bh:.1f}"/>')
    # dimension line
    dy = pad_t + bh + 22
    o.append(f'<line class="dim" x1="{pad_l}" y1="{dy}" x2="{pad_l+bw:.1f}" y2="{dy}"/>')
    for i, p in enumerate(STILE_DADO):
        x = pad_l + p * s
        o.append(f'<line class="tick" x1="{x:.1f}" y1="{dy-5}" x2="{x:.1f}" y2="{dy+5}"/>')
        o.append(f'<text class="num" x="{x:.1f}" y="{dy+21}" text-anchor="middle">'
                 f'{frac(p)}</text>')
    o.append(f'<text class="lbl" x="{pad_l}" y="{pad_t-10}">BOTTOM END</text>')
    o.append(f'<text class="lbl end-lbl" x="{pad_l+bw:.1f}" y="{pad_t-10}" '
             f'text-anchor="end">TOP END</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{dy+38}">'
             f'the two brass housings run off the ends &mdash; those are rabbets</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_slots():
    """Which edge each lap slot enters from -- the one thing that will not
    assemble if you get it backwards."""
    s = 17.0
    pad, gap, lblw = 16, 46, 96
    sh_w, sh_h = HORIZ_LEN * s, DEPTH * s
    dv_w, dv_h = DIV_LEN * s, DEPTH * s
    ww = lblw + max(sh_w, dv_w) + pad * 2
    hh = pad + sh_h + gap + dv_h + pad + 26
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Shelf and divider showing which edge each slot enters from">']

    def board(x0, y0, w, h, name, size):
        o.append(f'<rect class="wp" x="{x0}" y="{y0}" width="{w:.1f}" height="{h:.1f}"/>')
        o.append(f'<text class="lbl" x="{x0-10}" y="{y0+h/2-4}" text-anchor="end">{name}</text>')
        o.append(f'<text class="note" x="{x0-10}" y="{y0+h/2+11}" text-anchor="end">{size}</text>')
        o.append(f'<text class="edge" x="{x0+w/2:.1f}" y="{y0-7}" text-anchor="middle">BACK EDGE</text>')
        o.append(f'<text class="edge front" x="{x0+w/2:.1f}" y="{y0+h+15}" '
                 f'text-anchor="middle">FRONT EDGE</text>')

    # shelf: slot enters from the BACK edge
    x0, y0 = lblw, pad + 12
    board(x0, y0, sh_w, sh_h, "SHELF &times;5", f'{frac(HORIZ_LEN)}" long')
    sx = x0 + (SLOT_FROM_END) * s
    o.append(f'<rect class="cut" x="{sx:.1f}" y="{y0}" width="{T*s:.1f}" '
             f'height="{LAP_DEPTH*s:.1f}"/>')
    o.append(f'<path class="arrow" d="M {sx+T*s/2:.1f} {y0-4} v {LAP_DEPTH*s:.0f}"/>')

    # divider: slots enter from the FRONT edge
    x1, y1 = lblw, pad + sh_h + gap + 12
    board(x1, y1, dv_w, dv_h, "DIVIDER &times;1", f'{frac(DIV_LEN)}" long')
    for p in DIV_SLOTS:
        dx = x1 + p * s
        o.append(f'<rect class="cut" x="{dx:.1f}" y="{y1+dv_h-LAP_DEPTH*s:.1f}" '
                 f'width="{T*s:.1f}" height="{LAP_DEPTH*s:.1f}"/>')
        o.append(f'<path class="arrow" d="M {dx+T*s/2:.1f} {y1+dv_h+4:.1f} '
                 f'v -{LAP_DEPTH*s:.0f}"/>')
    o.append("</svg>")
    return "\n".join(o)


def svg_bushing_jig():
    """Cross-section through the adjustable guide-bushing dado jig (3/4" bronze
    bushing + 1/2" straight bit).  Unlike a top-bearing pattern bit, the bushing
    rides the rails independently of plunge depth, so the same jig handles both
    shallow housings and stepped through-cuts."""
    S = 88.0
    pad = 26
    wp_w = 6.0
    bit = BIT_D
    bush = 0.75
    gap = T + bush - bit          # 1.00" gap for 3/4" stock with 3/4" bushing & 1/2" bit
    tpl = 0.75
    base_t = 0.28
    bush_h = 0.34

    ww = wp_w * S + pad * 2
    gx0 = pad + (wp_w * S - gap * S) / 2
    # Workpiece housing sits inset by (bush - bit)/2 = 1/8" from each rail
    off = (bush - bit) / 2
    hx0 = gx0 + off * S
    y_wp = pad + 150
    y_tpl = y_wp - tpl * S
    y_base = y_tpl - base_t * S
    hh = y_wp + T * S + pad + 34

    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Cross-section of an adjustable guide-bushing dado jig">']
    # workpiece with the housing cut into it
    o.append(f'<path class="wp" d="M {pad} {y_wp} H {hx0:.1f} V {y_wp + DADO*S:.1f} '
             f'H {hx0 + T*S:.1f} V {y_wp} H {pad + wp_w*S:.1f} '
             f'V {y_wp + T*S:.1f} H {pad} Z"/>')
    # MDF rails either side of the bushing gap
    for x0, x1 in ((pad, gx0), (gx0 + gap * S, pad + wp_w * S)):
        o.append(f'<rect class="tpl" x="{x0:.1f}" y="{y_tpl:.1f}" '
                 f'width="{x1-x0:.1f}" height="{tpl*S:.1f}"/>')
    # router base sitting on top of the rails (shown on Pass 1, bushing against left rail)
    bx = gx0 + bush * S / 2
    o.append(f'<rect class="rtr" x="{bx - 2.4*S:.1f}" y="{y_base:.1f}" '
             f'width="{4.8*S:.1f}" height="{base_t*S:.1f}"/>')
    # 1/2" shank
    o.append(f'<rect class="shank" x="{bx - 0.25*S:.1f}" y="{pad}" '
             f'width="{0.50*S:.1f}" height="{y_base - pad:.1f}"/>')
    # 3/4" bronze guide bushing collar riding the left rail
    o.append(f'<rect class="bearing" x="{gx0:.1f}" y="{y_tpl:.1f}" '
             f'width="{bush*S:.1f}" height="{bush_h*S:.1f}"/>')
    # 1/2" straight cutter reaching into the workpiece
    o.append(f'<rect class="cutter" x="{hx0:.1f}" y="{y_tpl + bush_h*S:.1f}" '
             f'width="{bit*S:.1f}" height="{y_wp + DADO*S - y_tpl - bush_h*S:.1f}"/>')
    # dimension across the housing
    dy = y_wp + T * S + 22
    o.append(f'<line class="dim" x1="{hx0:.1f}" y1="{dy}" x2="{hx0+T*S:.1f}" y2="{dy}"/>')
    for x in (hx0, hx0 + T * S):
        o.append(f'<line class="tick" x1="{x:.1f}" y1="{dy-5}" x2="{x:.1f}" y2="{dy+5}"/>')
    o.append(f'<text class="num" x="{hx0 + T*S/2:.1f}" y="{dy+20}" text-anchor="middle">'
             f'housing = stock ({frac(T)}") &middot; rail gap = stock + 1/4"</text>')
    # labels
    o.append(f'<text class="lbl" x="{pad+6}" y="{y_base - 9:.1f}">ROUTER BASE</text>')
    o.append(f'<text class="edge" x="{pad+6}" y="{y_tpl + tpl*S/2 + 4:.1f}">3/4" MDF RAIL</text>')
    o.append(f'<text class="edge" x="{pad+6}" y="{y_wp + T*S/2 + 4:.1f}">WORKPIECE</text>')
    o.append(f'<text class="note" x="{bx + 0.34*S:.1f}" y="{pad + 26:.1f}">1/2" straight bit</text>')
    o.append(f'<text class="warn" x="{ww - 10:.0f}" y="{y_tpl + 16:.1f}" '
             f'text-anchor="end">3/4" bushing rides rail; depth steps freely</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_pattern_bit():
    """Cross-section through a pattern-bit template jig.  The mechanism lives
    inside the slot where no photograph or 3D view can show it."""
    S = 88.0                      # px per inch
    pad = 26
    wp_w = 6.0
    gap = T                       # the whole point: gap == housing width
    bit = 0.5
    tpl = 0.75
    base_t = 0.28
    bear_h = 0.30

    ww = wp_w*S + pad*2
    gx0 = pad + (wp_w*S - gap*S)/2
    y_wp = pad + 150              # top of workpiece
    y_tpl = y_wp - tpl*S          # top of template
    y_base = y_tpl - base_t*S
    hh = y_wp + T*S + pad + 34

    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Cross-section of a pattern-bit template jig">']
    # workpiece with the housing cut into it
    o.append(f'<path class="wp" d="M {pad} {y_wp} H {gx0:.1f} V {y_wp + DADO*S:.1f} '
             f'H {gx0 + gap*S:.1f} V {y_wp} H {pad + wp_w*S:.1f} '
             f'V {y_wp + T*S:.1f} H {pad} Z"/>')
    # template either side of the gap
    for x0, x1 in ((pad, gx0), (gx0 + gap*S, pad + wp_w*S)):
        o.append(f'<rect class="tpl" x="{x0:.1f}" y="{y_tpl:.1f}" '
                 f'width="{x1-x0:.1f}" height="{tpl*S:.1f}"/>')
    # router base, sitting on top of the template
    bx = gx0 + bit*S/2
    o.append(f'<rect class="rtr" x="{bx - 2.6*S:.1f}" y="{y_base:.1f}" '
             f'width="{5.2*S:.1f}" height="{base_t*S:.1f}"/>')
    # shank -- a different diameter, and it guides nothing
    o.append(f'<rect class="shank" x="{bx - 0.22*S:.1f}" y="{pad}" '
             f'width="{0.44*S:.1f}" height="{y_base - pad:.1f}"/>')
    # cutter, reaching into the work
    o.append(f'<rect class="cutter" x="{gx0:.1f}" y="{y_tpl + bear_h*S:.1f}" '
             f'width="{bit*S:.1f}" height="{y_wp + DADO*S - y_tpl - bear_h*S:.1f}"/>')
    # the bearing -- SAME width as the cutter
    o.append(f'<rect class="bearing" x="{gx0:.1f}" y="{y_tpl:.1f}" '
             f'width="{bit*S:.1f}" height="{bear_h*S:.1f}"/>')
    # dimension across the gap
    dy = y_wp + T*S + 22
    o.append(f'<line class="dim" x1="{gx0:.1f}" y1="{dy}" x2="{gx0+gap*S:.1f}" y2="{dy}"/>')
    for x in (gx0, gx0+gap*S):
        o.append(f'<line class="tick" x1="{x:.1f}" y1="{dy-5}" x2="{x:.1f}" y2="{dy+5}"/>')
    o.append(f'<text class="num" x="{gx0 + gap*S/2:.1f}" y="{dy+20}" text-anchor="middle">'
             f'gap = housing width = {frac(T)}"</text>')
    # labels
    o.append(f'<text class="lbl" x="{pad+6}" y="{y_base - 9:.1f}">ROUTER BASE</text>')
    o.append(f'<text class="edge" x="{pad+6}" y="{y_tpl + tpl*S/2 + 4:.1f}">TEMPLATE</text>')
    o.append(f'<text class="edge" x="{pad+6}" y="{y_wp + T*S/2 + 4:.1f}">WORKPIECE</text>')
    o.append(f'<text class="note" x="{bx + 0.32*S:.1f}" y="{pad + 26:.1f}">shank &mdash; '
             f'guides nothing</text>')
    o.append(f'<text class="warn" x="{ww - 10:.0f}" y="{y_tpl + 16:.1f}" '
             f'text-anchor="end">bearing &Oslash; = cutter &Oslash;, so zero offset</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_scandi_leg():
    """Shop-made walnut leg: elevation showing the continuous four-face taper
    (1-5/16" -> 3/4", 9/32" per face) with square 90-deg top for hanger bolt,
    plus plan showing the optional 29% octagonal corner facets."""
    S = 34.0
    pad_l, pad_t = 92, 44
    LH = LEG_LENGTH * S
    top_w, bot_w = SQ_TOP * S, SQ_BOT * S
    inset = (top_w - bot_w) / 2
    taper_face = (SQ_TOP - SQ_BOT) / 2
    x0, y0 = pad_l, pad_t
    plan_x, plan_y = pad_l + top_w + 185, pad_t + 30
    ww, hh = plan_x + top_w + 165, y0 + LH + 62

    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Shop-made tapered walnut leg, elevation and octagonal plan">']
    # elevation: symmetric four-face taper from 1-5/16" down to 3/4"
    o.append(f'<path class="wp" d="M {x0} {y0} H {x0+top_w:.1f} '
             f'L {x0+top_w-inset:.1f} {y0+LH:.1f} '
             f'H {x0+inset:.1f} Z"/>')
    # subtle dashed facet lines showing octagonal corner planes
    f_top = top_w * 0.293
    f_bot = bot_w * 0.293
    o.append(f'<line x1="{x0+f_top:.1f}" y1="{y0}" x2="{x0+inset+f_bot:.1f}" y2="{y0+LH:.1f}" '
             f'style="stroke:var(--accent);stroke-width:1.1;stroke-dasharray:4 3"/>')
    o.append(f'<line x1="{x0+top_w-f_top:.1f}" y1="{y0}" x2="{x0+top_w-inset-f_bot:.1f}" y2="{y0+LH:.1f}" '
             f'style="stroke:var(--accent);stroke-width:1.1;stroke-dasharray:4 3"/>')
    # hanger bolt stud centered at the square 90-deg top shoulder
    bx = x0 + top_w / 2
    o.append(f'<line x1="{bx:.1f}" y1="{y0}" x2="{bx:.1f}" y2="{y0-18}" '
             f'stroke="var(--accent)" stroke-width="3"/>')
    o.append(f'<text class="edge" x="{x0-8}" y="{y0+10:.1f}" text-anchor="end">'
             f'90&deg; SQUARE TOP</text>')
    o.append(f'<text class="note" x="{x0-8}" y="{y0+23:.1f}" text-anchor="end">'
             f'plate sets {SQ_SPLAY:.0f}&ndash;12&deg; splay</text>')
    o.append(f'<text class="edge front" x="{x0+top_w+10:.1f}" y="{y0+LH*0.52:.1f}">'
             f'4-FACE TAPER</text>')
    o.append(f'<text class="note" x="{x0+top_w+10:.1f}" y="{y0+LH*0.52+14:.1f}">'
             f'{frac(taper_face)}" per face (No. 4 plane)</text>')
    o.append(f'<text class="note" x="{x0+top_w+10:.1f}" y="{y0+LH*0.52+28:.1f}">'
             f'then plane 4 corners octagonal</text>')

    # dimensions
    dy = y0 - 28
    o.append(f'<line class="dim" x1="{x0}" y1="{dy}" x2="{x0+top_w:.1f}" y2="{dy}"/>')
    o.append(f'<text class="num" x="{bx:.1f}" y="{dy-6}" text-anchor="middle">'
             f'{frac(SQ_TOP)}"</text>')
    fy = y0 + LH + 20
    o.append(f'<line class="dim" x1="{x0+inset:.1f}" y1="{fy}" x2="{x0+top_w-inset:.1f}" y2="{fy}"/>')
    o.append(f'<text class="num" x="{bx:.1f}" y="{fy+17}" text-anchor="middle">'
             f'{frac(SQ_BOT)}"</text>')
    lx = x0 - 66
    o.append(f'<line class="dim" x1="{lx}" y1="{y0}" x2="{lx}" y2="{y0+LH:.1f}"/>')
    o.append(f'<text class="num" x="{lx-6}" y="{y0+LH/2:.1f}" text-anchor="end">'
             f'{frac(LEG_LENGTH)}"</text>')

    # plan at the top of the leg, showing square blank + 29% octagonal corner cuts + foot
    o.append(f'<rect class="wp" x="{plan_x}" y="{plan_y}" '
             f'width="{top_w:.1f}" height="{top_w:.1f}"/>')
    # octagon polygon inscribed in top square
    c = f_top
    pts = [
        (plan_x + c, plan_y), (plan_x + top_w - c, plan_y),
        (plan_x + top_w, plan_y + c), (plan_x + top_w, plan_y + top_w - c),
        (plan_x + top_w - c, plan_y + top_w), (plan_x + c, plan_y + top_w),
        (plan_x, plan_y + top_w - c), (plan_x, plan_y + c),
    ]
    pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    o.append(f'<polygon points="{pts_str}" fill="none" stroke="var(--accent)" stroke-width="1.6"/>')
    o.append(f'<rect x="{plan_x+inset:.1f}" y="{plan_y+inset:.1f}" '
             f'width="{bot_w:.1f}" height="{bot_w:.1f}" fill="none" '
             f'stroke="var(--ink)" stroke-opacity=".4" stroke-dasharray="3 2"/>')
    o.append(f'<circle cx="{plan_x+top_w/2:.1f}" cy="{plan_y+top_w/2:.1f}" '
             f'r="3.5" fill="var(--accent)"/>')
    o.append(f'<text class="lbl" x="{plan_x}" y="{plan_y-32}">PLAN (TOP &amp; FOOT)</text>')
    o.append(f'<text class="note" x="{plan_x}" y="{plan_y-14}">'
             f'top: {frac(SQ_TOP)}" · foot: {frac(SQ_BOT)}"</text>')
    o.append(f'<text class="note" x="{plan_x}" y="{plan_y+top_w+24:.1f}">'
             f'octagon: mark 3/8" in at top,</text>')
    o.append(f'<text class="note" x="{plan_x}" y="{plan_y+top_w+38:.1f}">'
             f'7/32" at foot, plane corners flat</text>')
    o.append(f'<text class="note" x="{plan_x}" y="{plan_y+top_w+54:.1f}">'
             f'centred 5/16" or M8 hanger bolt</text>')
    o.append("</svg>")
    return "\n".join(o)


BOARD_LEN = P["board_len"]
KERF      = 0.125
END_TRIM  = P["end_trim"]       # squared off each end before anything else


def pack_boards():
    """First-fit-decreasing onto the stock boards.  Not optimal in general, but
    it matches what you actually do at the bench: cut the longest parts first."""
    parts = ([("stile", STILE_LEN)] * 2
             + [("shelf/rail", HORIZ_LEN)] * (ROWS + 1)
             + [("divider", DIV_LEN)])
    parts.sort(key=lambda t: -t[1])
    boards = []
    for name, ln in parts:
        for b in boards:
            if b["free"] >= ln + KERF:
                b["parts"].append((name, ln)); b["free"] -= ln + KERF; break
        else:
            boards.append({"parts": [(name, ln)],
                           "free": BOARD_LEN - 2 * END_TRIM - ln - KERF})
    return boards


def svg_rip_tracksaw():
    """Ripping every blank to one uniform width with a track saw.  Plan view.
    The guide rail sits on the keeper side with its splinter strip directly on
    the cut line -- zero blade-to-shoe offset math.  Two identical spacer sticks
    between the straightened reference edge and the back of the rail lock the
    same width across every blank."""
    S = 21.0
    RAIL_W = 7.3       # Makita guide rail width (~186 mm)
    BL  = 24.0         # rough blank length shown
    BW  = DEPTH + 0.35 # board before final rip
    pad_l, pad_t, pad_b, pad_r = 30, 72, 92, 168
    bw, bh = BL * S, BW * S
    ww, hh = bw + pad_l + pad_r, bh + pad_t + pad_b
    y0 = pad_t                      # top of board = waste side
    yref = pad_t + bh               # bottom = straightened reference edge
    ycut = yref - DEPTH * S         # splinter strip / cut line
    yrail_bot = ycut + RAIL_W * S   # back edge of the track

    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Ripping to uniform width with a track saw and spacer sticks">']
    o.append(f'<rect class="wp" x="{pad_l}" y="{y0}" width="{bw:.1f}" height="{bh:.1f}"/>')

    # waste strip above the cut
    o.append(f'<rect class="cut" x="{pad_l}" y="{y0}" width="{bw:.1f}" '
             f'height="{ycut-y0:.1f}"/>')
    o.append(f'<text class="lbl" x="{pad_l+bw-4:.1f}" y="{ycut-8:.1f}" '
             f'text-anchor="end">WASTE &#8212; save for thickness test-fit</text>')

    # track saw guide rail on the keeper side
    o.append(f'<rect x="{pad_l-18:.1f}" y="{ycut:.1f}" width="{bw+36:.1f}" '
             f'height="{RAIL_W*S:.1f}" style="fill:var(--accent);fill-opacity:.22;'
             f'stroke:var(--accent);stroke-width:1.4"/>')
    o.append(f'<text class="lbl" x="{pad_l+10:.1f}" y="{ycut+RAIL_W*S/2+4:.1f}">'
             f'TRACK SAW GUIDE RAIL (good face UP &middot; 2 mm score pass first)</text>')

    # splinter strip / cut line
    o.append(f'<line x1="{pad_l-18:.1f}" y1="{ycut:.1f}" x2="{pad_l+bw+18:.1f}" '
             f'y2="{ycut:.1f}" style="stroke:var(--warning);stroke-width:2.4;'
             f'stroke-dasharray:9 5"/>')
    o.append(f'<text class="warn" x="{pad_l+8:.1f}" y="{ycut-8:.1f}">'
             f'splinter strip = cut line</text>')

    # spacer sticks between straightened reference edge and back edge of rail
    for sx in (pad_l + bw * 0.25, pad_l + bw * 0.72):
        o.append(f'<rect x="{sx:.1f}" y="{yrail_bot:.1f}" width="16" '
                 f'height="{yref-yrail_bot:.1f}" style="fill:none;'
                 f'stroke:var(--ink);stroke-width:1.4;stroke-dasharray:5 3"/>')
    o.append(f'<text class="lbl" x="{pad_l+bw/2:.1f}" y="{(yrail_bot+yref)/2+4:.1f}" '
             f'text-anchor="middle">TWO IDENTICAL SPACER STICKS</text>')

    # straightened reference edge
    o.append(f'<line x1="{pad_l:.1f}" y1="{yref:.1f}" x2="{pad_l+bw:.1f}" '
             f'y2="{yref:.1f}" style="stroke:var(--ink);stroke-width:3"/>')
    o.append(f'<text class="lbl" x="{pad_l:.1f}" y="{yref+18:.1f}">'
             f'REFERENCE EDGE &#8212; straight-lined first; everything gauges from here</text>')

    # dimensions on the right
    dx = pad_l + bw + 26
    o.append(f'<path class="arrow" d="M {dx-4} {ycut:.1f} v {yref-ycut:.1f}"/>')
    o.append(f'<text class="dim" x="{dx+2:.1f}" y="{(ycut+yref)/2+4:.1f}">'
             f'final width ({frac(DEPTH)}")</text>')

    o.append(f'<text class="note" x="{pad_l}" y="{hh-40}">Cut the spacer sticks once to '
             f'(final width &#8722; rail width), then use the same two sticks on every blank.</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-24}">Support the rail past both ends '
             f'with caliper-matched scraps over a flat sacrificial backer.</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-8}">Keep rough blanks under ~36" so '
             f'a 55" rail has full lead-in and lead-out on every rip.</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_rip():
    """Ripping to width with a circular saw and a clamped straightedge.  Plan
    view.  The straightedge goes on the KEEPER side -- put it on the waste side
    of a 1/4-inch trim and there is nothing to clamp it to."""
    S = 21.0
    OFF = 1.5          # illustrative blade-to-shoe-edge offset
    BL  = 24.0         # board length shown
    BW  = DEPTH + 0.25 # board before the final rip
    pad_l, pad_t, pad_b, pad_r = 30, 150, 106, 168
    bw, bh = BL * S, BW * S
    ww, hh = bw + pad_l + pad_r, bh + pad_t + pad_b
    y0 = pad_t                      # top of board  = waste side
    yref = pad_t + bh               # bottom        = straightened edge
    ycut = yref - DEPTH * S         # where the blade runs
    yse  = ycut + OFF * S           # straightedge face (below the cut)

    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Ripping to width with a circular saw against a clamped '
         f'straightedge">']
    o.append(f'<rect class="wp" x="{pad_l}" y="{y0}" width="{bw:.1f}" height="{bh:.1f}"/>')

    # waste strip above the cut
    o.append(f'<rect class="cut" x="{pad_l}" y="{y0}" width="{bw:.1f}" '
             f'height="{ycut-y0:.1f}"/>')
    o.append(f'<text class="lbl" x="{pad_l+bw-4:.1f}" y="{ycut-7:.1f}" '
             f'text-anchor="end">WASTE &#8212; a sixteenth or two</text>')

    # saw shoe, riding the straightedge, mostly supported on the keeper
    shoe_h = 5.6 * S
    o.append(f'<rect x="{pad_l+bw*0.42:.1f}" y="{yse-shoe_h:.1f}" width="{7.2*S:.1f}" '
             f'height="{shoe_h:.1f}" style="fill:var(--ink);fill-opacity:.07;'
             f'stroke:var(--ink);stroke-opacity:.45;stroke-width:1;'
             f'stroke-dasharray:4 3"/>')
    o.append(f'<text class="lbl" x="{pad_l+bw*0.42+10:.1f}" y="{yse-shoe_h+15:.1f}">'
             f'SAW SHOE &#8212; its edge slides along the straightedge</text>')

    # the cut line
    o.append(f'<line x1="{pad_l:.1f}" y1="{ycut:.1f}" x2="{pad_l+bw:.1f}" '
             f'y2="{ycut:.1f}" style="stroke:var(--warning);stroke-width:2.2;'
             f'stroke-dasharray:9 5"/>')
    o.append(f'<text class="warn" x="{pad_l+8:.1f}" y="{ycut-7:.1f}">'
             f'blade cuts here</text>')

    # the straightedge
    se_h = 11
    o.append(f'<rect x="{pad_l-6:.1f}" y="{yse:.1f}" width="{bw+12:.1f}" '
             f'height="{se_h}" style="fill:var(--accent);fill-opacity:.55;'
             f'stroke:var(--ink);stroke-opacity:.5;stroke-width:1"/>')
    o.append(f'<text class="lbl" x="{pad_l:.1f}" y="{yse+se_h+16:.1f}">'
             f'STRAIGHTEDGE</text>')

    # clamps at each end
    for cx in (pad_l + 26, pad_l + bw - 46):
        o.append(f'<rect x="{cx:.1f}" y="{yse-9:.1f}" width="20" height="{se_h+18}" '
                 f'style="fill:var(--warning);fill-opacity:.85"/>')
    o.append(f'<text class="lbl" x="{pad_l+26:.1f}" y="{yse-16:.1f}">CLAMP</text>')

    # spacer sticks, reference edge -> straightedge
    for sx in (pad_l + bw*0.30, pad_l + bw*0.70):
        o.append(f'<rect x="{sx:.1f}" y="{yse+se_h:.1f}" width="14" '
                 f'height="{yref-yse-se_h:.1f}" style="fill:none;'
                 f'stroke:var(--ink);stroke-width:1.4;stroke-dasharray:5 3"/>')
    o.append(f'<text class="lbl" x="{pad_l+bw/2:.1f}" y="{(yse+yref)/2:.1f}" '
             f'text-anchor="middle">SPACER STICKS &#8212; one at each end, '
             f'the same two on every board</text>')

    # the reference edge
    o.append(f'<line x1="{pad_l:.1f}" y1="{yref:.1f}" x2="{pad_l+bw:.1f}" '
             f'y2="{yref:.1f}" style="stroke:var(--ink);stroke-width:3"/>')
    o.append(f'<text class="lbl" x="{pad_l:.1f}" y="{yref+18:.1f}">'
             f'REFERENCE EDGE &#8212; straightened first; everything measures from it</text>')

    # dimensions on the right
    dx = pad_l + bw + 8
    o.append(f'<path class="arrow" d="M {dx-4} {yse:.1f} v {yref-yse:.1f}"/>')
    o.append(f'<text class="dim" x="{dx:.1f}" y="{(yse+yref)/2+4:.1f}">'
             f'spacer = width &#8722; offset</text>')
    o.append(f'<path class="arrow" d="M {dx-4} {ycut:.1f} v {yse-ycut:.1f}"/>')
    o.append(f'<text class="dim" x="{dx:.1f}" y="{(ycut+yse)/2+4:.1f}">offset</text>')

    o.append(f'<text class="note" x="{pad_l}" y="{hh-42}">Offset = blade to the '
             f'edge of the shoe. Measure it once on scrap and write it on the saw.</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-26}">Straightedge on the '
             f'KEEPER side: trimming a sixteenth leaves no waste to clamp to.</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-10}">The straightedge is the '
             f'4&#8243; MDF strip cut for the mitre saw fence &#8212; factory edge '
             f'toward the saw.</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_roughcut():
    """First-cut rough breakdown map for 2 x 7 ft (84 in) boards before ripping.
    Shows the exact cumulative tape marks from the clean left end so every blank
    stays under ~30 in for the 55 in track saw rail. Board 2 keeps ~4 in of
    spare/defect allowance inside the middle 23-1/2 in blank (9-3/4 + ~4 junk +
    9-3/4) so the two horizontals straddle a mid-board defect cleanly."""
    S = 9.2
    pad_l, pad_t, row_h, gap = 78, 44, 46, 52
    rough_boards = [
        [
            ("stile 1", 29.75, "→ 29-1/4\"", None),
            ("stile 2", 29.75, "→ 29-1/4\"", None),
            ("2 horiz.", 19.50, "→ 2×9-1/4\"", None),
        ],
        [
            ("divider", 28.625, "→ 28-1/8\"", None),
            ("2 horiz. + junk", 23.50, "9-3/4 + ~4 junk + 9-3/4", (9.75, 4.0)),
            ("3 horiz.", 29.00, "→ 3×9-1/4\"", None),
        ],
    ]
    ww = pad_l + BOARD_LEN * S + 70
    hh = pad_t + len(rough_boards) * (row_h + gap) + 26
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Rough crosscut breakdown for two 7-foot boards before ripping">']
    o.append(f'<text class="note" x="{pad_l}" y="16">Hook tape at clean left end (0&Prime;) '
             f'&mdash; dashed lines mark the 3 rough crosscuts per board (~1/8&Prime; kerf)</text>')
    for i, parts in enumerate(rough_boards):
        y = pad_t + i * (row_h + gap)
        o.append(f'<rect class="wp" x="{pad_l}" y="{y}" '
                 f'width="{BOARD_LEN*S:.1f}" height="{row_h}"/>')
        o.append(f'<text class="lbl" x="{pad_l-10}" y="{y+row_h/2+4}" '
                 f'text-anchor="end">BOARD {i+1}</text>')
        pos = 0.0
        for name, ln, sub, defect in parts:
            x = pad_l + pos * S
            o.append(f'<rect class="cut" x="{x:.1f}" y="{y}" '
                     f'width="{ln*S:.1f}" height="{row_h}"/>')
            if defect is not None:
                d_off, d_w = defect
                dx = x + d_off * S
                o.append(f'<rect x="{dx:.1f}" y="{y}" width="{d_w*S:.1f}" height="{row_h}" '
                         f'style="fill:var(--warning);fill-opacity:.28;stroke:var(--warning);'
                         f'stroke-width:1;stroke-dasharray:3 2"/>')
            cx = x + ln * S / 2
            o.append(f'<text class="num" x="{cx:.1f}" y="{y+row_h/2-4}" '
                     f'text-anchor="middle">{frac(ln)}" {name}</text>')
            o.append(f'<text class="note" x="{cx:.1f}" y="{y+row_h/2+11}" '
                     f'text-anchor="middle">{sub}</text>')
            cut_pos = pos + ln
            cx_cut = pad_l + cut_pos * S
            # dashed rough cut line + cumulative tape mark above
            o.append(f'<line x1="{cx_cut:.1f}" y1="{y-8}" x2="{cx_cut:.1f}" y2="{y+row_h+6}" '
                     f'style="stroke:var(--warning);stroke-width:2;stroke-dasharray:5 3"/>')
            o.append(f'<text class="warn" x="{cx_cut:.1f}" y="{y-12}" '
                     f'text-anchor="middle">{frac(cut_pos)}"</text>')
            pos = cut_pos + KERF
        spare = BOARD_LEN - pos + KERF
        if spare > 1.5:
            sx = pad_l + (pos - KERF) * S
            sw = spare * S
            if sw >= 42:
                o.append(f'<text class="note" x="{sx + sw/2:.1f}" y="{y+row_h/2-2}" '
                         f'text-anchor="middle">~{frac(spare,8)}"</text>')
                o.append(f'<text class="note" x="{sx + sw/2:.1f}" y="{y+row_h/2+11}" '
                         f'text-anchor="middle">spare</text>')
            else:
                rx = pad_l + BOARD_LEN * S + 8
                o.append(f'<text class="note" x="{rx:.1f}" y="{y+row_h/2-2}" '
                         f'text-anchor="start">~{frac(spare,8)}"</text>')
                o.append(f'<text class="note" x="{rx:.1f}" y="{y+row_h/2+11}" '
                         f'text-anchor="start">spare</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-10}">'
             f'Each blank stays under 30&Prime; for easy ripping on a 55&Prime; rail; '
             f'cut the two Board 2 middle horizontals from either side of the ~4&Prime; junk zone in Step 2.'
             f'</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_cutlayout():
    """Where every part comes from.  Cutting to a plan rather than to the next
    free bit of board is most of the difference between three boards and four."""
    S = 9.2
    pad_l, pad_t, row_h, gap = 78, 34, 40, 20
    boards = pack_boards()
    ww = pad_l + BOARD_LEN * S + 96
    hh = pad_t + len(boards) * (row_h + gap) + 38
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Cutting layout across {len(boards)} boards">']
    for i, b in enumerate(boards):
        y = pad_t + i * (row_h + gap)
        o.append(f'<rect class="wp" x="{pad_l}" y="{y}" '
                 f'width="{BOARD_LEN*S:.1f}" height="{row_h}"/>')
        o.append(f'<text class="lbl" x="{pad_l-10}" y="{y+row_h/2+4}" '
                 f'text-anchor="end">BOARD {i+1}</text>')
        x = pad_l + END_TRIM * S
        for name, ln in b["parts"]:
            o.append(f'<rect class="cut" x="{x:.1f}" y="{y}" '
                     f'width="{ln*S:.1f}" height="{row_h}"/>')
            o.append(f'<text class="num" x="{x + ln*S/2:.1f}" y="{y+row_h/2-2}" '
                     f'text-anchor="middle">{frac(ln)}"</text>')
            o.append(f'<text class="note" x="{x + ln*S/2:.1f}" y="{y+row_h/2+11}" '
                     f'text-anchor="middle">{name}</text>')
            x += (ln + KERF) * S
        spare = pad_l + (BOARD_LEN - END_TRIM) * S - x
        if spare > 26:
            o.append(f'<text class="note" x="{x + spare/2:.1f}" y="{y+row_h/2+4}" '
                     f'text-anchor="middle">{frac(spare/S)}" spare</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-12}">'
             f'{len(boards)} &times; {int(BOARD_LEN//12)} ft boards. Allows {frac(END_TRIM)}" '
             f'trimmed off each end and a {frac(KERF)}" kerf per cut. Keep the spare at one '
             f'end for test cuts.'
             f'</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_fit():
    """Why step 4 matters, in one picture: the same housing against three
    different shelf thicknesses."""
    S, pw, gap, pad = 62.0, 210, 26, 22
    stile_t, hs = T * S, T * S
    cases = [("too tight", +0.045, "var(--warning)", "splits the stile as you clamp"),
             ("correct",    0.0,   "var(--accent)", "slides with hand pressure"),
             ("too loose", -0.045, "var(--warning)", "a gap you will see forever")]
    hh = pad + 200 + 52
    o = [f'<svg viewBox="0 0 {pad*2 + 3*pw + 2*gap:.0f} {hh:.0f}" class="dwg" '
         f'role="img" aria-label="Housing fit: too tight, correct, too loose">']
    for i, (name, delta, col, note) in enumerate(cases):
        x0 = pad + i * (pw + gap)
        ytop, hgt = pad + 16, 150
        # stile in section, housing notched into its right face
        o.append(f'<path class="wp" d="M {x0} {ytop} H {x0+stile_t:.1f} '
                 f'V {ytop+hgt/2-hs/2:.1f} H {x0+stile_t-DADO*S:.1f} '
                 f'V {ytop+hgt/2+hs/2:.1f} H {x0+stile_t:.1f} V {ytop+hgt:.1f} '
                 f'H {x0} Z"/>')
        # the shelf end, thickness varying by delta
        th = (T + delta) * S
        o.append(f'<rect class="cut" x="{x0+stile_t-DADO*S:.1f}" '
                 f'y="{ytop+hgt/2-th/2:.1f}" width="{pw*0.62:.1f}" height="{th:.1f}" '
                 f'style="fill:{col};fill-opacity:.55"/>')
        o.append(f'<text class="lbl" x="{x0}" y="{ytop-8}" style="fill:{col}">'
                 f'{name.upper()}</text>')
        o.append(f'<text class="note" x="{x0}" y="{ytop+hgt+20}">{note}</text>')
    o.append(f'<text class="note" x="{pad}" y="{hh-10}">The housing is a fixed '
             f'{frac(DADO)}&#8221; deep. What changes is your stock.</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_clamping():
    """Where the clamps and cauls go.  Six across the width, one at nearly every
    housing, and a caul each side so the pressure reaches between them."""
    S = 12.0
    pad_l, pad_t = 96, 30
    cw, ch = W * S, H * S
    ww, hh = pad_l + cw + 210, pad_t * 2 + ch + 40
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Clamp and caul placement">']
    o.append(f'<rect class="wp" x="{pad_l}" y="{pad_t}" width="{cw:.1f}" height="{ch:.1f}"/>')
    for j in range(ROWS):
        for i in range(COLS):
            ox = pad_l + (T + i * (OPENING_W + T)) * S
            oy = pad_t + ch - (hz(j) + T + OPENING_H) * S
            o.append(f'<rect class="void" x="{ox:.1f}" y="{oy:.1f}" '
                     f'width="{OPENING_W*S:.1f}" height="{OPENING_H*S:.1f}"/>')
    # cauls, outside each stile
    for cx in (pad_l - 11, pad_l + cw + 3):
        o.append(f'<rect x="{cx:.1f}" y="{pad_t}" width="8" height="{ch:.1f}" '
                 f'style="fill:var(--accent);fill-opacity:.5;stroke:var(--ink);'
                 f'stroke-opacity:.4;stroke-width:.8"/>')
    o.append(f'<text class="lbl" x="{pad_l-18}" y="{pad_t-10}" text-anchor="end">CAUL</text>')
    # a clamp at every housing
    for j in range(ROWS + 1):
        y = pad_t + ch - (hz(j) + T / 2) * S
        o.append(f'<line x1="{pad_l-34:.1f}" y1="{y:.1f}" x2="{pad_l+cw+34:.1f}" '
                 f'y2="{y:.1f}" style="stroke:var(--warning);stroke-width:2.4"/>')
        for jx in (pad_l - 34, pad_l + cw + 26):
            o.append(f'<rect x="{jx:.1f}" y="{y-9:.1f}" width="8" height="18" '
                     f'style="fill:var(--warning)"/>')
    o.append(f'<text class="warn" x="{pad_l+cw+46:.1f}" y="{pad_t+ch/2:.1f}">'
             f'{ROWS+1} clamps, one per housing</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-24}">Snug, not crushing.</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-10}">The housings locate '
             f'everything; the clamps only hold it while the glue cures.</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_rail():
    """The end rail in plan.  In stiles_through joinery, the end rails have
    plain square ends (they seat into the stile rabbets) and carry only the
    single 3/16"-deep divider housing on their inner face."""
    S = 26.0
    pad_l, pad_t = 60, 46
    bw, bh = HORIZ_LEN * S, DEPTH * S
    ww, hh = pad_l + bw + 170, pad_t + bh + 90
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="End rail in plan with its centre divider housing and plain square ends">']
    o.append(f'<rect class="wp" x="{pad_l}" y="{pad_t}" width="{bw:.1f}" height="{bh:.1f}"/>')
    # dashed reference lines showing the 1/4" end zone that seats inside each stile rabbet
    for x in (pad_l + DADO * S, pad_l + bw - DADO * S):
        o.append(f'<line x1="{x:.1f}" y1="{pad_t}" x2="{x:.1f}" y2="{pad_t+bh:.1f}" '
                 f'style="stroke:var(--ink);stroke-opacity:.35;stroke-width:1.2;'
                 f'stroke-dasharray:4 3"/>')
    # divider housing, through, on one face only
    hx = pad_l + SLOT_FROM_END * S
    o.append(f'<rect class="cut" x="{hx:.1f}" y="{pad_t}" width="{T*S:.1f}" '
             f'height="{bh:.1f}"/>')
    dy = pad_t + bh + 20
    o.append(f'<line class="dim" x1="{pad_l}" y1="{dy}" x2="{hx:.1f}" y2="{dy}"/>')
    o.append(f'<text class="num" x="{(pad_l+hx)/2:.1f}" y="{dy+17}" text-anchor="middle">'
             f'{frac(SLOT_FROM_END)}"</text>')
    o.append(f'<line class="dim" x1="{hx+T*S:.1f}" y1="{dy}" x2="{pad_l+bw:.1f}" y2="{dy}"/>')
    o.append(f'<text class="num" x="{(hx+T*S+pad_l+bw)/2:.1f}" y="{dy+17}" '
             f'text-anchor="middle">{frac(SLOT_FROM_END)}"</text>')
    o.append(f'<text class="lbl" x="{pad_l}" y="{pad_t-24}">END RAIL &#215;2</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{pad_t-10}">'
             f'{frac(HORIZ_LEN)}&#8221; long &#183; plain square ends (no rabbets)</text>')
    o.append(f'<text class="note" x="{pad_l+bw+8:.1f}" y="{pad_t+16:.1f}">'
             f'end seats {frac(DADO)}&#8221;</text>')
    o.append(f'<text class="note" x="{pad_l+bw+8:.1f}" y="{pad_t+30:.1f}">'
             f'into stile rabbet</text>')
    o.append(f'<text class="warn" x="{hx+T*S+8:.1f}" y="{pad_t+bh-8:.1f}">'
             f'housing {frac(DADO_DIV)}&#8221; deep, ONE face only</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-26}">Bottom rail: housing on its '
             f'top face. Top rail: on its bottom face.</text>')
    o.append(f'<text class="note" x="{pad_l}" y="{hh-10}">Do not rabbet the rail ends '
             f'&#8212; only the stiles carry end rabbets.</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_square():
    """Measuring diagonals is the only check that catches a racked case, and it
    has to happen before the glue grabs."""
    S = 11.0
    pad = 46
    cw, ch = W * S, H * S
    ww, hh = pad * 2 + cw + 120, pad * 2 + ch + 22
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Check the diagonals">']
    o.append(f'<rect class="wp" x="{pad}" y="{pad}" width="{cw:.1f}" height="{ch:.1f}"/>')
    for j in range(ROWS):
        for i in range(COLS):
            ox = pad + (T + i * (OPENING_W + T)) * S
            oy = pad + ch - (hz(j) + T + OPENING_H) * S
            o.append(f'<rect class="void" x="{ox:.1f}" y="{oy:.1f}" '
                     f'width="{OPENING_W*S:.1f}" height="{OPENING_H*S:.1f}"/>')
    for x1, y1, x2, y2 in ((pad, pad, pad + cw, pad + ch),
                           (pad + cw, pad, pad, pad + ch)):
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'style="stroke:var(--warning);stroke-width:2;stroke-dasharray:7 5"/>')
    import math as _m
    diag = _m.hypot(W, H)
    o.append(f'<text class="warn" x="{pad+cw+14:.1f}" y="{pad+ch/2-6:.1f}">'
             f'both diagonals</text>')
    o.append(f'<text class="warn" x="{pad+cw+14:.1f}" y="{pad+ch/2+10:.1f}">'
             f'{frac(diag,8)}&#8221; if square</text>')
    o.append(f'<text class="note" x="{pad}" y="{hh-10}">If they differ, push the long '
             f'diagonal until they match. Do it before the glue grabs, not after.</text>')
    o.append("</svg>")
    return "\n".join(o)


def svg_elevation():
    s = 13.0
    pad_l, pad_t, pad_r, pad_b = 104, 38, 120, 26
    cw, ch = W * s, H * s
    total = OVERALL_H * s
    ww, hh = cw + pad_l + pad_r, total + pad_t + pad_b
    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg portrait" role="img" '
         f'aria-label="Front elevation with overall dimensions">']
    top = pad_t
    # carcass grid
    o.append(f'<rect class="wp" x="{pad_l}" y="{top}" width="{cw:.1f}" height="{ch:.1f}"/>')
    for j in range(ROWS):
        for i in range(COLS):
            ox = pad_l + (T + i * (OPENING_W + T)) * s
            oy = top + ch - (hz(j) + T + OPENING_H) * s
            o.append(f'<rect class="void" x="{ox:.1f}" y="{oy:.1f}" '
                     f'width="{OPENING_W*s:.1f}" height="{OPENING_H*s:.1f}"/>')
    # legs
    foot = top + total
    spread = LEG_LENGTH * math.sin(math.radians(LEG_TILT)) / math.sqrt(2)
    for sx in (-1, 1):
        tx = pad_l + (cw / 2) + sx * (cw / 2 - 1.5625 * s)
        fx = tx + sx * spread * s
        o.append(f'<path class="leg" d="M {tx:.1f} {top+ch:.1f} L {fx:.1f} {foot:.1f}"/>')
    # dimensions
    o.append(f'<line class="dim" x1="{pad_l}" y1="{top-9}" x2="{pad_l+cw:.1f}" y2="{top-9}"/>')
    o.append(f'<text class="num" x="{pad_l+cw/2:.1f}" y="{top-14}" text-anchor="middle">'
             f'{frac(W)}"</text>')
    xr = pad_l + cw + 14
    o.append(f'<line class="dim" x1="{xr}" y1="{top}" x2="{xr}" y2="{foot:.1f}"/>')
    o.append(f'<text class="num" x="{xr+7}" y="{top+total/2:.1f}">{frac(OVERALL_H,8)}" overall</text>')
    xl = pad_l - 14
    o.append(f'<line class="dim" x1="{xl}" y1="{top}" x2="{xl}" y2="{top+ch:.1f}"/>')
    o.append(f'<text class="num" x="{xl-7}" y="{top+ch/2:.1f}" text-anchor="end">'
             f'{frac(H)}" case</text>')
    oy = top + ch - (hz(0) + T + OPENING_H) * s
    o.append(f'<text class="num" x="{pad_l + (T+OPENING_W/2)*s:.1f}" y="{oy+OPENING_H*s/2+4:.1f}" '
             f'text-anchor="middle">{frac(OPENING_W)}&#215;{frac(OPENING_H)}"</text>')
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- page
SHARED_CSS = open(os.path.join(ROOT, "lib", "guide_style.css")).read()
CSS = SHARED_CSS + """
.wrap{max-width:960px;margin:0 auto;padding:30px 28px 90px}
.eyebrow{letter-spacing:.17em;text-transform:uppercase;color:var(--accent)}
header.top{padding:3.6rem 0 1.4rem}
.lede{color:var(--muted);max-width:34rem}
.specs{display:flex;flex-wrap:wrap;gap:.4rem;margin:1.6rem 0 0;padding:0;list-style:none}
.chip{font:600 .72rem/1 var(--sans);letter-spacing:.04em;text-transform:uppercase;
  color:var(--muted);background:var(--surface);border:1px solid var(--rule);
  border-radius:2px;padding:.48rem .6rem}
.chip b{color:var(--ink);font-variant-numeric:tabular-nums}
figure svg.portrait{width:auto;max-width:100%;height:min(560px,72vh);margin-inline:auto}
figure img{background:var(--surface);box-shadow:0 1px 3px var(--shadow)}
.wide{margin-left:calc(-1*min(4.5rem,4vw));margin-right:calc(-1*min(4.5rem,4vw))}
.step{border-top:1px solid var(--rule);padding:2.6rem 0 .6rem;
  display:grid;grid-template-columns:3.1rem 1fr;gap:0 1rem;align-items:start}
.num-badge{font:600 .78rem/1 var(--mono);letter-spacing:.04em;color:var(--accent);
  background:var(--highlight-soft);border-radius:2px;padding:.42rem .1rem;text-align:center;
  font-variant-numeric:tabular-nums;margin-top:.2rem}
.step-body>*:first-child{margin-top:0}
.step-head{display:flex;align-items:baseline;justify-content:space-between;gap:1rem}
.step-head h2{margin:0}
.done{font:600 .68rem/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;
  color:var(--muted);display:inline-flex;align-items:center;gap:.42rem;cursor:pointer;
  user-select:none;white-space:nowrap;flex:none}
.done input{accent-color:var(--accent);width:1rem;height:1rem;cursor:pointer;margin:0}
.step.is-done .step-body>:not(.step-head){opacity:.42}
.step.is-done h2{text-decoration:line-through;text-decoration-color:var(--rule)}
.callout{background:var(--surface);border:1px solid var(--rule);
  border-left:3px solid var(--warning);border-radius:2px;padding:.9rem 1.05rem;margin:1.4rem 0}
.callout p{margin:0}
.callout .k{font:600 .68rem/1 var(--sans);letter-spacing:.13em;text-transform:uppercase;
  color:var(--warning);display:block;margin-bottom:.4rem}
.tablewrap{overflow-x:auto;margin:1.4rem 0}
td.n{font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap}
tbody tr:last-child td{border-bottom:none}
ul.tight{margin:0 0 1rem;padding-left:1.15rem}
.wrap li{margin:0}
ul.tight li{margin-bottom:.4rem}
.specs li{margin:0}
.mono{font-family:var(--mono);font-variant-numeric:tabular-nums;font-size:.94em}
.risks{counter-reset:r;list-style:none;padding:0;margin:1.4rem 0 0}
.risks li{counter-increment:r;position:relative;padding-left:2.1rem;margin-bottom:1rem}
.risks li::before{content:counter(r);position:absolute;left:0;top:.15rem;
  font:600 .72rem/1 var(--mono);color:var(--warning);border:1px solid var(--warning);
  border-radius:50%;width:1.4rem;height:1.4rem;display:grid;place-items:center}
@media (max-width:640px){
  .step{grid-template-columns:1fr;gap:.55rem}
  .num-badge{justify-self:start;padding:.36rem .6rem}
  .wide{margin-left:0;margin-right:0}
}
@media print{
  .wrap{max-width:none;padding:0}
  .step{break-inside:avoid;page-break-inside:avoid}
  figure{break-inside:avoid}
  .done{display:none}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}

"""

JS = """
(function(){
  var KEY='cad-guide:' + window.location.pathname;
  var done={};
  try{done=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
  document.querySelectorAll('.step').forEach(function(step){
    var id=step.id, box=step.querySelector('input[type=checkbox]');
    if(!box) return;
    if(done[id]){box.checked=true;step.classList.add('is-done')}
    box.addEventListener('change',function(){
      step.classList.toggle('is-done',box.checked);
      done[id]=box.checked;
      try{localStorage.setItem(KEY,JSON.stringify(done))}catch(e){}
    });
  });
})();
"""


def step(n, title, body):
    sid = f"s{n}"
    return f"""<section class="step" id="{sid}">
<div class="num-badge">{n:02d}</div>
<div class="step-body">
<div class="step-head"><h2>{title}</h2>
<label class="done"><input type="checkbox" aria-label="Mark step {n} done"> done</label></div>
{body}
</div></section>"""


def figure(src, cap="", wide=True, raster=True):
    cls = ' class="wide"' if wide else ""
    inner = f'<img src="{src}" alt="{cap}" loading="lazy">' if raster else src
    return f'<figure{cls}>{inner}<figcaption>{cap}</figcaption></figure>'


def build():
    hero = img(P["hero"], 1000, 80)
    jd = img("renders/jigs/dado.png", 860, 76)
    rip = img("renders/jigs/ripsled.png", 860, 76)
    stopb = img("renders/jigs/stopblock.png", 860, 76)
    jd2 = img("renders/jigs/dado_pass2.png", 860, 76)
    uj = img("renders/jigs/ujig.png", 860, 76)
    ujb = img("renders/jigs/ujig_bearing.png", 860, 76)
    sbase = img("renders/scandi_base.png", 820, 78)
    spine = img("renders/beauty_pine.png", 900, 80)
    jp = img("renders/jigs/dado_pair.png", 860, 76)
    js_ = img("renders/jigs/slot.png", 860, 76)
    lap = img("renders/lap.png", 780, 76)
    joint = img("renders/joint.png", 780, 76)
    expl = img("renders/exploded.png", 700, 76)
    egg = img("renders/eggcrate.png", 720, 78)
    base = img("renders/base.png", 780, 76)

    cut_rows = [
        ("A", "Stile (side)", 2,
         f'3/4 &times; {frac(DEPTH)} &times; {frac(STILE_LEN)}'),
        ("B", f"Horizontal &mdash; 2 rails + {ROWS-1} shelves, all one blank", ROWS + 1,
         f'3/4 &times; {frac(DEPTH)} &times; {frac(HORIZ_LEN)}'),
        ("C", "Divider, one continuous piece", 1,
         f'3/4 &times; {frac(DEPTH)} &times; {frac(DIV_LEN)}'),
    ] + ([
        ("D", "Angled leg plate, 10&ndash;12&deg;, + hanger bolt", 4, "48&ndash;50 mm (~2 in) matte-black steel"),
        ("E", "Tapered walnut leg, shop-made", 4, f'{frac(SQ_TOP)} &rarr; {frac(SQ_BOT)} &times; {frac(LEG_LENGTH)}" (from 1-1/2 sq &times; 12" blanks)'),
    ] if P["legs"] else [])
    rows = "".join(
        f'<tr><td class="n">{a}</td><td>{b}</td><td class="n">{c}</td><td class="n">{d}</td></tr>'
        for a, b, c, d in cut_rows)

    steps = []

    if DOCS:
        steps.append(step(1, "Lock the thing you don't control", f"""
<p>One thing drives every other dimension, so settle it first.</p>
<p><b>The board width becomes the case depth.</b> A nominal 1&times;12 is actually
11-1/4&Prime; &mdash; softwood is sold nominal &mdash; and you rip both edges square,
landing at <b>{frac(DEPTH)}&Prime;</b>. Everything below assumes that number.
<b>Measure what you actually get</b> and set <span class="mono">DEPTH</span> in the
model to match: the lap slots are exactly half of it, and that is the one dimension
here with no tolerance.</p>
<p>{frac(DEPTH)}&Prime; rather than a 1&times;10's 9-1/4 because a letter-size
duo-tang is 9 to 9-1/2&Prime; wide. At 9-1/4 the wide ones do not go in at all, and
the narrow ones have a quarter inch behind them &mdash; not enough to get a finger
under. This leaves two inches of room to grab.</p>
<p><b>Check {frac(W)}&Prime; against wherever this is going.</b> That width is not a
style choice &mdash; it is two columns of letter-width cells and there is nothing to
negotiate. Measure the closet before you buy wood.</p>
<div class="callout"><span class="k">Legal paper will not fit</span>
<p>Cells are {frac(OPENING_W)}&Prime; wide, which takes letter (11&Prime;) and A4
(11.69&Prime;) laid flat with room to spare. Legal is 14&Prime; long and will never
go in. If you need legal, the cell width has to change and so does everything else.</p>
</div>
<div class="callout"><span class="k">The one thing to get right</span>
<p>Every part uses the <b>full width of the board</b>, and those edges become the
visible front and back edges of the case. So all your stock has to finish at exactly
the same width.</p></div>"""))

        steps.append(step(2, "Bring every board to one width", f"""
<p>A 1&times;12 is 11-1/4&Prime; nominal-actual with slightly rounded edges from the
moulder. Both of those have to go: the edges become the visible front and back of
every part, and they are the datum the lap slots get measured from. You cannot measure
{frac(LAP_DEPTH)}&Prime; reliably from a rounded edge.</p>

<p><b>Rough-crosscut to length first.</b> This is what keeps the ripping manageable:
break the boards down oversize on the mitre saw and the longest rip becomes about
26&Prime;, not eight feet. A four-foot straightedge then covers every cut in the
project and you never need a track.</p>

<div class="callout"><span class="k">Your straightedge is already on the list</span>
<p>The 4&Prime; MDF strip you cut for the mitre saw's auxiliary fence has a factory
edge, which is straighter than anything you can make. It does both jobs.</p>
<p><b>And the cut that frees it does not have to be straight.</b> The edge you will
guide against is the panel's factory edge &mdash; the one you are <em>not</em>
cutting. The sawn edge becomes the back of the strip, where nothing rides. So measure
4&Prime; in from a long factory edge and cut it however you like: freehand, with the
saw's rip fence against that same factory edge, or ask the yard to do it. You only
need one straight strip to bootstrap the rest of the build.</p>
<p><b>Measure your blade-to-shoe offset once</b> and write it on the saw. Every
straightedge position is that far back from the cut line, and it never changes.</p>
</div>

<p><b>Straighten one edge of each board.</b> Clamp the guide so it takes off just
enough to clean up &mdash; this edge only needs to be <em>straight</em>, not a
particular width.</p>

<p><b>Then rip every board to final width off that straight edge.</b> Here is the part
that matters: with no fence, there is nothing enforcing that the boards match. So
<b>cut two spacer sticks to (final width &minus; blade offset)</b> and use them, one
at each end, to set the straightedge off the board's straight edge. Same two sticks on
every board. Never a tape measure, never a pencil line.</p>

<p><b>The straightedge goes on the keeper side, not the waste side.</b> You are only
trimming a couple of sixteenths off, so there is nothing on the waste side to clamp
to &mdash; and the saw needs the keeper under it or it tips into the cut.</p>

{figure(svg_rip(), "Ripping to width. The straightedge is clamped on the side you are keeping; the saw's shoe slides along it and the blade runs the offset away from it. The two spacer sticks are what make every board come out the same &mdash; a table saw fence does that job for free, a circular saw does not.", raster=False)}

<div class="callout"><span class="k">Good face down</span>
<p>A circular saw's teeth exit through the <em>top</em> face, so any tearout lands on
the side facing up at you. Cut with the better face down.</p></div>

<p>Check three of them against each other when you are done. They must match. A board
1/64&Prime; narrow means a shelf sits proud at the front of the case permanently
&mdash; and it means its lap will not close.</p>

<p><b>Whatever width you actually land on, that is the number the rest of this guide
depends on.</b> Measure it and set <span class="mono">DEPTH</span> in the model to
match. The lap slots are exactly half of it and there is no tolerance in that.</p>"""))

        steps.append(step(3, "Cut the parts to length", f"""
<p>Mitre saw with a <b>stop block</b>, or a crosscut sled. Never measure each piece
individually.</p>
{figure(stopb, "The stop block is what makes identical parts. Slide the board until it touches the stop, cut, repeat &mdash; the length is set by the setup, not by your pencil line.")}
<div class="callout"><span class="k">Check your saw crosses {frac(DEPTH)}&Prime; first</span>
<p>Every cut here is <em>across</em> the board's width. A <b>non-sliding</b> mitre saw
tops out around 5-3/4&Prime; (10&Prime;) or 7-3/4&Prime; (12&Prime;) and will not reach
&mdash; you need a <b>sliding</b> one. A 10&Prime; slider is typically rated 12&Prime;
at 90&deg;, so {frac(DEPTH)}&Prime; goes through with room to spare, but check yours
against a scrap before you cut a real board.</p>
<p>Don't cut halfway and flip the board to meet in the middle. It works in general, but
these are the parts that have to match each other, and any misalignment between the two
passes leaves a step exactly at the joint line.</p></div>
<p><b>Check the fence is square before you cut anything real.</b> Across
{frac(DEPTH)}&Prime; a fence off by half a degree puts the ends 0.08&Prime; out of
square, the shelf then seats skewed in its housing, and the case leans. Cut a test
piece, flip one half over and butt the two cut edges together &mdash; any error doubles
and becomes obvious.</p>
<p>Support the offcut. A {frac(HORIZ_LEN)}&Prime; piece hanging in mid-air droops as you
finish the cut, pinches the blade and burns.</p>
<div class="tablewrap"><table>
<thead><tr><th>Part</th><th>What</th><th>Qty</th><th>Size (in)</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p>The {ROWS+1} B parts set the case width. If they differ from each other the case
racks and no amount of clamping fixes it. One stop setting, {ROWS+1} cuts.</p>
{figure(svg_cutlayout(), raster=False, cap="Where every part comes from. Cutting to a plan rather than to the next free bit of board is most of the difference between three boards and four &mdash; and the spare on the last one is the test stock you need in step 6.")}
<p><b>Cut the longest parts first.</b> If you start with the short ones you will find
yourself two feet short of a stile with only offcuts left. Lay out every part in pencil
on the boards before the saw runs, and put the knots where they will be cut away.</p>
<p><b>Label every part in pencil, and mark which edge is the FRONT.</b> That matters in
step 9 and it is not recoverable later.</p>
<p>Cut two extra offcuts for test joints. Don't skip them.</p>"""))

        steps.append(step(4, "Measure your actual stock thickness", f"""
<p>Put calipers on your &ldquo;3/4 inch&rdquo; boards. They will read something like
<span class="mono">0.72</span>&Prime; or <span class="mono">0.74</span>&Prime;.
<b>Write that number on the wall.</b> Every housing you cut has to match it, not the
nominal 3/4&Prime;.</p>
<div class="callout"><span class="k">Most common way first projects go wrong</span>
<p>Cutting housings to nominal 3/4&Prime; when the wood is 0.72&Prime;. Every joint in the
piece ends up sloppy and there is no fixing it afterwards.</p></div>
{figure(svg_fit(), raster=False, cap="The same " + frac(DADO) + "&Prime;-deep housing against three shelf thicknesses. You are not aiming at a number, you are aiming at the middle one.")}"""))

        steps.append(step(5, "Build the T-square jig", f"""
<p>A strip of 1/2&Prime; plywood about 30&Prime; long, with a shorter piece fixed across one
end at 90&deg;. The long arm is the fence the router rides; the short arm hooks over the
edge of the board, which is what makes the cut square without measuring an angle.</p>
{figure(jd, "Pass 1. The fence lies on the board, the crossbar hooks the near edge, and the router base runs against the fence. This cuts the reference wall. The router is drawn see-through &mdash; a real one covers the cut it is making.")}
<p>The housing has to match <b>your</b> stock, not a number. Two ways to guarantee that;
the first is much easier to set up.</p>

<h3>Option A &mdash; pattern bit and template</h3>
<p>A <b>pattern bit</b> (top-bearing straight bit) has a ball bearing above the cutter,
made to <b>exactly the cutter's diameter</b>. So the cut reproduces the template
one-to-one, with no offset at all &mdash; which means the gap in your jig simply
<em>is</em> the housing.</p>
<div class="callout" style="border-left-color:var(--accent)">
<span class="k" style="color:var(--accent)">Set it with the board itself</span>
<p>Clamp the two rails against a piece of your actual shelf stock, tighten, pull the
stock out. The jig now cuts a housing that fits that stock. No arithmetic, no router
base diameter, nothing measured.</p></div>
{figure(svg_pattern_bit(), "Section through the jig. The bearing rides the template edge and the cutter is the same diameter as it, so the housing lands exactly where the template says. The shank is a different size and guides nothing.", raster=False)}
{figure(ujb, "The same jig from above. The router body sits on top of the template rather than down beside it &mdash; only the bit passes through the gap.")}
<p><b>The one dimension to get right:</b> template thickness &asymp; cutter length &minus;
cut depth, so the bearing lands within the template's thickness. With a typical
1&Prime; cutter and a {frac(DADO)}&Prime; deep housing that's <b>3/4&Prime; ply or MDF</b>,
not 1/2&Prime;. Too thin and the bearing rides above the template and guides nothing.</p>
<p>Run the bearing against one rail, then back along the other. Add a crossbar at
90&deg; so the jig registers square to the edge.</p>

<h3>Option B &mdash; two fences, no special bit</h3>
<p>If you'd rather not buy a pattern bit, capture the router <em>base</em> between two
fences instead. Same idea, but now the base diameter enters the arithmetic:</p>
<p class="mono" style="background:var(--surface);border:1px solid var(--rule);padding:.7rem .9rem;border-radius:2px">
gap between fences&nbsp;= width + base&Oslash; &minus; bit&Oslash;<br>
router free travel&nbsp;&nbsp;= width &minus; bit&Oslash;</p>
<p>With a 6&Prime; base and a 1/2&Prime; bit on 3/4&Prime; stock: a 6-1/4&Prime; gap and
1/4&Prime; of travel. Make one fence adjustable, then dial it in with test cuts in scrap.</p>
{figure(uj, "The base-riding version. It works and costs nothing extra, but the gap depends on your router's base diameter and has to be found by trial rather than set with the board.")}
<div class="callout"><span class="k">Mark the base and keep it facing one way</span>
<p>This version references <em>opposite</em> sides of the router base, so if the base
isn't perfectly concentric with the bit, that error goes straight into the width.
Keeping the same part of the base against each fence makes the error constant, and your
test cuts then absorb it. The pattern bit has no such problem &mdash; its bearing is
concentric by construction.</p></div>
<div class="callout"><span class="k">You are not trying to hit 0.750 inches</span>
<p>You are matching your own stock. If your boards measure 0.727&Prime;, a
&ldquo;perfect&rdquo; 0.750&Prime; housing is a <em>bad</em> housing. The target is a feel:
slides in with firm hand pressure, no mallet.</p></div>"""))

        steps.append(step(6, "Cut test joints in real offcuts", f"""
<p>Half an hour here saves the project. Pine will lie to you about fit &mdash; it crushes.
Use walnut or cherry offcuts.</p>
<ul class="tight">
<li><b>A housing plus a shelf end.</b> Creep the second pass until an offcut slides in
with hand pressure and no mallet.</li>
<li><b>A rabbet at a board end.</b> Same setup, run off the end.</li>
<li><b>One lap crossing.</b> The only joint here you haven't done before.</li>
</ul>
{figure(lap, "The half lap that makes the interior grid. Each part gives up half its 9&Prime; width where they cross &mdash; the shelf keeps the front half, the divider the back half.")}
<p>Write the final jig offset on the jig in pencil, then stop.</p>"""))

        steps.append(step(7, "Rout the seven housings in each stile", f"""
<p>Each is {frac(T)}&Prime; wide (your real thickness) &times; <b>1/4&Prime; deep</b>,
straight through front to back. Measured from the <b>bottom end</b> to the <b>lower
edge</b> of each:</p>
{figure(svg_stile(), "The stile lying flat, as you actually rout it. The two brass housings at the ends run off the board, so they are rabbets rather than trenches.", raster=False)}
{figure(jp, "Rout both stiles at once: side by side, inner faces up, bottom ends against a common stop. Now the housings are at identical heights by construction rather than by measurement.")}
<div class="callout"><span class="k">Support both ends on the rabbets</span>
<p>For the 0 and {frac(STILE_DADO[-1])}&Prime; end rabbets, clamp a same-thickness scrap
flush against the end of the ganged stiles so the jig and router base stay flat and the
exit edge cannot tear out.</p></div>"""))

        steps.append(step(8, "Housings for the divider ends", f"""
<p>Do these right after the stiles while the jig width is unchanged &mdash; only drop the
plunge depth stop from 1/4&Prime; to <b>3/16&Prime;</b>. Only the top and bottom rails
get this cut; the {ROWS-1} shelves do not.</p>
<p>{frac(T)}&Prime; wide &times; <b>3/16&Prime; deep</b>, through, centred
<span class="mono">{frac(SLOT_FROM_END)}&Prime;</span> to
<span class="mono">{frac(SLOT_FROM_END + T)}&Prime;</span> from either end. Bottom rail
on its <b>top</b> face only; top rail on its <b>bottom</b> face only.</p>
{figure(svg_rail(), raster=False, cap="The end rail takes only one cut: a shallow 3/16 in divider housing on its inner face. Its ends remain plain and square &mdash; they land inside the stile rabbets.")}
{figure(joint, "The corner: the stiles run full height with 1/4 in end rabbets, and the plain square end rails drop straight onto those ledges.")}"""))

        steps.append(step(9, "Cut the ten lap slots", f"""
<p>All {frac(T)}&Prime; wide (same jig setting), cut in from an edge, all the way through
the thickness in <b>3 or 4 stepped depth passes</b> over a flat sacrificial backer.
{ROWS-1} in the shelves, {ROWS-1} in the divider.</p>
{figure(svg_slots(), "The shelves are slotted from the BACK edge, the divider from the FRONT. Get this backwards and the grid will not assemble.", raster=False)}
<div class="tablewrap"><table>
<thead><tr><th>Cut in</th><th>From which edge</th><th>Position</th></tr></thead>
<tbody>
<tr><td>The {ROWS-1} shelves</td><td class="n">BACK</td>
<td class="n">{frac(SLOT_FROM_END)} to {frac(SLOT_FROM_END + T)} from either end</td></tr>
<tr><td>The divider</td><td class="n">FRONT</td>
<td class="n">{", ".join(frac(v) for v in DIV_SLOTS)} from the bottom end</td></tr>
</tbody></table></div>
{figure(js_, "The slot setup: clamp a stop block across the jig rails to halt the cut at depth, with a sacrificial board underneath.")}
<p>Stop both shelf and divider slots at <b>{frac(LAP_STOP)}&Prime;</b>
(<span class="mono">DEPTH / 2 + 1/4&Prime;</span> bit radius) so the straight slot walls
reach the {frac(LAP_DEPTH)}&Prime; midpoint without chiseling the rounded bit corners.</p>"""))

        steps.append(step(10, "Dry fit twice, then pre-sand the interior", f"""
<p>Slide the divider horizontally forward into the {ROWS-1} shelves, check the
{frac(OPENING_W)} &times; {frac(OPENING_H)}&Prime; openings, then dry-fit the full
carcass and check diagonals. Disassemble and sand interior faces 120 &rarr; 220 before
gluing.</p>
{figure(egg, "Horizontal slide: divider enters from the back and travels forward.")}
{figure(svg_square(), raster=False, cap="Compare both diagonals before gluing.")}"""))

        steps.append(step(11, "Glue up, in two stages", f"""
<p>Use <b>Titebond Extend or liquid hide glue</b>. Stage 1: glue the egg crate front-down
on a flat bench with the dry taped stiles slipped on while it cures. Stage 2: glue all
{2*(ROWS+1)} stile housings and both 3/16&Prime; end-rail divider housings, clamp with
cauls, check diagonals, and wipe squeeze-out.</p>
{figure(expl, "Stage 2 carcass assembly.")}
{figure(svg_clamping(), raster=False, cap="Clamp at every housing with cauls down both stiles.")}"""))

        steps.append(step(12, "Finish", f"""
<p>No base and no legs &mdash; it sits flat.</p>
<ul class="tight">
<li>Flush any proud joint edges, sand exterior faces 120 &rarr; 180 &rarr; 220, and break
every remaining sharp edge.</li>
<li>Use a <b>water-based clear</b>, white wax, or soap finish &mdash; oil turns pine
orange and blotches it.</li>
</ul>"""))

    else:
        # ------------------------------------------------ wine rack (8 lean steps)
        steps.append(step(1, "Rough-crosscut, then rip to 9&Prime; width", f"""
<p>Check usable defect-free length inside any end checks on both 7-foot boards first
(151-3/8&Prime; net parts out of 168&Prime; &mdash; zero spare for a miscut shelf).
<b>Rough-crosscut into ~20&ndash;30&Prime; blanks first</b> so every rip sits comfortably
under the 55&Prime; rail with full lead-in/out &mdash; and keep the horizontals grouped
in 2- and 3-shelf blanks so you aren't trying to rip tiny 9-1/4&Prime; squares. Each
blank includes +1/2&Prime;&ndash;1&Prime; oversize for squaring both ends in Step 2,
leaving all leftover contiguous at the far end:</p>
{figure(svg_roughcut(), "First 6 rough crosscuts (3 per board). Hook the tape on the clean left end, mark the dashed positions, rough-cut, then rip all six blanks to 9 in.", raster=False)}
<p><b>Track-saw rules for every cut in this build:</b> good face <b>UP</b>, 2 mm scoring
pass before full depth, over a flat sacrificial backer, with <b>caliper-matched 4/4 pine
supports</b> beside the walnut (shim or plane flush so the rail cannot lift or rock).</p>
<p>Straight-line one edge of each blank, then rip every blank to <b>{frac(DEPTH)}&Prime;</b>
using <b>two identical spacer sticks</b> cut to <span class="mono">({frac(DEPTH)}&Prime;
&minus; rail width)</span> between the reference edge and the back of the rail. Verify
blanks match with calipers, and <b>save the long edge rip offcuts</b> for dado test-fits.</p>
{figure(svg_rip_tracksaw(), "Rip to one uniform width with the rail on the keeper side and the same two spacer sticks on every blank.", raster=False)}"""))

        steps.append(step(2, "Crosscut to length", f"""
<p>Crosscut on the track saw against a fixed perpendicular fence and clamped stop block
(or a tuned sliding mitre saw). Before touching walnut: run a <b>flip-and-butt 90&deg;
test</b> on a {frac(DEPTH)}&Prime;-wide pine scrap, and <b>chamfer the stop block's
bottom inside corner</b> so sawdust cannot pack in and lengthen later cuts.</p>
<div class="tablewrap"><table>
<thead><tr><th>Part</th><th>What</th><th>Qty</th><th>Size (in)</th></tr></thead>
<tbody>{rows}</tbody></table></div>
{figure(svg_cutlayout(), raster=False, cap="2 &times; 7 ft (84 in) layout: both stiles on Board 1 for matched grain. If Board 1 has deeper end checks, swap one stile with the divider for ~7-1/2 in spare on both boards.")}
<p>Cut all {ROWS+1} B horizontals at one stop setting. Label each part on an inside face
and mark its <b>FRONT</b> edge.</p>"""))

        steps.append(step(3, "Dial in the bushing jig &amp; test cuts", f"""
<p>Caliper your walnut's actual thickness (often 0.72&ndash;0.74&Prime;) and fit the
<b>1/2&Prime; straight bit (1/2&Prime; shank)</b> with the <b>3/4&Prime; OD bronze guide
bushing</b> at full RPM (~25,000). Sandwich a walnut edge rip offcut + calibrated
1/4&Prime; aluminium bar shim between the jig rails (tape layers onto 6 mm bar stock as
needed) and lock the knobs over fender washers.</p>
{figure(svg_bushing_jig(), "3/4 in guide bushing + 1/2 in straight bit: rail gap = actual stock + 1/4 in, and plunge depth steps freely for both housings and through-slots.", raster=False)}
<ul class="tight">
<li><b>Scrap check first:</b> rout a test dado in pine/MDF and check squareness and fit
with a walnut edge rip offcut.</li>
<li><b>Walnut end-offcut check last:</b> cut one 1/4&Prime; dado and one lap crossing
stopped at <b>{frac(LAP_STOP)}&Prime;</b> on both halves. Confirm firm hand-pressure fit
(no mallet &mdash; walnut splits where pine crushes) and flush front/back edges, then
leave the jig width locked for the rest of the build.</li>
</ul>"""))

        steps.append(step(4, "Rout the stiles &amp; end rails", f"""
<p><b>Stiles (A &times;2) &mdash; 1/4&Prime; deep in two light passes.</b> Gang both
stiles side by side, inner faces up, bottom ends flush against a common stop. Clamp a
same-thickness scrap flush against each end when routing the 0 and
{frac(STILE_DADO[-1])}&Prime; rabbets so the router cannot tip or blow out the edge.</p>
{figure(svg_stile(), "Housing lower edges measured from the bottom end; 0 and 28-1/2 in run off the ends as rabbets.", raster=False)}
{figure(jp, "Gang-routing both stiles keeps every shelf level left to right.")}
<p><b>End rails (2 of the B blanks) &mdash; drop depth to 3/16&Prime;.</b> Rout one
centred through-housing (<span class="mono">{frac(SLOT_FROM_END)}&Prime;</span> to
<span class="mono">{frac(SLOT_FROM_END + T)}&Prime;</span>) on the <b>top</b> face of
the bottom rail and the <b>bottom</b> face of the top rail. <b>Leave the rail ends plain
and square</b> &mdash; only the stiles are rabbeted.</p>
{figure(svg_rail(), raster=False, cap="One cut per end rail (3/16 in divider housing on the inner face); plain square ends seat into the stile rabbets.")}
{figure(joint, "Corner assembly: plain square end rail dropping onto the 1/4 in stile rabbet.")}"""))

        steps.append(step(5, "Rout the ten lap slots", f"""
<p>Same jig width, routed all the way through in <b>3&ndash;4 stepped depth passes</b>
(~3/16&Prime; per pass) over a flat sacrificial backer. Set the rail stop block to
<b>{frac(LAP_STOP)}&Prime;</b> (<span class="mono">DEPTH / 2 + 1/4&Prime;</span> bit
radius) on <b>both</b> the shelves and the divider &mdash; the straight slot walls reach
the {frac(LAP_DEPTH)}&Prime; midpoint cleanly with no chiseling, and the extra 1/4&Prime;
pocket stays completely hidden inside the crossing core.</p>
{figure(svg_slots(), "Shelves slotted from the BACK edge; divider slotted from the FRONT.", raster=False)}
<div class="tablewrap"><table>
<thead><tr><th>Part</th><th>Enter from</th><th>Position (lower / nearer edge)</th></tr></thead>
<tbody>
<tr><td>5 shelves</td><td class="n">BACK</td>
<td class="n">{frac(SLOT_FROM_END)} to {frac(SLOT_FROM_END + T)} from either end (one fixed stop)</td></tr>
<tr><td>1 divider</td><td class="n">FRONT</td>
<td class="n">Transfer directly from a routed stile (nominal: {", ".join(frac(v) for v in DIV_SLOTS)})</td></tr>
</tbody></table></div>
<p><b>Transfer divider marks directly:</b> dry-fit the bottom rail into one stile, seat
the divider in its 3/16&Prime; housing, and knife-mark all five shelf lower edges off the
stile dadoes. That absorbs any thickness variance under 0.750&Prime;.</p>"""))

        steps.append(step(6, "Dry fit &amp; pre-sand interior", f"""
<p>Slide the divider horizontally forward from the back into the five shelves (it cannot
drop in from above), verify the {frac(OPENING_W)}&Prime; square openings, then dry-fit
the whole carcass and check both front diagonals.</p>
{figure(egg, "Horizontal engagement along the depth axis.")}
{figure(svg_square(), raster=False, cap="Compare both diagonals and fix any tight fit before glue.")}
<p><b>Pre-sand before glue-up:</b> disassemble, sand all <b>inside</b> cell faces
120 &rarr; 180 &rarr; 220 (wear a respirator for walnut), and lightly ease the inside
front edges with your No. 4 plane, 45&deg; chamfer bit, or 220 grit. Keep all dado,
rabbet, and lap glue faces crisp and bare.</p>"""))

        steps.append(step(7, "Glue up in two stages", f"""
<p>Use <b>Titebond Extend or liquid hide glue</b>.</p>
<p><b>Stage 1 &mdash; egg crate:</b> lightly glue the 10 lap cheek walls, slide together,
and register the front edges <b>face-down on a flat bench</b> (the {frac(LAP_STOP)}&Prime;
over-cut slots have no flat bottom butt stop). Slip the <b>unglued stiles</b> onto the
shelf ends (tape/wax paper in the dadoes) while it cures so the grid stays twist-free at
exact stile pitch.</p>
<p><b>Stage 2 &mdash; carcass:</b> apply thin glue inside all 14 stile housings <b>and
both 3/16&Prime; end-rail divider housings</b>, seat the end rails and cured egg crate
into one stile, lower the second stile on top, clamp across all seven housings with cauls,
check diagonals, wipe squeeze-out immediately, and cure overnight.</p>
{figure(expl, "Stage 2 assembly order.")}
{figure(svg_clamping(), raster=False, cap="Cauls down both stiles; your 24 in &amp; 12 in F-clamps plus 24 in quick-release clamps cover every housing.")}"""))

        steps.append(step(8, "Make the four tapered walnut legs", f"""
<p>Start with four <b>1-1/2&Prime; &times; 1-1/2&Prime; &times; 12&Prime; kiln-dried walnut
turning blanks</b> (or 6/4 S2S walnut ripped square). Clean up the four faces square to
<b>{frac(SQ_TOP)}&Prime;</b> with your Stanley No. 4 plane and crosscut to
<b>10-3/4&Prime;</b> (extra 3/4&Prime; at the foot for final floor trimming). Leave the
top end dead square at <b>90&deg;</b> &mdash; never bevel the top; the angled plate
supplies the splay.</p>
{figure(svg_scandi_leg(), "Shop-made tapered walnut leg: 90-degree square top for the hanger bolt, 9/32 in taper per face, and optional 29% octagonal corner facets.", raster=False)}
<ol class="tight">
<li><b>Drill the hanger-bolt holes FIRST, while the blanks are still square.</b> Mark the
center of each 90&deg; top end, drill a plumb pilot hole (~1/4&Prime; in walnut for a
5/16&Prime; / M8 bolt), and drive the wood-screw end of the hanger bolt in using two
jammed nuts on the machine-thread end (leave ~3/8&ndash;1/2&Prime; of machine thread
exposed). Ignore the spare insert nuts included in generic Amazon kits.</li>
<li><b>Mark all four legs identically:</b> lock your combination square at <b>9/32&Prime;</b>,
mark the centered <b>{frac(SQ_BOT)}&Prime;</b> foot square on all four bottoms, and rule
sharp pencil lines up to the top corners on all 16 faces.</li>
<li><b>Hand-plane the four faces with your Stanley No. 4</b> (never rip 10&Prime; sticks
lengthwise on a mitre saw). Use progressive strokes &mdash; bottom 3&Prime;, then 6&Prime;,
then 8&Prime;, then full 10&Prime; &mdash; stopping as the shaving splits your pencil
line on both edges. Check flatness with your square blade and match all four feet with
calipers.</li>
<li><b>Octagonal (recommended) or chamfered square:</b> for a light, nearly round
mid-century profile, mark <b>3/8&Prime;</b> in from each edge at the top and
<b>7/32&Prime;</b> at the foot on all four faces, then plane the four corners flat down
to those lines (optional: 5 minutes with shoe-shine strips of 120&rarr;220 sandpaper
rounds the octagon completely). For crisp chamfered square legs instead, just break the
four corners lightly (~1/16&ndash;3/32&Prime;).</li>
</ol>"""))

        steps.append(step(9, "Mount base &amp; finish", f"""
{figure(base, "Compact matte-black angled steel plates screwed straight into the 3/4 in walnut bottom rail (no interior cleats).")}
<ul class="tight">
<li><b>Mount the 48&ndash;50 mm (~2&Prime;) matte-black angled plates directly to the
bottom rail (no cleats):</b> thread a hanger bolt halfway into a plate, hold it under a
corner, and rotate it (usually <b>45&deg;</b> in plan) until the bolt leans straight
toward the nearest corner. Keep all mounting screws past the 1/2&Prime; stile end-grain
strip onto the bottom rail's face grain.</li>
<li><b>Check screw length before driving:</b> measure the kit's included screws against
the 3/4&Prime; bottom rail and swap to <b>#8 &times; 3/4&Prime;</b> wood screws if the
kit includes longer ones so tips stop ~1/8&Prime; shy of the bottom cell floor. Pre-drill
and drive snug without over-torquing. <i>(If building a softer pine carcass instead of
walnut, use flush 1/2&Prime; knife-thread inserts.)</i></li>
<li>Spin on the legs, stand the rack on a flat floor, and trim the feet <b>flat and
parallel to the floor</b> (~10&ndash;12&deg; on the mitre saw, clamped to the fence, or
with a hand plane) so all four sit dead solid.</li>
<li>Flush any proud stile ends with your No. 4 plane, sand exterior faces 120 &rarr; 180
&rarr; 220, ease remaining outer edges, and apply 2&ndash;3 thin coats of hardwax oil or
wiping varnish.</li>
</ul>"""))

    BLURB = (f"""<p>Ten cells sized so letter and A4 sit flat with the long edge
left to right &mdash; which is the trick that lets {frac(DEPTH)}&Prime; boards hold
11&Prime; paper. The five shelves are housed into the stiles, the interior grid is a
half-lapped egg crate, and the end rails land in a rabbet.</p>
<p>It is the same joinery as the walnut wine rack at a different scale, which is exactly
why it is the right thing to build first.</p>""" if DOCS else """<p>Five shelves housed
into full-height stiles, a half-lapped egg-crate divider, and plain square end rails
seated in 1/4&Prime; stile rabbets on shop-made tapered walnut legs.</p>""")

    LEGS_SECTION = ""

    RISKS_SECTION = f"""<section class="step" style="border-top-width:2px">
<div class="num-badge" style="color:var(--warning);background:transparent;border:1px solid var(--warning)">!</div>
<div class="step-body">
<h2>Common setup problems</h2>
<p>Check these points during dry assembly.</p>
<ol class="risks">
<li><b>Boards not all the same width.</b> Shelves sit proud or shy at the front.</li>
<li><b>Housings cut to nominal 3/4&Prime; instead of actual thickness.</b> Sloppy joints throughout.</li>
<li><b>Stiles routed separately.</b> Shelves land at different heights left to right.</li>
<li><b>Rabbetting the end rails by mistake.</b> Only the stiles carry end rabbets.</li>
<li><b>Lap slots cut from the wrong edge.</b> Shelves from the back, divider from the front.</li>
</ol>
</div></section>""" if DOCS else ""

    boards = pack_boards()
    material_chip = (f'{len(boards)} &times; {int(BOARD_LEN//12)} ft boards '
                     f'({int(len(boards)*BOARD_LEN//12)} linear ft)'
                     if not DOCS else f'~{MATERIAL_FT:.0f} linear ft')

    # Has to follow the piece: this is the browser tab, and it is the name the
    # published page carries around.  Both guides went out called "Wine Rack".
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{P["title"]} &mdash; Shop Build Guide</title>
<style>{CSS}</style>
</head><body>
<div class="wrap">
<header class="top">
  <p class="eyebrow">Shop build guide</p>
  <h1>{P["title"]}</h1>
  <p class="lede">{P["lede"]}</p>
  <ul class="specs">
    <li class="chip">Finished <b>{frac(W)} &times; {frac(DEPTH)} &times; {frac(OVERALL_H,8)} in</b></li>
    <li class="chip">Cells <b>{frac(OPENING_W)} &times; {frac(OPENING_H)} in</b></li>
    <li class="chip">Stock <b>{P["stock"]}</b></li>
    <li class="chip">Material <b>{material_chip}</b></li>
  </ul>
</header>

{figure(hero, "Stiles running full height, egg-crate interior, and splayed tapered legs on angled plates.")}

<h3>What it is</h3>
{BLURB}

{figure(svg_elevation(), "Front elevation (29-1/4 in carcass; 10 in legs set overall height to ~39-1/2 in).", raster=False)}

{"".join(steps)}

{LEGS_SECTION}

{RISKS_SECTION}

<footer>
<p>Check the current model and your actual board dimensions before cutting.</p>
</footer>
</div>
<script>{JS}</script>
</body></html>
"""
    out = os.path.join(ROOT, "projects", PROJECT, "guide.html")
    with open(out, "w") as f:
        f.write(html)
    print(f"wrote {out}  ({len(html)/1024:.0f} KB)")


if __name__ == "__main__":
    build()
