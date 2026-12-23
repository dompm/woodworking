# Wooden tongs

Two thin hardwood arms joined around a small rectangular spacer. The gripping ends
narrow in width; their edges are sanded round.

![The built wooden tongs, hand-planed and sanded](photos/built-angle.jpg)

The tips were shaped with a hand plane, the edges sanded round, and the pair
finished with Ligna Bio-Supra Oil.

[Read the build guide](guide.html).

## Model and dimensions

The [OpenSCAD model](wooden_tongs.scad) uses these arm dimensions:
10 inches long, 1 inch wide and 2.75 mm thick, with a rectangular 3/4-inch-thick spacer.
Adjust the spacer length and gripping-tip profile to suit your grip. Grain runs
along the arms; test the spring action before glue-up.

The model shows the open assembly with straight arms and a rounded handle end.
Round the four edges around the joined end after glue-up; `HANDLE_ROUNDOVER`
sets that radius in the CAD.

## Regenerate

Run from the repository root:

```sh
python3 projects/wooden-tongs/generate.py
bash projects/wooden-tongs/render_beauty.sh
python3 site/build.py
```

The generator reads dimensions and profiles from OpenSCAD and writes the cut
list, guide, drawings and assembly meshes. Edit the parameters in
`wooden_tongs.scad`, then regenerate; do not edit the generated cut list or HTML.
The original photographs are preserved in `originals/`; website copies live in
`photos/`. The Blender render uses the CAD exports and the shared studio in
`lib/render_style.py`. CAD files use inches internally and export millimetres.
