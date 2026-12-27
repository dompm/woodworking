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
LEG_TILT   = 8.0
# shop-made tapered square legs (mounted on 8-deg angled steel plates)
SQ_TOP   = 1.375
SQ_BOT   = 0.75
SQ_SPLAY = 8.0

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
    """Plate-mounted tapered square leg: elevation showing the continuous
    four-face taper and square top shoulder for a hanger bolt, plus plan."""
    S = 34.0
    pad_l, pad_t = 92, 44
    LH = LEG_LENGTH * S
    top_w, bot_w = SQ_TOP * S, SQ_BOT * S
    inset = (top_w - bot_w) / 2
    x0, y0 = pad_l, pad_t
    plan_x, plan_y = pad_l + top_w + 185, pad_t + 30
    ww, hh = plan_x + top_w + 145, y0 + LH + 62

    o = [f'<svg viewBox="0 0 {ww:.0f} {hh:.0f}" class="dwg" role="img" '
         f'aria-label="Plate-mounted tapered square leg, elevation and plan">']
    # elevation: symmetric four-face taper from 1-3/8" down to 3/4"
    o.append(f'<path class="wp" d="M {x0} {y0} H {x0+top_w:.1f} '
             f'L {x0+top_w-inset:.1f} {y0+LH:.1f} '
             f'H {x0+inset:.1f} Z"/>')
    # hanger bolt stud centered at the square top shoulder
    bx = x0 + top_w / 2
    o.append(f'<line x1="{bx:.1f}" y1="{y0}" x2="{bx:.1f}" y2="{y0-18}" '
             f'stroke="var(--accent)" stroke-width="3"/>')
    o.append(f'<text class="edge" x="{x0-8}" y="{y0+10:.1f}" text-anchor="end">'
             f'SQUARE TOP</text>')
    o.append(f'<text class="note" x="{x0-8}" y="{y0+23:.1f}" text-anchor="end">'
             f'plate sets {SQ_SPLAY:.0f}&deg; splay</text>')
    o.append(f'<text class="edge front" x="{x0+top_w+10:.1f}" y="{y0+LH*0.56:.1f}">'
             f'4-FACE TAPER</text>')
    o.append(f'<text class="note" x="{x0+top_w+10:.1f}" y="{y0+LH*0.56+14:.1f}">'
             f'5/16" per face</text>')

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

    # plan at the top of the leg, showing symmetric taper and centered bolt
    o.append(f'<rect class="wp" x="{plan_x}" y="{plan_y}" '
             f'width="{top_w:.1f}" height="{top_w:.1f}"/>')
    o.append(f'<rect x="{plan_x+inset:.1f}" y="{plan_y+inset:.1f}" '
             f'width="{bot_w:.1f}" height="{bot_w:.1f}" fill="none" '
             f'stroke="var(--accent)" stroke-dasharray="3 2"/>')
    o.append(f'<circle cx="{plan_x+top_w/2:.1f}" cy="{plan_y+top_w/2:.1f}" '
             f'r="3.5" fill="var(--accent)"/>')
    o.append(f'<text class="lbl" x="{plan_x}" y="{plan_y-32}">PLAN (TOP &amp; FOOT)</text>')
    o.append(f'<text class="note" x="{plan_x}" y="{plan_y-14}">'
             f'outer: {frac(SQ_TOP)}" sq · dashed: {frac(SQ_BOT)}" foot</text>')
    o.append(f'<text class="note" x="{plan_x}" y="{plan_y+top_w+26:.1f}">'
             f'centred 5/16" hanger bolt;</text>')
    o.append(f'<text class="note" x="{plan_x}" y="{plan_y+top_w+42:.1f}">'
             f'all four legs are identical</text>')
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
        ("D", "Angled leg plate, 8&deg;, + hangar bolt", 4, "steel, 2-3/8 sq"),
        ("E", "Tapered leg", 4, f'{frac(LEG_LENGTH)}" long, bought'),
        ("F", "Brass ferrule", 4, "7/8 ID"),
    ] if P["legs"] else [])
    rows = "".join(
        f'<tr><td class="n">{a}</td><td>{b}</td><td class="n">{c}</td><td class="n">{d}</td></tr>'
        for a, b, c, d in cut_rows)

    steps = []

    steps.append(step(1, "Lock the thing you don't control", f"""
<p>{"Two things drive every other dimension and both are outside your control, so settle them first." if P["legs"] else "One thing drives every other dimension, so settle it first."}</p>
""" + ("""
<p><b>Buy the legs first.</b> You want 10&Prime; tapered legs with brass ferrules and
<b>8&deg; angled mounting plates</b>. Check the plates are angled &mdash; plenty of
sellers ship flat 0&deg; ones by default.</p>
<p><b>Ask what board width your yard actually stocks, surfaced.</b> Whatever you get
becomes the case depth.</p>""" if P["legs"] else f"""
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
</div>""") + """
<div class="callout"><span class="k">The one thing to get right</span>
<p>Every part uses the <b>full width of the board</b>, and those edges become the
visible front and back edges of the case. So all your stock has to finish at exactly
the same width.</p></div>"""))

    if DOCS:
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
    else:
        steps.append(step(2, "Bring every board to one width", f"""
<p>With surfaced ~9-1/2&Prime; walnut boards, taking a clean skim off both edges with
the <b>Makita SP6000 track saw (55&Prime; rail)</b> lands right on the model's
<b>{frac(DEPTH)}&Prime;</b> depth. Those two ripped edges become the exposed front and
back of every part, and they are the datum the lap slots measure from.</p>

<p><b>Break the 7-foot boards into rough blanks under ~36&Prime; first.</b> That keeps
every rip well inside the 55&Prime; rail with full lead-in and lead-out. Because two
7-foot boards leave almost no extra length, trim only the minimum off one end first and
keep the rough allowance tight (+1/4&Prime; to +1/2&Prime;) so all leftover stays in one
contiguous offcut at the far end of each board:</p>
<ul class="tight">
<li><b>Board 1 (84&Prime;):</b> two ~29-3/4&Prime; stile blanks + one ~19-1/2&Prime;
two-horizontal blank (~4&ndash;5&Prime; spare at the far end).</li>
<li><b>Board 2 (84&Prime;):</b> one ~28-5/8&Prime; divider blank + one ~19-1/2&Prime;
two-horizontal blank + one ~29&Prime; three-horizontal blank (~6&ndash;7&Prime; spare).</li>
</ul>

<p><b>Straight-line one edge of each blank.</b> Take the smallest skim that leaves a
dead-straight edge. Support the rail past both ends of the blank on <b>caliper-matched
pine 4/4 scraps</b> over a flat sacrificial backer &mdash; even 0.02&Prime; of height
mismatch will lift the splinter strip off the walnut or let the rail rock. Shim the
thinner piece with tape/paper or take a couple smoothing-plane passes off the pine.</p>

<p><b>Then rip every blank to {frac(DEPTH)}&Prime; off that straight edge.</b> With no
table saw fence, cut <b>two identical spacer sticks to ({frac(DEPTH)}&Prime; &minus; rail
width)</b> and butt them between the straightened reference edge and the back of the
track at both ends of the blank. Same two sticks on every blank &mdash; never a tape
measure.</p>

{figure(svg_rip_tracksaw(), "Ripping to one width with the track saw. The rail sits on the keeper side with its splinter strip directly on the cut line; two identical spacer sticks gauge every blank off its straightened reference edge.", raster=False)}

<div class="callout"><span class="k">Good face up, 2 mm scoring pass first</span>
<p>Unlike a freehand circular saw, the track saw's splinter strip protects the <em>top</em>
face. Put the better face up, engage the SP6000's 2 mm scoring stop for a light first
pass, then plunge full depth into the sacrificial backer.</p></div>

<p><b>Save the long edge rip offcuts.</b> They have the exact same milled thickness as
your boards and let you check dado width on scrap without burning your short end
offcuts.</p>

<p>Check the blanks against each other with calipers when you are done. If your boards
finish slightly under {frac(DEPTH)}&Prime;, update <span class="mono">DEPTH</span> in
the model &mdash; the lap midpoint is always <span class="mono">DEPTH / 2</span>.</p>"""))

    if DOCS:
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
    else:
        steps.append(step(3, "Cut the parts to length", f"""
<p>Crosscut on the <b>track saw</b> over a flat sacrificial station with a fixed
perpendicular fence and a <b>clamped stop block</b> (or a tuned sliding mitre saw with
a stop block). Never measure the seven shelves individually.</p>
{figure(stopb, "The stop block is what makes identical parts. Slide the squared end against the stop, cut, repeat &mdash; the length is set by the setup, not by a pencil line.")}
<ul class="tight">
<li><b>Support the rail level.</b> Place caliper-matched pine 4/4 offcuts on both sides
of the {frac(DEPTH)}&Prime; walnut board so the 55&Prime; rail cannot tip or lift.</li>
<li><b>Verify 90&deg; on pine first.</b> Crosscut a {frac(DEPTH)}&Prime;-wide scrap, flip
one half over, and butt the cut edges together &mdash; any error doubles. Half a degree
off across {frac(DEPTH)}&Prime; puts the end 0.08&Prime; out of square and makes the case
lean.</li>
<li><b>Relieve the stop block's bottom inside corner</b> with a small chamfer so sawdust
cannot pack in and make the later {frac(HORIZ_LEN)}&Prime; pieces creep longer.</li>
<li><b>Score first.</b> Good face up, 2 mm scoring pass, then full depth.</li>
</ul>
<div class="tablewrap"><table>
<thead><tr><th>Part</th><th>What</th><th>Qty</th><th>Size (in)</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p>The {ROWS+1} B parts set the case width. If they differ from each other the case
racks and no amount of clamping fixes it. One stop setting, {ROWS+1} cuts.</p>
{figure(svg_cutlayout(), raster=False, cap="Layout on two 7-foot (84 in) boards: 151-3/8 in net parts out of 168 in total stock. Both stiles come from Board 1 for matched grain, leaving ~5-1/2 in and ~7-7/8 in of contiguous test stock after end trims. If Board 1 has heavy end checks, swap one stile with the divider for ~7-1/2 in spare on both boards.")}
<div class="callout"><span class="k">Zero margin for a miscut shelf</span>
<p>On 2 &times; 7 ft boards there is not enough spare to replace a single {frac(HORIZ_LEN)}&Prime;
horizontal. Check usable defect-free length inside end checks on both boards before
making the first cut, trim the minimum needed off one end, and cut parts sequentially
from that end so the leftover stays in one usable piece.</p></div>
<p><b>Label every part in pencil on an inside face, and mark which edge is the FRONT.</b>
That matters in step 9 and it is not recoverable later.</p>"""))

    steps.append(step(4, "Measure your actual stock thickness", f"""
<p>Put calipers on your &ldquo;3/4 inch&rdquo; boards. They will read something like
<span class="mono">0.72</span>&Prime; or <span class="mono">0.74</span>&Prime;.
<b>Write that number on the wall.</b> Every housing you cut has to match it, not the
nominal 3/4&Prime;.</p>
<div class="callout"><span class="k">Most common way first projects go wrong</span>
<p>Cutting housings to nominal 3/4&Prime; when the wood is 0.72&Prime;. Every joint in the
piece ends up sloppy and there is no fixing it afterwards.</p></div>
{figure(svg_fit(), raster=False, cap="The same " + frac(DADO) + "&Prime;-deep housing against three shelf thicknesses. You are not aiming at a number, you are aiming at the middle one.")}"""))

    if DOCS:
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
    else:
        steps.append(step(5, "Set up the adjustable bushing dado jig", f"""
<p>All 26 cuts in this build &mdash; 14 stile housings, 2 end-rail divider housings, and
10 through lap slots &mdash; use one bit (<b>1/2&Prime; straight, 1/2&Prime; shank</b>)
and one two-fence jig. Run the plunge router at full RPM (~25,000) with a steady feed.</p>

<h3>Option A &mdash; adjustable guide-bushing jig (recommended)</h3>
<p>Fit the <b>3/4&Prime; OD bronze guide bushing</b> to the plunge base and ride it
between two 3/4&Prime; MDF rails fixed to a square crossbar. Unlike a top-bearing
pattern bit (which cannot step depth cleanly on 3/4&Prime; through-cuts), the guide
bushing rides the rails at the top regardless of plunge depth.</p>
<p class="mono" style="background:var(--surface);border:1px solid var(--rule);padding:.7rem .9rem;border-radius:2px">
gap between rails&nbsp;= stock thickness + bushing OD &minus; bit &Oslash;<br>
with 3/4&Prime; bushing &amp; 1/2&Prime; bit:&nbsp; gap = stock thickness + 1/4&Prime;</p>
<div class="callout" style="border-left-color:var(--accent)">
<span class="k" style="color:var(--accent)">Self-calibrating setup</span>
<p>Sandwich one of your walnut edge rip offcuts (exact board thickness) plus your
calibrated 1/4&Prime; aluminium flat-bar shim between the two MDF rails, tighten the
knobs over fender washers, and pull the stack out. Remember that 6 mm bar stock measures
~0.014&Prime; under 1/4&Prime; (cuts tight) &mdash; laminate paper/tape (~0.004&Prime;
per layer) onto the bar until a test cut fits, then leave it taped.</p></div>
{figure(svg_bushing_jig(), "Cross-section of the bushing jig. The 3/4 in bushing rides the MDF rails while the 1/2 in straight bit steps down to any depth, from 3/16 in housings to full 3/4 in through lap slots.", raster=False)}
{figure(ujb, "Plan view of the two-rail jig. The router base rides on top of the rails; run down one rail and back along the other to cut the exact housing width.")}

<h3>Option B &mdash; base-riding two-fence U-jig</h3>
<p>If you use the base-riding U-jig instead, the router's base diameter replaces the
bushing OD (<span class="mono">gap = width + base&Oslash; &minus; bit&Oslash;</span>,
about 6-1/4&Prime; with a 6&Prime; base). <b>Mark the router base and keep the mark
facing the same direction on every pass</b> so any base-to-collet eccentricity stays
constant and gets absorbed by your test cut.</p>
{figure(uj, "The base-riding U-jig. Same two-pass motion, calibrated by trial cuts in scrap.")}
<div class="callout"><span class="k">You are not trying to hit 0.750 inches</span>
<p>You are matching your own stock. If your walnut measures 0.73&Prime;, a
&ldquo;perfect&rdquo; 0.750&Prime; housing is a <em>bad</em> housing. The target is a feel:
slides in with firm hand pressure, no mallet.</p></div>"""))

    if DOCS:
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
    else:
        steps.append(step(6, "Dial the jig on scrap, then test in walnut", f"""
<p>With 2 &times; 7 ft boards you do not have two feet of spare walnut, so split the
tests in two:</p>
<ol class="tight">
<li><b>Pine / MDF scrap first:</b> verify the jig crossbar cuts dead square and dial in
the shim thickness until one of your <b>walnut edge rip offcuts</b> slides cleanly into
the routed dado.</li>
<li><b>Walnut end offcuts last:</b> pine crushes and lies about fit, whereas walnut will
split a stile if a joint is too tight. Cut one 1/4&Prime;-deep dado and one test lap
crossing (stopped at <b>{frac(LAP_STOP)}&Prime;</b> on both halves) in your walnut end
offcuts. Confirm every joint goes together by firm hand pressure with no mallet and sits
dead flush front and back.</li>
</ol>
{figure(lap, "The half lap that makes the interior grid. Each part gives up half its 9&Prime; width where they cross &mdash; the shelf keeps the front half, the divider the back half.")}
<p>Once the walnut test fits cleanly, lock the jig knobs and leave the width alone for
the rest of the build.</p>"""))

    steps.append(step(7, "Rout the seven housings in each stile", f"""
<p>Each is {frac(T)}&Prime; wide (your real thickness) &times; <b>1/4&Prime; deep</b>,
straight through front to back. Measured from the <b>bottom end</b> to the <b>lower
edge</b> of each:</p>
{figure(svg_stile(), "The stile lying flat, as you actually rout it. The two brass housings at the ends run off the board, so they are rabbets rather than trenches.", raster=False)}
{figure(jp, "Rout both stiles at once: side by side, inner faces up, bottom ends against a common stop. Now the housings are at identical heights by construction rather than by measurement &mdash; which is exactly the error that makes a twelve-cell grid read as crooked.")}
<div class="callout"><span class="k">Support both ends on the rabbets</span>
<p>For the 0 and {frac(STILE_DADO[-1])}&Prime; end rabbets, clamp a same-thickness scrap
flush against the end of the ganged stiles so the jig and router base stay flat and the
exit edge cannot tear out. Take the 1/4&Prime; depth in two light passes.</p></div>"""))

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
the thickness in <b>3 or 4 stepped depth passes</b> (~3/16&Prime; per pass) over a flat
sacrificial backer. {ROWS-1} in the shelves, {ROWS-1} in the divider.</p>
{figure(svg_slots(), "The shelves are slotted from the BACK edge, the divider from the FRONT. Get this backwards and the grid will not assemble.", raster=False)}
<div class="tablewrap"><table>
<thead><tr><th>Cut in</th><th>From which edge</th><th>Position</th></tr></thead>
<tbody>
<tr><td>The {ROWS-1} shelves</td><td class="n">BACK</td>
<td class="n">{frac(SLOT_FROM_END)} to {frac(SLOT_FROM_END + T)} from either end (identical &mdash; use one stop)</td></tr>
<tr><td>The divider</td><td class="n">FRONT</td>
<td class="n">{", ".join(frac(v) for v in DIV_SLOTS)} from the bottom end (or transfer directly from stiles)</td></tr>
</tbody></table></div>
<p class="mono" style="color:var(--muted);font-size:.85rem">Positions are to the lower /
nearer edge of each slot. Nominal overlap is {frac(LAP_DEPTH)}&Prime;; router stop depth
is <b>{frac(LAP_STOP)}&Prime;</b> with a 1/2&Prime; bit.</p>
{figure(js_, "The slot setup: clamp a stop block across the jig rails to halt the bushing at the exact depth, with a flat sacrificial board underneath because these cuts go all the way through.")}
<div class="callout" style="border-left-color:var(--accent)">
<span class="k" style="color:var(--accent)">Stop at {frac(LAP_STOP)}&Prime; on both pieces (no chiseling)</span>
<p>A 1/2&Prime; round bit leaves 1/4&Prime;-radius corners at the end of a stopped cut.
Stopping <b>both</b> the shelf slots and the divider slots at <b>{frac(LAP_STOP)}&Prime;</b>
(<span class="mono">DEPTH / 2 + bit radius</span>) pushes the straight slot walls cleanly
to the {frac(LAP_DEPTH)}&Prime; midpoint so the parts close flush without chiseling 20
inside corners. The extra 1/4&Prime; pocket stays completely sealed inside the
3/4&Prime; &times; 3/4&Prime; crossing core and is invisible from every cell.</p></div>
<div class="callout"><span class="k">Transfer divider marks directly from a routed stile</span>
<p>If your stock is under 0.750&Prime;, laying out the divider from the nominal table
shifts every slot by <span class="mono">0.750&Prime; &minus; T<sub>actual</sub></span>.
Instead, dry-fit the bottom rail into one stile, seat the divider into the bottom rail's
3/16&Prime; housing, and knife-mark the {ROWS-1} shelf lower edges directly off the stile
dadoes.</p></div>
<div class="callout"><span class="k">Why not the track saw or mitre saw</span>
<p>A round saw blade enters over an inch further on the top face than on the bottom, so
a stopped cut leaves an arc far past {frac(LAP_DEPTH)}&Prime;. Keep these on the plunge
router with the bushing jig.</p></div>"""))

    steps.append(step(10, "Dry fit twice, then pre-sand the interior", f"""
