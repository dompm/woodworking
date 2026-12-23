"""Generate tongs drawings and cut list from the numeric OpenSCAD export."""
import ast
from fractions import Fraction
from html import escape
import json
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
    length, width, thick, taper, tip, spacer, spacer_thick, heel_radius, profile, wedge = values
    names = ['length', 'arm_width', 'arm_thickness', 'taper_length', 'tip_width',
             'spacer_length', 'spacer_thickness', 'handle_roundover', 'arm_profile', 'spacer_profile']
    (HERE / 'exports' / 'dimensions.json').write_text(json.dumps(
        {'units': 'inches', 'dimensions_status': 'arm dimensions and spacer thickness confirmed; spacer length and tip profile estimated',
         **dict(zip(names, values))}, indent=2) + '\n')
    cut_list = f'''# Wooden tongs — cut list

Generated from `wooden_tongs.scad` by `generate.py`. Finished sizes below;
leave allowance for sawing, planing and sanding. Adjust spacer length and tip
taper to suit your grip.

| Part | Quantity | Length × width × thickness | Notes |
|---|---|---|---|
| Arm | 2 | {inches(length)} in × {inches(width)} in × {thick*25.4:.2f} mm | Grain along length; matching straight-grained stock |
| Spacer | 1 | {inches(spacer)} × {inches(width)} × {inches(spacer_thick)} in | Rectangular; parallel glue faces |

The edge taper occupies the final {inches(taper)} in of each arm and leaves
{inches(tip)} in of width at the tip. Arm thickness stays constant before sanding.
The rectangular spacer sets an unloaded gap of {inches(spacer_thick)} in
between the arms. Test the squeeze before glue-up.
After glue-up, round the four edges around the handle's end face; the model uses
a {inches(heel_radius)} in radius. Round across the glue lines as one joined piece.
'''
    (HERE / 'CUTLIST.md').write_text(cut_list)

    # Profiles and labels share a single CAD export, including edited parameters.
    scale = 1020 / length

    def polygon(points, x, y, factor=scale, fill='#dfc7a1'):
        coords = ' '.join(f'{x + px * factor:.3f},{y - py * factor:.3f}' for px, py in points)
        return f'<polygon points="{coords}" fill="{fill}" stroke="#476368" stroke-width="1.5"/>'

    svg_file('layout.svg', 570, 'Arm profile and spacer',
             'Arm and rectangular spacer dimensions from OpenSCAD.',
             f'''<text x="70" y="40">Arm profile · make two</text>
<text x="70" y="68" class="small">Grain runs along the arm</text>
{polygon(profile, 70, 230)}
<path d="M70 260 H1090 M70 250 V270 M1090 250 V270" class="dim"/>
<text x="580" y="287" text-anchor="middle">{inches(length)} in</text>
<path d="M{70+(length-taper)*scale} 105 V85 H1090 V105" class="dim"/>
<text x="{1090-taper*scale/2}" y="78" text-anchor="middle">{inches(taper)} in taper</text>
<path d="M50 230 V{230-width*scale}" class="dim"/>
<text x="70" y="325">Arm width {inches(width)} in · tip width {inches(tip)} in · thickness {thick*25.4:.2f} mm</text>
<text x="70" y="382">Spacer · top view</text>
{polygon(wedge, 70, 465, 140, '#bfd7dc')}
<text x="370" y="425">Length {inches(spacer)} in · height {inches(width)} in</text>
<text x="370" y="455">Thickness {inches(spacer_thick)} in throughout · parallel glue faces</text>
<text x="370" y="485" class="small">Adjust spacer length to suit your grip.</text>
<text x="70" y="545" class="small">After glue-up: round the four handle-end edges, {inches(heel_radius)} in radius in the model.</text>''')

    upper = [(x, spacer_thick/2+y)
             for x,y in [(0,0),(length,0),(length,thick),(0,thick)]]
    lower = [(x,-y) for x,y in upper]
    r = heel_radius*scale
    low, high = 210-(spacer_thick/2+thick)*scale, 210+(spacer_thick/2+thick)*scale
    heel_clip = (f'<defs><clipPath id="heel"><path d="M{70+r} {low} H1090 V{high} H{70+r} '
                 f'A{r} {r} 0 0 1 70 {high-r} V{low+r} A{r} {r} 0 0 1 {70+r} {low} Z"/></clipPath></defs>')
    svg_file('assembly.svg', 390, 'Open tongs viewed from above',
             'A rectangular spacer separates two parallel arms.',
             f'''<text x="70" y="42">Open assembly · top view</text>
<text x="70" y="72" class="small">Rectangular spacer highlighted</text>
{heel_clip}<g clip-path="url(#heel)">{polygon(lower,70,210)}{polygon(upper,70,210)}{polygon(wedge,70,210,fill='#bfd7dc')}</g>
<path d="M70 210 H1100" stroke="#53696a" stroke-dasharray="6 6" fill="none"/>
<text x="70" y="330">Parallel arms at rest · gap {inches(spacer_thick)} in</text>
<text x="70" y="362" class="small">Test the actual wood's spring action before glue-up.</text>''')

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
