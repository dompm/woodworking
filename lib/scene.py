"""
Beauty render of a piece from this repo.

Imports the per-part STLs written by lib/export_casework.scad (wine rack,
document unit), builds a procedural wood shader (no external texture files),
uses the shared studio presentation, and renders with Cycles.

--parts and --out are relative to the repo root, so a project's render_beauty.sh
points them inside its own directory.  Normally you would run that script rather
than calling this directly.

    /Applications/Blender.app/Contents/MacOS/Blender -b -P lib/scene.py -- \
        --parts projects/wine-rack/exports/parts --wood walnut \
        --out projects/wine-rack/renders/beauty_walnut.png --samples 256

Grain runs along each board's own long axis, so there is one material per axis.
The wine rack needs two: every carcass part has its 9" dimension front to back,
so the rings always band across Y and only the length axis changes. Bedside
panels use their own X and Z directions to keep the grain aligned with each
board.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_style
from wood_materials import SPECIES, wood_material as make_wood

# --------------------------------------------------------------------------
# args
# --------------------------------------------------------------------------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--wood", default="walnut")
ap.add_argument("--out", default="projects/wine-rack/renders/beauty.png")
ap.add_argument("--samples", type=int, default=256)
ap.add_argument("--res", default="1800x1350")
ap.add_argument("--parts", default="projects/wine-rack/exports/parts")
ap.add_argument("--view", default="hero",
                choices=["hero", "front", "detail", "wide",
                         "bedside_hero", "bedside_front", "bedside_detail",
                         "saltbox_hero", "saltbox_detail", "saltbox_front"])
ap.add_argument("--model", default="winerack", choices=["winerack", "bedside", "saltbox"])
ap.add_argument("--bottles", default="1")
ap.add_argument("--legs", default="wood", choices=["wood", "metal"])
args = ap.parse_args(argv)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(ROOT, args.parts)
RES_X, RES_Y = (int(v) for v in args.res.split("x"))

if args.wood not in SPECIES:
    raise SystemExit("scene: unknown wood %r -- have %s"
                     % (args.wood, ", ".join(sorted(SPECIES))))


def srgb_to_linear(c):
    return tuple(
        (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c
    ) + (1.0,)


# --------------------------------------------------------------------------
# scene reset
# --------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
render_style.configure(scene, samples=max(64, args.samples), width=RES_X, height=RES_Y)

# --------------------------------------------------------------------------
# import
# --------------------------------------------------------------------------
def import_stl(path):
    before = set(bpy.data.objects)
    if hasattr(bpy.ops.wm, "stl_import"):
        bpy.ops.wm.stl_import(filepath=path, global_scale=0.001)
    else:
        bpy.ops.import_mesh.stl(filepath=path, global_scale=0.001)
    new = list(set(bpy.data.objects) - before)
    return new[0] if new else None


def shade_smooth(obj, angle_deg=32):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()
    for op in ("shade_auto_smooth", "shade_smooth_by_angle"):
        if hasattr(bpy.ops.object, op):
            try:
                getattr(bpy.ops.object, op)(angle=math.radians(angle_deg))
                return
            except Exception:
                pass


def align_axis_to_z(obj):
    """Rotate a tilted leg mesh back to vertical in object-local space and move
    the tilt onto the object transform so Object-space grain runs along the
    leg's own axis instead of slicing diagonally across horizontal rings."""
    verts = [v.co for v in obj.data.vertices]
    if len(verts) < 4:
        return
    zs = [v.z for v in verts]
    zmin, zmax = min(zs), max(zs)
    span = zmax - zmin
    if span <= 1e-6:
        return
    band = span * 0.15
    top = [v for v in verts if v.z >= zmax - band]
    bot = [v for v in verts if v.z <= zmin + band]
    if not top or not bot:
        return
    c_top = sum(top, Vector()) / len(top)
    c_bot = sum(bot, Vector()) / len(bot)
    axis = (c_top - c_bot).normalized()
    q = Vector((0.0, 0.0, 1.0)).rotation_difference(axis)
    inv = q.inverted().to_matrix().to_4x4()
    obj.data.transform(inv)
    obj.data.update()
    obj.rotation_euler = q.to_euler()