<p><b>First just the egg crate.</b> Stand the {ROWS-1} shelves up in order, line the
divider up behind them with its notches on the shelves, and <b>push it forward
{frac(LAP_DEPTH)}&Prime; until everything is flush.</b> It goes together by hand and
stands square on its own.</p>
{figure(egg, "The only motion that works. The shelf slots open toward the back and the divider's notches open toward the front, so the two engage by sliding along the depth axis &mdash; divider in from the back, travelling forward.")}
<div class="callout"><span class="k">The divider cannot drop in from above</span>
<p>It is full depth everywhere except at its {ROWS-1} notches, and a full-depth section
can't pass a shelf &mdash; the shelf's slot only removes the back half. Assemble the grid
with a horizontal slide, never a vertical drop.</p></div>
<p>Measure the openings while it's dry; they should all be {frac(OPENING_W)} &times; {frac(OPENING_H)}&Prime;.</p>
<p><b>Then the whole carcass</b>, dry, no glue.</p>
{figure(svg_square(), raster=False, cap="The only check that catches a racked case. Measure corner to corner both ways; if the numbers differ, push on the long diagonal until they agree.")}
<p>Fix problems now. Once glue is on {2*(ROWS+1)} housings you have minutes, not hours.</p>
<div class="callout" style="border-left-color:var(--accent)">
<span class="k" style="color:var(--accent)">Pre-sand interior faces before glue-up</span>
<p>Sanding inside {COLS*ROWS} narrow {frac(OPENING_W)} &times; {frac(OPENING_H)} &times;
{frac(DEPTH)}&Prime; tunnels after assembly is miserable. Disassemble after the dry fit,
sand every <b>inside</b> cell face 120 &rarr; 180 &rarr; 220, and ease the inside front
edges lightly (a pass of the smoothing plane, 45&deg; chamfer bit, or 220 grit). Keep all
dado, rabbet, and lap gluing faces crisp and bare.</p></div>"""))

    steps.append(step(11, "Glue up, in two stages", f"""
