"""Blender integration check: grain keeps its physical size when a board grows.

Run: blender -b --python-exit-code 1 -P lib/verify_wood_materials.py
"""
from pathlib import Path
import os
import sys
import tempfile

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wood_materials import SPECIES, wood_material
from render_style import configure


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
previous_device = os.environ.get('RENDER_DEVICE')
try:
    os.environ['RENDER_DEVICE'] = 'CPU'
    configure(scene, samples=1, width=96, height=96)
    assert scene.cycles.device == 'CPU'
finally:
    if previous_device is None:
        os.environ.pop('RENDER_DEVICE')
    else:
        os.environ['RENDER_DEVICE'] = previous_device
scene.cycles.use_denoising = False
scene.world = bpy.data.worlds.new('Unlit test world')

camera_data = bpy.data.cameras.new('Fixed physical crop')
camera = bpy.data.objects.new('Camera', camera_data)
scene.collection.objects.link(camera)
camera.location = (.025, .01, .2)
camera_data.type = 'ORTHO'
camera_data.ortho_scale = .018
scene.camera = camera

mesh = bpy.data.meshes.new('Board dimensions in metres')
mesh.from_pydata([(0, 0, 0), (.10, 0, 0), (.10, .04, 0), (0, .04, 0)],
                 [], [(0, 1, 2, 3)])
mesh.update()
board = bpy.data.objects.new('Same board', mesh)
scene.collection.objects.link(board)

for species in SPECIES:
    # Build every orientation/cut used by the project renderers against real
    # Blender sockets; API errors must fail before a long production render.
    for axis, face in [('X', 'Z'), ('Y', 'Z'), ('Z', 'X'), ('Z', 'Y'), ('X', 'Y')]:
        for cut in ('flat', 'quarter', 'rift'):
            material = wood_material(f'{species}-{axis}-{face}-{cut}', species,
                                     axis, face_axis=face, cut=cut)
            for node in material.node_tree.nodes:
                if node.type == 'BUMP':
                    assert 0 < node.inputs['Distance'].default_value < .0001

    material = wood_material('Physical-scale check', species)
    board.data.materials.clear()
    board.data.materials.append(material)
    # Emit the actual colour field to compare texture coordinates independently
    # of shadows, reflections and denoising as the board's dimensions change.
    tree = material.node_tree
    shader = next(node for node in tree.nodes if node.type == 'BSDF_PRINCIPLED')
    colour = shader.inputs['Base Color'].links[0].from_socket
    emission = tree.nodes.new('ShaderNodeEmission')
    tree.links.new(colour, emission.inputs['Color'])
    output = next(node for node in tree.nodes if node.type == 'OUTPUT_MATERIAL')
    tree.links.new(emission.outputs[0], output.inputs['Surface'])

    def sample():
        bpy.ops.render.render()
        # Render Result does not expose its pixel buffer in headless Blender.
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / 'sample.exr')
            scene.render.image_settings.file_format = 'OPEN_EXR'
            bpy.data.images['Render Result'].save_render(path, scene=scene)
            image = bpy.data.images.load(path, check_existing=False)
            pixels = list(image.pixels)
            bpy.data.images.remove(image)
            return pixels

    before = sample()
    assert max(before[0::4]) - min(before[0::4]) > .005, species + ' is flat'
    for vertex in mesh.vertices:
        vertex.co.x *= 2
        vertex.co.y *= 2
    mesh.update()
    after = sample()
    error = max(abs(a-b) for a, b in zip(before, after))
    assert error < .0001, f'{species}: grain stretched with board size ({error})'
    for vertex in mesh.vertices:
        vertex.co.x /= 2
        vertex.co.y /= 2
    mesh.update()
    print(f'{species}: physical grain scale preserved, error {error:.7f}')

print('Wood materials verified in Blender')
