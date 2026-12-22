"""Generate tongs drawings and cut list from the numeric OpenSCAD export."""
import ast
from fractions import Fraction
from html import escape
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from guide_pages import write_guide


def inches(value):
    fraction = Fraction(value).limit_denominator(1024)
    whole, remainder = divmod(fraction.numerator, fraction.denominator)
    if not remainder:
        return str(whole)
    return (f'{whole} ' if whole else '') + f'{remainder}/{fraction.denominator}'


def svg_file(name, height, title, description, content):
    (HERE / 'renders' / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>
<style>text{{font:18px system-ui,sans-serif;fill:#263a3b}} .small{{font-size:15px;fill:#53696a}} .line{{stroke:#476368;stroke-width:1.5;fill:none}} .dim{{stroke:#53696a;stroke-width:1;fill:none}} .accent{{stroke:#315d6a;stroke-width:2;fill:none}}</style>
<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="#315d6a"/></marker></defs>
<rect width="1200" height="{height}" fill="#faf8f3"/>{content}</svg>\n''')


def main():
    for folder in ('renders', 'exports'):
        (HERE / folder).mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(['openscad', '-o', str(Path(tmp) / 'metadata.csg'),
                                 '-D', 'mode="metadata"', str(HERE / 'wooden_tongs.scad')],
                                capture_output=True, text=True, check=True)
    if 'ERROR:' in result.stderr:
        raise RuntimeError(result.stderr)
    lines = [line.removeprefix('ECHO: ') for line in result.stderr.splitlines()
             if line.startswith('ECHO: ')]
    if len(lines) != 1:
        raise RuntimeError(result.stderr)
    values = ast.literal_eval(lines[0])
    length, width, thick, taper, tip, spacer, heel, nose, angle, gap, profile, wedge = values
    names = ['length', 'arm_width', 'arm_thickness', 'taper_length', 'tip_width',
             'spacer_length', 'heel_gap', 'spacer_front_gap', 'splay_degrees',
             'tip_gap', 'arm_profile', 'spacer_profile']
    (HERE / 'exports' / 'dimensions.json').write_text(json.dumps(
        {'units': 'inches (angle in degrees)', 'dimensions_status': 'proposed, not measured as built',
         **dict(zip(names, values))}, indent=2) + '\n')
    cut_list = f'''# Wooden tongs — proposed cut list

Generated from `wooden_tongs.scad` by `generate.py`. These are adjustable model
dimensions, not measurements of the built example. Sizes below are finished
targets; leave allowance for sawing, planing and sanding.

| Part | Quantity | Length × width × thickness | Notes |
|---|---|---|---|
| Arm | 2 | {inches(length)} × {inches(width)} × {inches(thick)} in | Grain along length; matching straight-grained stock |
| Spacer | 1 | {inches(spacer)} × {inches(width)} × {inches(nose)} in blank | Taper gap thickness from {inches(heel)} in at heel to {inches(nose)} in at front |

The edge taper occupies the final {inches(taper)} in of each arm and leaves
{inches(tip)} in of width at the tip. Arm thickness stays constant before sanding.
The spacer sets each arm at approximately {angle:.2f}° to the centreline, with
an unloaded tip gap of approximately {gap:.2f} in in this rigid model.
Test the real wood's flex before glue-up. Small sanded radii are not modeled.
'''
    (HERE / 'CUTLIST.md').write_text(cut_list)

    # Profiles and labels share a single CAD export, including edited parameters.
    scale = 1020 / length

    def polygon(points, x, y, factor=scale, fill='#dfc7a1'):
        coords = ' '.join(f'{x + px * factor:.3f},{y - py * factor:.3f}' for px, py in points)
        return f'<polygon points="{coords}" fill="{fill}" stroke="#476368" stroke-width="1.5"/>'

    svg_file('layout.svg', 570, 'Proposed arm profile and spacer',
             'Dimensioned side profile and top view of spacer from OpenSCAD. All dimensions are proposed, not measured as built.',
             f'''<text x="70" y="40">Arm profile · make two</text>
<text x="70" y="68" class="small">Proposed CAD dimensions · inches · grain runs along the arm</text>
{polygon(profile, 70, 230)}
<path d="M70 260 H1090 M70 250 V270 M1090 250 V270" class="dim"/>
<text x="580" y="287" text-anchor="middle">{inches(length)} in</text>
<path d="M{70+(length-taper)*scale} 105 V85 H1090 V105" class="dim"/>
<text x="{1090-taper*scale/2}" y="78" text-anchor="middle">{inches(taper)} in taper</text>
<path d="M50 230 V{230-width*scale}" class="dim"/>
<text x="70" y="325">Arm width {inches(width)} in · tip width {inches(tip)} in · thickness {inches(thick)} in</text>
<text x="70" y="382">Spacer · top view</text>
{polygon(wedge, 70, 465, 140, '#bfd7dc')}
<text x="370" y="425">Length {inches(spacer)} in · height {inches(width)} in</text>
<text x="370" y="455">Gap thickness: {inches(heel)} in at heel → {inches(nose)} in at front</text>
<text x="370" y="485" class="small">Shape on a longer offcut, then cut free.</text>
<text x="70" y="545" class="small">Small edge radii are formed by sanding and are omitted from the CAD.</text>''')

    a = math.radians(angle)
    upper = [(x*math.cos(a)-y*math.sin(a), heel/2+x*math.sin(a)+y*math.cos(a))
             for x,y in [(0,0),(length,0),(length,thick),(0,thick)]]
    lower = [(x,-y) for x,y in upper]
    svg_file('assembly.svg', 390, 'Open tongs viewed from above',
             'The spacer splays two constant-thickness arms. This rigid layout does not model flex.',
             f'''<text x="70" y="42">Open assembly · top view</text>
<text x="70" y="72" class="small">Proposed layout · spacer highlighted · no flex simulation</text>
{polygon(lower,70,210)}{polygon(upper,70,210)}{polygon(wedge,70,210,fill='#bfd7dc')}
<path d="M70 210 H1100" stroke="#53696a" stroke-dasharray="6 6" fill="none"/>
<text x="70" y="330">Each arm splays {angle:.2f}° · unloaded tip gap ≈ {gap:.2f} in</text>
<text x="70" y="362" class="small">Fit and test the actual wood before choosing final thickness and spacer taper.</text>''')

    # End view is a schematic fixture, using the CAD arm cross-section.
    f = min(250 / width, 150 / thick)
    t, w = thick*f, width*f
    x, bottom = 600, 400
    top = bottom - w
    jaw_top = bottom - tip*f*.65
    bench = bottom + 85
    svg_file('planing.svg', 680, 'Paired arms held upright for edge planing',
             'End view before tapering. Two broad faces touch. Scrap jaws squeeze across the pair below the exposed upper edges. Clamp hardware, hand plane and bench fastening are omitted.',
             f'''<text x="70" y="42">Edge-planing setup · end view before tapering</text>
<text x="70" y="73" class="small">Length runs into the page. The broad faces touch; the narrow upper edges are cut.</text>
<rect x="{x-t-190}" y="{jaw_top}" width="190" height="{bench-jaw_top}" fill="#e7dfd0" stroke="#476368"/>
<rect x="{x+t}" y="{jaw_top}" width="190" height="{bench-jaw_top}" fill="#e7dfd0" stroke="#476368"/>
<rect x="{x-t}" y="{bottom}" width="{2*t}" height="{bench-bottom}" fill="#e7dfd0" stroke="#476368"/>
<rect x="{x-t}" y="{top}" width="{t}" height="{w}" fill="#dfc7a1" stroke="#476368"/>
<rect x="{x}" y="{top}" width="{t}" height="{w}" fill="#dfc7a1" stroke="#476368"/>
<path d="M{x-t} {top} H{x+t}" class="accent"/>
<path d="M{x+t+8} {top} L800 125 H1000" class="dim"/>
<text x="810" y="115">Plane these exposed edges</text>
<path d="M{x-t-300} {bottom-tip*f*.3} H{x-t-205}" class="accent" marker-end="url(#arrow)"/>
<path d="M{x+t+300} {bottom-tip*f*.3} H{x+t+205}" class="accent" marker-end="url(#arrow)"/>
<path d="M{x+t} {bottom+60} L800 530 H1060" class="dim"/>
<text x="810" y="555" class="small">Packing strip supports lower edges</text>
<path d="M300 {bench+3} H900" class="line"/>
<text x="70" y="590" class="small">Clamp force acts across the sandwich. Keep jaws below the finished taper.</text>
<text x="70" y="620" class="small">Schematic: plane, clamp hardware and bench fastening omitted.</text>
<text x="70" y="650" class="small">Secure the jaw assembly to the bench separately before planing.</text>''')

    for extension in ('stl', '3mf'):
        result = subprocess.run(['openscad', '-o', str(HERE/'exports'/f'wooden_tongs.{extension}'),
                                 str(HERE/'wooden_tongs.scad')], capture_output=True, text=True, check=True)
        if 'ERROR:' in result.stderr:
            raise RuntimeError(result.stderr)
    write_guide(HERE/'BUILD.md', HERE/'guide.html', navigation=[
        ('Project', 'README.md'), ('Editable guide', 'BUILD.md'), ('Cut list', 'CUTLIST.md')])
    print(f'Generated drawings, cut list, guide and meshes in {HERE}')


if __name__ == '__main__':
    main()