<p>Do it in two stages. Landing {2*(ROWS+1)} housings and {2*(ROWS-1)} lap joints in one
go is the most stressful glue-up in the project, and it is avoidable. Use <b>Titebond
Extend or liquid hide glue</b> &mdash; you want the open time.</p>
<p><b>Stage one &mdash; the egg crate, registered with the dry stiles.</b></p>
<ul class="tight">
<li>Glue the {2*(ROWS-1)} lap cheek walls lightly and slide the divider forward into the
shelves.</li>
<li><b>Register the front edges face-down on a flat bench (or against a flat caul).</b>
Because the {frac(LAP_STOP)}&Prime; over-cut slots meet tangentially at the corners
rather than on a flat bottom stop, clamping hard without a flat reference can push the
divider slightly past flush.</li>
<li><b>Slip the unglued stiles onto the shelf ends</b> (line the dadoes with painter's
tape or wax paper against squeeze-out) while the egg crate cures. That locks the cured
grid twist-free and at the exact stile dado pitch.</li>
</ul>
<p><b>Stage two &mdash; the carcass.</b></p>
{figure(expl, "One stile flat on the bench; the two end rails and the cured egg crate into their housings; the second stile lowered onto all seven shelf ends at once.")}
<ul class="tight">
<li>Apply thin glue inside every stile housing <b>and both 3/16&Prime; end-rail divider
housings</b> &mdash; less squeeze-out to clean than coating the shelf ends.</li>
<li>Lower the second stile onto all {ROWS+1} horizontal ends at once.</li>
</ul>
{figure(svg_clamping(), raster=False, cap="Clamp at every housing, with a caul down each stile. Four F-clamps (24 in and 12 in) plus 24 in quick-release clamps easily span the width with cauls.")}
<ul class="tight">
<li>Check the diagonals and rack it square before the glue grabs.</li>
<li>Wipe squeeze-out inside the cells now with a damp rag. Dried glue blocks finish and
shows as pale patches.</li>
</ul>
<p>Leave it overnight.</p>"""))

    if DOCS:
        steps.append(step(12, "Finish", f"""
