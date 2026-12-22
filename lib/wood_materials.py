"""Procedural wood in board-local metres, with species-specific surface detail.

Bake STL import scale before assigning these materials. Generated/UV coordinates
would stretch the grain to fit each part, changing its physical size. Axis and
face_axis describe the board's grain direction and broad-face normal; tilted
legs must retain their own local grain frame. This is an appearance model, not
a species-identification or wood-mechanics model.
"""
import bpy


# Appearance estimates for clear, sanded stock. Pitch is growth-ring spacing in
# the log, not the spacing seen where a curved ring meets a board's face.
SPECIES = {
    'maple': dict(light=(.87, .77, .62), dark=(.76, .64, .47),
                  pitch_mm=1.8, ring_weight=.10, fibre_mm=.8,
                  pore_mm=.20, relief_um=12, roughness=.46),
    'pine': dict(light=(.87, .77, .59), dark=(.58, .39, .21),
                 pitch_mm=5.5, ring_weight=.34, fibre_mm=1.1,
                 pore_mm=.12, relief_um=18, roughness=.51),
    'walnut': dict(light=(.39, .29, .22), dark=(.24, .16, .105),
                   pitch_mm=2.6, ring_weight=.07, fibre_mm=.9,
                   pore_mm=.18, relief_um=28, roughness=.47),
    'cherry': dict(light=(.64, .40, .26), dark=(.45, .25, .145),
                   pitch_mm=2.1, ring_weight=.08, fibre_mm=.65,
                   pore_mm=.09, relief_um=13, roughness=.46),
    'yellow_birch': dict(light=(.83, .73, .56), dark=(.65, .50, .32),
                         pitch_mm=1.7, ring_weight=.06, fibre_mm=.6,
                         pore_mm=.085, relief_um=12, roughness=.48),
    'ash': dict(light=(.85, .78, .65), dark=(.60, .47, .32),
                pitch_mm=3.1, ring_weight=.25, fibre_mm=1.0,
                pore_mm=.24, relief_um=36, roughness=.50),
}
SPECIES['birch'] = SPECIES['yellow_birch']


def linear(rgb):
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055)**2.4
                 for v in rgb) + (1,)