MODELS = {
    "winerack": dict(
        groups={
            "wood_z": ["stile0", "stile1", "divider",
                       "leg0", "leg1", "leg2", "leg3", "blocks"],
            "wood_x": ["horiz%d" % i for i in range(7)] + ["frame", "frame_x"],
            "wood_y": ["frame_y"],
            "brass": ["brass"],
            "steel": ["steel"],
            "glass": ["bottles"],
        },
        smooth={"leg0", "leg1", "leg2", "leg3", "brass", "bottles"},
    ),
    "bedside": dict(
        groups={
            "wood_xq": ["top", "bottom"],
            "wood_zq": ["left", "right"],
            "powder": ["legs"],
            "brass": ["glides"],
        },
        smooth={"legs", "glides"},
    ),
    "saltbox": dict(
        groups={
            "wood_x": [
                "short_bottom", "short_mid0", "short_mid1", "short_lid",
                "tall_bottom", "tall_mid0", "tall_mid1", "tall_mid2", "tall_lid",
            ],
            "brass": ["short_brass", "tall_brass"],
            "steel": ["short_steel", "tall_steel"],
        },
        smooth={
            "short_bottom", "short_mid0", "short_mid1", "short_lid",
            "tall_bottom", "tall_mid0", "tall_mid1", "tall_mid2", "tall_lid",
            "short_brass", "tall_brass", "short_steel", "tall_steel",
        },
    ),
}
GROUPS = MODELS[args.model]["groups"]
if args.legs == "wood" and args.model == "winerack":
    GROUPS = {group: list(names) for group, names in GROUPS.items()}
    GROUPS["wood_zq"] = [name for name in GROUPS["wood_z"] if name.startswith("leg")]
    GROUPS["wood_z"] = [name for name in GROUPS["wood_z"] if not name.startswith("leg")]
if args.legs == "metal" and args.model == "winerack":
    LEGS = ["leg%d" % i for i in range(4)]
    GROUPS = dict(GROUPS)
    GROUPS["wood_z"] = [n for n in GROUPS["wood_z"] if n not in LEGS]
    GROUPS["brass"] = []
    GROUPS["powder"] = LEGS + GROUPS.pop("steel")
SMOOTH = MODELS[args.model]["smooth"]

imported = {}
for group, names in GROUPS.items():
    if group == "glass" and args.bottles == "0":
        continue
    for name in names:
        path = os.path.join(PARTS, name + ".stl")
        if not os.path.exists(path):
            print("missing:", path)
            continue
        obj = import_stl(path)
        obj.name = name
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        # The STL importer applies global_scale to the OBJECT transform and
        # leaves the mesh in millimetres.  Object texture coordinates are taken
        # from mesh-local space, so without baking the scale in, the wood grain
        # is ~1000x too fine and averages out to flat colour.
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        # per-object origin so each board gets its own texture space
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
        if args.model == "winerack" and name.startswith("leg"):
            align_axis_to_z(obj)
        if name in SMOOTH:
            shade_smooth(obj)
        imported.setdefault(group, []).append(obj)

all_objs = [o for objs in imported.values() for o in objs]
if not all_objs:
    raise SystemExit("nothing imported from %s" % PARTS)

# drop the whole assembly so the feet sit flush on z = 0.
# Refresh matrix_world first (legs may carry an object rotation) and sample
# actual vertices rather than bound_box corners, which overhang on rotated legs.
bpy.context.view_layer.update()
min_z = min(
    (o.matrix_world @ v.co).z for o in all_objs for v in o.data.vertices
)
for o in all_objs:
    o.location.z -= min_z
# matrix_world is cached; without this the bounds below are the pre-shift ones
# and every light and the camera get sized to the wrong height
bpy.context.view_layer.update()

xs = [(o.matrix_world @ Vector(c)).x for o in all_objs for c in o.bound_box]
ys = [(o.matrix_world @ Vector(c)).y for o in all_objs for c in o.bound_box]
zs = [(o.matrix_world @ Vector(c)).z for o in all_objs for c in o.bound_box]
CX, CY = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
TOP = max(zs)
print("bounds  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f"
      % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
FULL_SCALE = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) / 0.22


# --------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------
def new_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf


def wood_material(name, axis, cut='flat', face_axis=None):
    return make_wood(name, args.wood, axis, cut=cut, face_axis=face_axis)


