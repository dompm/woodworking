"""Render the exported tongs parts with lengthwise maple grain in the shared studio."""
import argparse
import json
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'lib'))
import render_style
from wood_materials import wood_material

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--samples', type=int, default=192)
parser.add_argument('--res', default='1800x1350')
parser.add_argument('--out', default='projects/wooden-tongs/renders/beauty_maple.png')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
width, height = map(int, args.res.split('x'))
data = json.loads((ROOT/'projects/wooden-tongs/exports/dimensions.json').read_text())
length, arm_width, thickness, gap = [data[key]*.0254 for key in
    ('length', 'arm_width', 'arm_thickness', 'spacer_thickness')]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
render_style.configure(scene, samples=args.samples, width=width, height=height)


# The arms' broad faces stand upright; their grain still runs along X.
material = wood_material('Tongs maple', 'maple', axis='X', face_axis='Y', cut='quarter')

parts = []
for name, mesh in [('Left arm','arm'), ('Right arm','arm'), ('Spacer','spacer')]:
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=str(ROOT/f'projects/wooden-tongs/exports/parts/{mesh}.stl'),
                          global_scale=.001)
    obj, = set(bpy.data.objects)-before
    obj.name = name
    if name == 'Left arm':
        obj.scale.y *= -1
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if name == 'Left arm':
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
    obj.data.materials.append(material)
    # The larger joined-end roundover comes from CAD; this just softens highlights.
    bevel = obj.modifiers.new('Sanded edge highlight', 'BEVEL')
    bevel.width = min(.0005, thickness*.18)
    bevel.segments = 3
    bevel.affect = 'EDGES'
    obj.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
    parts.append(obj)

target = Vector((length*.5, 0, arm_width*.42))
render_style.studio(scene, target, scale=length/.22, origin=(target.x,0,0))
camera_data = bpy.data.cameras.new('Tongs three-quarter view')
camera = bpy.data.objects.new('Tongs three-quarter view', camera_data)
scene.collection.objects.link(camera)
camera.location = target + Vector((-.20,-.38,.35))*(length/.254)
camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.type = 'ORTHO'
camera_data.ortho_scale = length*1.25
camera_data.lens = 60
scene.camera = camera
bpy.context.view_layer.update()
# Fit the actual CAD bounds, leaving a consistent border for the project card.
corners = [obj.matrix_world@Vector(point) for obj in parts for point in obj.bound_box]
for _ in range(3):
    projected = [world_to_camera_view(scene,camera,point) for point in corners]
    fit = max(max(abs(p.x-.5) for p in projected)/.42,
              max(abs(p.y-.5) for p in projected)/.40)
    camera_data.ortho_scale *= fit
    bpy.context.view_layer.update()
output = Path(args.out)
if not output.is_absolute():
    output = ROOT/output
output.parent.mkdir(parents=True,exist_ok=True)
scene.render.filepath = str(output)
bpy.ops.render.render(write_still=True)