<p>No base and no legs &mdash; it sits flat. That is one whole operation you do not have
to do on your first piece.</p>
<ul class="tight">
<li>Flush any proud joint edges, sand exterior faces 120 &rarr; 180 &rarr; 220, and break
every remaining sharp edge.</li>
<li>Vacuum, then wipe with a barely damp cloth and let it dry.</li>
</ul>
<div class="callout"><span class="k">Oil will turn pine orange</span>
<p>This single choice decides whether it reads as considered or as a hardware-store
shelf. Oil and oil-based varnish amber pine badly and blotch it. Use a <b>water-based
clear</b>, a white or liming wax, or the traditional soap or lye finish that keeps
nordic pine pale.</p></div>
<p>If it sits on a closet floor, put a couple of thin strips underneath to keep it off
the deck &mdash; dust and damp both find end grain first.</p>"""))
    else:
        steps.append(step(12, "Base, then finish", f"""
{figure(base, "The legs spring straight off the underside on angled steel plates. No blocks and no interior cleats &mdash; solid walnut holds #8 &times; 3/4 in screws cleanly without sacrificing bottom-cell bottle clearance.")}
<ul class="tight">
<li><b>Mount the plates straight to the 3/4&Prime; bottom rail (no cleats).</b> Inset
each plate <b>1/2&Prime; from the left/right side edges</b> (and 3/8&Prime;&ndash;1/2&Prime;
from front/back) so the entire plate sits on the bottom rail's face grain, clear of the
1/2&Prime; stile end-grain strip and rabbet seam. Orient each plate so its leg leans out
toward the nearest corner (check your specific plate hardware &mdash; some mount square
with a corner-tilted boss, others rotate 45&deg;).</li>
<li><b>Pre-drill and fasten with #8 &times; 3/4&Prime; wood screws.</b> Verify screw
protrusion through your actual plate thickness and head style first so every tip stops
~1/8&Prime; shy of the bottom cell floor. Do not over-torque.</li>
<li>Screw in the legs. Stand it on a flat floor; if it rocks, trim or sand the long foot
<b>flat and parallel to the floor</b> &mdash; not square to the leg.</li>
<li>Flush any slightly proud stile ends on the top/bottom with your No. 4 smoothing
plane, sand exterior faces 120 &rarr; 180 &rarr; 220, and ease the remaining outer
edges.</li>
<li>Vacuum, wipe dust-free, and apply two or three thin coats of hardwax oil or wiping
varnish, scuffing lightly between coats. (Wear a respirator while sanding walnut.)</li>
</ul>
<p>Cherry keeps darkening for about a year. That's normal, and it's the good part.</p>"""))

    BLURB = (f"""<p>Ten cells sized so letter and A4 sit flat with the long edge
