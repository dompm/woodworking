# Wooden tongs

Two thin hardwood arms joined around a small rectangular spacer. The gripping ends
narrow in width; their edges are sanded round.

![The built wooden tongs, hand-planed and sanded](photos/built.jpg)

The tongs are built. The wood was thought to be maple, but the species is not
confirmed. A hand plane worked well for shaping the ends, followed by sanding
to make the edges smooth and rounded.

[Read the build guide](guide.html).

## Model and dimensions

The [OpenSCAD model](wooden_tongs.scad) uses the confirmed arm dimensions:
10 inches long, 1 inch wide and 2.75 mm thick, with a rectangular 3/4-inch-thick spacer.
The spacer length and gripping-tip
profile remain adjustable estimates from the photograph. For another build,
measure the actual stock and try the spring action before committing to an arm
thickness. Thin wood varies considerably in stiffness and strength.

The model shows the open, unloaded assembly. It does not simulate flexing or
the small edge radii made by hand sanding. Grain must run along the arms.

## Regenerate

Run from the repository root:

```sh
python3 projects/wooden-tongs/generate.py
python3 site/build.py
```

The generator reads dimensions and profiles from OpenSCAD and writes the cut
list, guide, drawings and assembly meshes. Edit the parameters in
`wooden_tongs.scad`, then regenerate; do not edit the generated cut list or HTML.
The source photograph is preserved in `originals/built.webp`; `photos/built.jpg`
is its website copy. CAD files use inches internally and export millimetres.
