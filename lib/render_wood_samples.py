"""Render equal 300 × 75 × 19 mm boards: flat, quarter and rift cuts.

Run with Blender -b --python-exit-code 1 -P lib/render_wood_samples.py.
Outputs are review fixtures, independent of project geometry and framing.
"""
import argparse
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_style
from wood_materials import SPECIES, wood_material

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--species',nargs='+',choices=[s for s in SPECIES if s!='birch'])
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
render_style.configure(scene,samples=128,width=1400,height=1100)
render_style.studio(scene,(0,0,.01),scale=2.,origin=(0,0,0))
boards=[]
for y,cut in zip((-.10,0,.10),('flat','quarter','rift')):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,y,.0095))
    obj=bpy.context.object
    obj.name='Sample '+cut
    obj.dimensions=(.30,.075,.019)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bevel=obj.modifiers.new('Sanded edges','BEVEL');bevel.width=.0008;bevel.segments=3
    obj.modifiers.new('Face normals','WEIGHTED_NORMAL')
    boards.append((obj,cut))
camera_data=bpy.data.cameras.new('Sample camera')
camera=bpy.data.objects.new('Sample camera',camera_data)
scene.collection.objects.link(camera)
camera.location=(.28,-.40,.65)
camera.rotation_euler=(Vector((0,0,.01))-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.type='ORTHO';camera_data.ortho_scale=.45
scene.camera=camera
out=Path(__file__).resolve().parent/'renders/materials';out.mkdir(parents=True,exist_ok=True)
for species in SPECIES:
    if species=='birch' or (args.species and species not in args.species):continue
    for obj,cut in boards:
        obj.data.materials.clear()
        obj.data.materials.append(wood_material(species+' '+cut,species,cut=cut))
    scene.render.filepath=str(out/(species+'.png'))
    bpy.ops.render.render(write_still=True)