left to right &mdash; which is the trick that lets {frac(DEPTH)}&Prime; boards hold
11&Prime; paper. The five shelves are housed into the stiles, the interior grid is a
half-lapped egg crate, and the end rails land in a rabbet.</p>
<p>It is the same joinery as the walnut wine rack at a different scale, which is exactly
why it is the right thing to build first.</p>""" if DOCS else """<p>The five shelves are
housed into the stiles. The interior grid is a half-lapped egg crate &mdash; one
continuous divider notched into the shelves where they cross. At the top and bottom the
rails land in a rabbet, so the outside of the case shows nothing but two continuous
vertical lines.</p>""")

    LEGS_SECTION = "" if DOCS else f"""<section class="step" style="border-top-width:2px">
<div class="num-badge" style="color:var(--accent);background:transparent;border:1px solid var(--accent)">ALT</div>
<div class="step-body">
<h2>Variant &mdash; shop-made pine square legs</h2>
<p>Instead of bought turned legs, you can make four slender tapered square pine
legs ({frac(SQ_TOP)}&Prime; tapering to {frac(SQ_BOT)}&Prime;) and mount them
with the <b>same 8&deg; angled steel plates and hanger bolts</b> as the walnut
build. Using the plates keeps the underside completely open &mdash; no apron
rails, no glue blocks, and no compound-angle top shoulder cuts.</p>
{figure(spine, "The rack in pine with shop-made splayed tapered square legs on angled steel plates.")}

