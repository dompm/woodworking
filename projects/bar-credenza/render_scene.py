"""Cycles studio renderer for projects/bar-credenza, matching lib/render_style.py & lib/scene.py."""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import render_style
from wood_materials import wood_material as make_wood

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--wood", default="walnut", choices=["walnut", "cherry", "yellow_birch"])
ap.add_argument("--view", default="hero", choices=["hero", "front", "three_quarter_right"])
ap.add_argument("--staged", type=int, default=1)
ap.add_argument("--riser", type=int, default=1)
ap.add_argument("--samples", type=int, default=128)
ap.add_argument("--res", default="1600x1120")
ap.add_argument("--parts", default="projects/bar-credenza/exports/parts")
ap.add_argument("--out", default="projects/bar-credenza/renders/hero_walnut.png")
args = ap.parse_args(argv)

PARTS = os.path.join(ROOT, args.parts)
RES_X, RES_Y = (int(v) for v in args.res.split("x"))


def srgb_to_linear(c):
    return tuple(
        (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c
    ) + (1.0,)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
render_style.configure(scene, samples=max(64, args.samples), width=RES_X, height=RES_Y)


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
    obj.data.transform(q.inverted().to_matrix().to_4x4())
    obj.data.update()
    obj.rotation_euler = q.to_euler()


GROUPS = {
    "wood_xq": ["top", "bottom", "mid_shelf"],
    "wood_xfront": ["drawer_left", "drawer_right", "door_right", "back", "false_back"],
    "wood_z":  ["left", "right", "divider", "book_divider"],
    "wood_zq": ["leg0", "leg1", "leg2", "leg3"],
    "steel":   ["plates"],
    "brass":   ["brass"],
}
if args.riser:
    GROUPS["wood_xq"] = GROUPS["wood_xq"] + ["riser_top"]

if args.staged:
    GROUPS["glass_green"] = ["bottles_green"]
    GROUPS["glass_amber"] = ["bottles_amber"]
    GROUPS["glass_clear"] = ["bottles_clear"]
    GROUPS["caps"] = ["caps"]
    GROUPS["book_dark"] = ["books_dark"]
    GROUPS["book_cream"] = ["books_cream"]
    GROUPS["book_rust"] = ["books_rust"]

SMOOTH = {"leg0", "leg1", "leg2", "leg3", "brass", "bottles_green", "bottles_amber", "bottles_clear", "caps"}

imported = {}
for group, names in GROUPS.items():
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
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
        if name.startswith("leg"):
            align_axis_to_z(obj)
        if name in SMOOTH:
            shade_smooth(obj)
        imported.setdefault(group, []).append(obj)

all_objs = [o for objs in imported.values() for o in objs]
bpy.context.view_layer.update()
min_z = min((o.matrix_world @ v.co).z for o in all_objs for v in o.data.vertices)
for o in all_objs:
    o.location.z -= min_z
bpy.context.view_layer.update()

# Use core furniture bounds (excluding staged bottles) so empty and staged shots share identical framing & scale
core_objs = [o for g, objs in imported.items()
             if g.startswith("wood_") or g == "brass"
             for o in objs if not o.name.startswith("riser")]
xs = [(o.matrix_world @ Vector(c)).x for o in core_objs for c in o.bound_box]
ys = [(o.matrix_world @ Vector(c)).y for o in core_objs for c in o.bound_box]
zs = [(o.matrix_world @ Vector(c)).z for o in core_objs for c in o.bound_box]
CX, CY = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
TOP = max(zs)
FULL_SCALE = max(max(xs) - min(xs), max(ys) - min(ys), TOP * 1.45) / 0.22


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


def brass_mat():
    mat, nt, bsdf = new_mat("brass")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.82, 0.66, 0.34))
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.24
    return mat


def glass_mat(name, base_rgb, vol_rgb, density):
    mat, nt, bsdf = new_mat(name)
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(base_rgb)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["IOR"].default_value = 1.52
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = srgb_to_linear(vol_rgb)
    vol.inputs["Density"].default_value = density
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return mat


def cloth_mat(name, rgb, rough=0.82):
    mat, nt, bsdf = new_mat(name)
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(rgb)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    return mat


def steel_mat():
    mat, nt, bsdf = new_mat("steel")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.14, 0.15, 0.17))
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.42
    return mat


MATS = {
    "wood_xq":     wood_material("wood_xq", "X"),
    "wood_xfront": wood_material("wood_xfront", "X", face_axis="Y"),
    "wood_z":      wood_material("wood_z", "Z", face_axis="X"),
    "wood_zq":     wood_material("wood_zq", "Z", cut="rift"),
    "steel":       steel_mat(),
    "brass":       brass_mat(),
    "glass_green": glass_mat("glass_green", (0.28, 0.54, 0.34), (0.14, 0.48, 0.20), 22.0),
    "glass_amber": glass_mat("glass_amber", (0.68, 0.40, 0.16), (0.64, 0.32, 0.08), 20.0),
    "glass_clear": glass_mat("glass_clear", (0.95, 0.97, 0.96), (0.88, 0.93, 0.92), 4.0),
    "caps":        cloth_mat("caps", (0.14, 0.12, 0.10), rough=0.45),
    "book_dark":   cloth_mat("book_dark", (0.20, 0.24, 0.27)),
    "book_cream":  cloth_mat("book_cream", (0.76, 0.72, 0.64)),
    "book_rust":   cloth_mat("book_rust", (0.48, 0.24, 0.18)),
}

for group, objs in imported.items():
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(MATS[group])

render_style.studio(scene, (CX, CY, TOP * 0.52), scale=FULL_SCALE,
                    origin=(CX, CY, 0), floor_z=0)

# Clean studio framing: staged keeps generous headroom for full bottles; empty centers tightly on the piece
VIEWS = {
    "hero":                (28, 12, 3.80 if args.staged else 3.20, 72, 0.72 if args.staged else 0.50),
    "front":               ( 0,  6, 4.10 if args.staged else 3.30, 80, 0.73 if args.staged else 0.50),
    "three_quarter_right": (-28, 12, 3.80 if args.staged else 3.20, 72, 0.72 if args.staged else 0.50),
}
az, el, dist, focal, aim = VIEWS[args.view]
aim_pt = Vector((CX, CY, TOP * aim))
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
print(f"rendering {args.wood} ({args.view}, staged={args.staged}) -> {out}")
bpy.ops.render.render(write_still=True)
print("done")