def wood_material(name, species, axis='X', *, face_axis=None, cut='flat'):
    """Build a three-dimensional grain field; dimensions stay in metres.

    Broad-face orientation matters independently of grain direction, especially
    for the tongs, whose broad faces are upright. A volumetric field also gives
    exposed end grain without painting stripes onto every face.
    """
    spec = SPECIES[species]
    if axis not in ('X', 'Y', 'Z'):
        raise ValueError('Grain axis must be X, Y or Z')
    face_axis = face_axis or {'X': 'Z', 'Y': 'Z', 'Z': 'X'}[axis]
    if face_axis not in ('X', 'Y', 'Z') or axis == face_axis:
        raise ValueError('Grain and broad-face axes must be distinct X, Y or Z')
    if cut not in ('flat', 'quarter', 'rift'):
        raise ValueError('Unknown board cut: ' + cut)
    width_axis, = set('XYZ') - {axis, face_axis}
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()

    def node(kind, label):
        n = nodes.new(kind)
        n.label = n.name = label
        return n

    def connect(value, socket):
        if isinstance(value, (float, int, tuple)):
            socket.default_value = value
        else:
            links.new(value, socket)

    def math_node(operation, a, b=0., label=None):
        n = node('ShaderNodeMath', label or operation)
        n.operation = operation
        connect(a, n.inputs[0])
        connect(b, n.inputs[1])
        return n.outputs[0]

    def vector(operation, a, b, label):
        n = node('ShaderNodeVectorMath', label)
        n.operation = operation
        connect(a, n.inputs[0])
        connect(b, n.inputs[1])
        return n.outputs[0]

    def noise(coords, scales, label, detail=2.):
        space = vector('MULTIPLY', coords, scales, label + ' spacing')
        n = node('ShaderNodeTexNoise', label)
        n.inputs['Scale'].default_value = 1
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .6
        links.new(space, n.inputs['Vector'])
        return n.outputs['Fac']

    def blend(a, b, weight, label):
        return math_node('ADD', math_node('MULTIPLY', a, 1-weight),
                         math_node('MULTIPLY', b, weight), label)

    coords = node('ShaderNodeTexCoord', 'Board-local metres')
    split = node('ShaderNodeSeparateXYZ', 'Board axes')
    links.new(coords.outputs['Object'], split.inputs[0])
    frame = node('ShaderNodeCombineXYZ', 'Length, width, thickness')
    for output_axis, input_axis in zip((axis, width_axis, face_axis), 'XYZ'):
        links.new(split.outputs[output_axis], frame.inputs[input_axis])

    # Independent boards sample different parts of the same log. Offsets are in
    # metres and do not depend on board dimensions or the image resolution.
    info = node('ShaderNodeObjectInfo', 'Individual board')
    offset = node('ShaderNodeCombineXYZ', 'Board position in log')
    for index, distance in enumerate((2.7, .083, .057)):
        links.new(math_node('MULTIPLY', info.outputs['Random'], distance),
                  offset.inputs[index])
    base = vector('ADD', frame.outputs[0], offset.outputs[0], 'Log coordinates')

    wander = noise(base, (3., 18., 18.), 'Slow grain drift')
    drift = math_node('MULTIPLY', math_node('SUBTRACT', wander, .5), .002)
    components = node('ShaderNodeSeparateXYZ', 'Log axes')
    links.new(base, components.inputs[0])
    if cut == 'flat':
        pith = (.035, .10)
    elif cut == 'quarter':
        pith = (.18, .015)
    else:
        pith = (.14, .14)
    radial_y = math_node('ADD', components.outputs['Y'], pith[0])
    radial_z = math_node('ADD', components.outputs['Z'], pith[1])
    radius = math_node('SQRT', math_node('ADD',
        math_node('MULTIPLY', radial_y, radial_y),
        math_node('MULTIPLY', radial_z, radial_z)))
    radius = math_node('ADD', radius, drift)
    local = node('ShaderNodeSeparateXYZ', 'Local board length')
    links.new(frame.outputs[0], local.inputs[0])
    sweep_origin = math_node('ADD', local.outputs['X'],
                             math_node('MULTIPLY', info.outputs['Random'], .30))
    sweep = math_node('MULTIPLY', math_node('MULTIPLY', sweep_origin, sweep_origin),
                      .10 if species == 'pine' else .025)
    radius = math_node('ADD', radius, sweep, 'Slow log taper')
    knot_mask = None
    if species == 'pine':
        knot_space = vector('MULTIPLY', base, (3.5, 8., 0.), 'Knot spacing')
        knots = node('ShaderNodeTexVoronoi', 'Occasional pine knots')
        knots.inputs['Scale'].default_value = 1
        links.new(knot_space, knots.inputs['Vector'])
        gate = math_node('GREATER_THAN', knots.outputs['Color'], .82)
        def falloff(inner, outer):
            n = node('ShaderNodeMapRange', 'Knot falloff')
            n.clamp = True
            n.inputs['From Min'].default_value = inner
            n.inputs['From Max'].default_value = outer
            n.inputs['To Min'].default_value = 1
            n.inputs['To Max'].default_value = 0
            links.new(knots.outputs['Distance'], n.inputs['Value'])
            return math_node('MULTIPLY', n.outputs[0], gate)
        knot_mask = falloff(.015, .070)
        around_knot = falloff(.02, .30)
        radius = math_node('ADD', radius, math_node('MULTIPLY',
            math_node('MULTIPLY', around_knot, around_knot), .012),
            'Growth-ring deflection around knots')
    phase = math_node('DIVIDE', radius, spec['pitch_mm'] * .001,
                      'Growth-ring pitch in metres')
    # Vary ring widths slowly instead of repeating an exact wave indefinitely.
    irregularity = noise(base, (1.5, 75., 75.), 'Irregular growth')
    phase = math_node('ADD', phase, math_node('MULTIPLY', irregularity, .7))
    rings = node('ShaderNodeValToRGB', 'Earlywood to latewood')
    rings.color_ramp.elements[0].position = .50
    rings.color_ramp.elements[0].color = (0, 0, 0, 1)
    rings.color_ramp.elements[1].position = .82
    rings.color_ramp.elements[1].color = (1, 1, 1, 1)
    rings.color_ramp.elements.new(1.).color = (0, 0, 0, 1)
    links.new(math_node('FRACT', phase), rings.inputs[0])

    fibres = noise(base, (22., 1000/spec['fibre_mm'], 1000/spec['fibre_mm']),
                   'Uneven longitudinal fibres', detail=2.5)
    broad = noise(base, (4., 85., 85.), 'Broad grain variation')
    fibres = blend(fibres, broad, .4, 'Fine and broad fibres')
    figure = blend(fibres, rings.outputs['Color'], spec['ring_weight'],
                   'Fibres with secondary growth rings')
    colour = node('ShaderNodeValToRGB', 'Species colour')
    colour.color_ramp.elements[0].position = .12
    colour.color_ramp.elements[0].color = linear(spec['light'])
    colour.color_ramp.elements[1].position = .88
    colour.color_ramp.elements[1].color = linear(spec['dark'])

    # Pores break into short vessels instead of continuous engraved stripes.
    # Fine ray-like flecks cross the fibres very subtly in diffuse-porous woods.
    pores = noise(base, (650., 1000/spec['pore_mm'], 1000/spec['pore_mm']),
                  'Fine vessels', detail=1.)
    flecks = noise(base, (1400., 380., 1900.), 'Fine cross-grain flecks', detail=1.)
    surface = blend(pores, flecks, .3, 'Sanded surface')
    links.new(blend(figure, surface, .25, 'Grain and fine surface colour'),
              colour.inputs[0])
    shader = node('ShaderNodeBsdfPrincipled', 'Satin wood')
    if knot_mask is not None:
        knot_colour = node('ShaderNodeMixRGB', 'Pine knot colour')
        links.new(knot_mask, knot_colour.inputs[0])
        links.new(colour.outputs[0], knot_colour.inputs[1])
        knot_colour.inputs[2].default_value = linear((.34, .21, .11))
        links.new(knot_colour.outputs[0], shader.inputs['Base Color'])
    else:
        links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    shader.inputs['Specular IOR Level'].default_value = .28
    rough = math_node('ADD', spec['roughness'],
                      math_node('MULTIPLY', math_node('SUBTRACT', surface, .5), .10))
    links.new(rough, shader.inputs['Roughness'])
    bump = node('ShaderNodeBump', 'Micrometre surface relief')
    bump.inputs['Distance'].default_value = spec['relief_um'] * .000001
    bump.inputs['Strength'].default_value = .22
    links.new(surface, bump.inputs['Height'])
    links.new(bump.outputs[0], shader.inputs['Normal'])
    output = node('ShaderNodeOutputMaterial', 'Wood output')
    links.new(shader.outputs[0], output.inputs['Surface'])
    return mat