def brass_material():
    mat, nt, bsdf = new_mat("brass")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.82, 0.66, 0.32))
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.22
    return mat


def steel_material():
    mat, nt, bsdf = new_mat("steel")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.16, 0.17, 0.19))
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.45
    return mat


def powder_material():
    """Satin black powder coat.  Metallic = 0 on purpose -- powder coat is a
    pigmented film over the steel, so it reflects like paint, not like metal.
    Setting Metallic = 1 here is what makes rendered black legs look like
    chrome that has been tinted."""
    mat, nt, bsdf = new_mat("powder")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.048, 0.050, 0.055))
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.38
    return mat


def glass_material():
    """Bottle glass.  The bottles are solid meshes, so plain transmission makes
    them glow like lanterns.  Volume absorption is what actually makes a wine
    bottle read as near-black with green edges."""
    mat, nt, bsdf = new_mat("glass")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.30, 0.42, 0.30))
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["IOR"].default_value = 1.52
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = srgb_to_linear((0.16, 0.38, 0.18))
    vol.inputs["Density"].default_value = 55.0
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return mat


MATS = {
    "wood_x": wood_material("wood_x", "X"),
    "wood_y": wood_material("wood_y", "Y"),
    "wood_z": wood_material("wood_z", "Z", face_axis="X"),
    "wood_zq": wood_material("wood_zq", "Z", cut='rift'),
    "wood_xq": wood_material("wood_xq", "X"),
    "brass": brass_material(),
    "steel": steel_material(),
    "powder": powder_material(),
    "glass": glass_material(),
}
for group, objs in imported.items():
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(MATS[group])


# --------------------------------------------------------------------------
# set
# --------------------------------------------------------------------------
# Size the shared studio from the full assembly bounds. Keeping its origin at
# the floor places every light above low, wide pieces as well as tall pieces.
render_style.studio(scene, (CX, CY, TOP * 0.5), scale=FULL_SCALE,
                    origin=(CX, CY, 0), floor_z=0)

# --------------------------------------------------------------------------
# camera
# --------------------------------------------------------------------------
VIEWS = {
    # (azimuth deg from -Y, elevation deg, distance m, focal mm, aim height frac)
    "hero":   (34, 6, 4.10, 85, 0.49),
    "front":  (4, 6, 4.10, 105, 0.50),
    "detail": (40, -4, 1.3, 85, 0.13),
    # for a wide, low case rather than a tall narrow one
    "wide":   (32, 12, 2.15, 70, 0.50),
    # Bedside table: 0.53 m tall, 0.46 m wide
    "bedside_hero":   (32, 14, 1.95, 75, 0.52),
    "bedside_front":  (0, 8, 1.95, 80, 0.52),
    "bedside_detail": (36, 12, 1.05, 85, 0.80),
    # Salt boxes: 0.10 m tall, 0.24 m wide pair
    "saltbox_hero":   (34, 25, 0.76, 85, 0.46, -0.12, 0.0),
    "saltbox_detail": (34, 26, 0.58, 85, 0.45, -0.45, -0.10),
    "saltbox_front":  (0, 16, 0.76, 85, 0.45),
}
_v = VIEWS[args.view]
az, el, dist, focal, aim = _v[:5]
aimx = _v[5] if len(_v) > 5 else 0.0
aimy = _v[6] if len(_v) > 6 else 0.0
aim_pt = Vector((CX + aimx * (max(xs) - min(xs)) / 2,
                 CY + aimy * (max(ys) - min(ys)) / 2,
                 TOP * aim))
cam_dir = Vector((
    math.sin(math.radians(az)) * math.cos(math.radians(el)),
    -math.cos(math.radians(az)) * math.cos(math.radians(el)),
    math.sin(math.radians(el)),
))
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = focal
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
cam.location = aim_pt + cam_dir * dist
cam.rotation_euler = (aim_pt - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

cam_data.dof.use_dof = True
cam_data.dof.focus_distance = dist
cam_data.dof.aperture_fstop = 8.0

out = os.path.join(ROOT, args.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
scene.render.filepath = out
print("rendering %s -> %s" % (args.wood, out))
bpy.ops.render.render(write_still=True)
print("done")