<h3>Stock</h3>
<p>Start with clear straight-grained pine milled to {frac(SQ_TOP)}&Prime; square
(laminate two strips of {frac(T)}&Prime; board and plane to {frac(SQ_TOP)}&Prime;,
or trim a straight nominal 2&times;2 slightly). Leave the top end cut dead square
at 90&deg; &mdash; the mounting plate supplies the {SQ_SPLAY:.0f}&deg; splay.</p>

<h3>Taper all four faces equally</h3>
{figure(svg_scandi_leg(), "Continuous four-face taper from 1-3/8 in at the square top shoulder to 3/4 in at the foot, with a centred 5/16 in hanger bolt.", raster=False)}
<p>Mark 5/16&Prime; in from each edge at the foot and taper continuously from top
to bottom on all four faces with a track saw tapering sled or a hand plane.
Ease every long arris lightly afterwards &mdash; pine dents easily and crisp
corners chip when the rack is moved.</p>

<h3>Mounting on the angled plates</h3>
{figure(sbase, "The same 8-degree angled steel mounting plates used on the walnut build, with nothing between the legs.")}
<p>Bore a centred pilot hole straight into the square top of each leg and drive
in a 5/16&Prime; hanger bolt. For a pine carcass (softer than walnut), fit flush
<b>1/2&Prime; knife-thread inserts</b> (#10-24 or M5) into the underside of the
bottom rail instead of wood screws so the threads hold without adding bulky
cleats inside the bottom cells. Spin the legs on and trim the feet <b>flat and
parallel to the floor</b> so all four sit without rocking.</p>
</div></section>"""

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

{figure(hero, "The piece as designed: stiles running full height, an egg-crate interior, and bought legs on angled plates.")}

<h3>What it is</h3>
{BLURB}

{figure(svg_elevation(), "Front elevation. The case is 29-1/4&Prime;; the legs set the rest of the height, so buy them first.", raster=False)}

{"".join(steps)}

{LEGS_SECTION}

<section class="step" style="border-top-width:2px">
<div class="num-badge" style="color:var(--warning);background:transparent;border:1px solid var(--warning)">!</div>
<div class="step-body">
<h2>Common setup problems</h2>
<p>Check these points during dry assembly.</p>
<ol class="risks">
<li><b>Boards not all the same width.</b> Shelves sit proud or shy at the front. Fixed in
step 2, nowhere else.</li>
<li><b>Housings cut to nominal 3/4&Prime; instead of your real thickness.</b> Sloppy joints
throughout. Step 4.</li>
<li><b>Stiles routed separately.</b> Shelves land at slightly different heights left to
right and the whole grid looks off. Step 7 &mdash; clamp them together.</li>
<li><b>Rabbetting the end rails by mistake.</b> Only the stiles get end rabbets; the end
rails have plain square ends. Step 8.</li>
<li><b>Lap slots cut from the wrong edge or stopped short of {frac(LAP_STOP)}&Prime;.</b>
Shelves from the back, divider from the front, both stopped at {frac(LAP_STOP)}&Prime;
to clear the 1/2&Prime; bit radius. Step 9.</li>
<li><b>Rushing the glue-up.</b> Long-open-time glue, dry fit twice, and pre-sand interior
faces first.</li>
</ol>
</div></section>

<footer>
<p>Allow separate sessions for preparing stock, making jigs, cutting joints,
glue-up and finishing. Follow the glue and finish manufacturers' curing times.</p>
<p>Check the current model and your material sizes before cutting.</p>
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
