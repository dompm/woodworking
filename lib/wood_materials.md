# Wood material reference targets

The defaults depict ordinary straight-grained, sanded North American stock with
an unstained satin finish. They exclude decorative curl, birdseye, spalting and
burl. Cut orientation is independent of species; finish and aging can change
appearance substantially. `maple` means hard maple sapwood, `pine` means eastern
white pine, and `birch` is an alias for yellow birch. These are renderer choices,
not identifications of the wood in a project's photographs.

| Preset | Reference identity | Appearance target |
| --- | --- | --- |
| maple | [Acer saccharum](https://www.wood-database.com/hard-maple/) | Cream sapwood; fine even texture, restrained growth bands; small ray flecks especially on quartered faces. |
| pine | [Pinus strobus](https://www.wood-database.com/eastern-white-pine/) | Pale yellow/tan; gradual, relatively low-contrast growth transitions; resin canals rather than hardwood vessels. |
| walnut | [Juglans nigra](https://www.wood-database.com/black-walnut/) | Chocolate heartwood with darker streaks; medium texture and pore size grading across growth rings. |
| cherry | [Prunus serotina](https://www.wood-database.com/black-cherry/) | Warm pink-brown heartwood; fine, understated grain; avoid treating a deeply aged red colour as universal. |
| yellow_birch | [Betula alleghaniensis](https://www.wood-database.com/yellow-birch/) | Pale stock with a warm cast; fine texture and very little annual-ring colour contrast. |
| ash | [Fraxinus americana](https://www.wood-database.com/white-ash/) | Beige/light brown; pronounced grain with coarse open vessels concentrated in earlywood. |

Additional reference: [AHEC Species Guide, 2024](https://www.americanhardwood.org/sites/default/files/publications/download/2024-05/AHEC_Species_Guide_2024_2ndEdition_English.pdf),
printed pages 22–23 (cherry), 28–29 (ash), 44–45 (hard maple), 50–51
(walnut), and 63 (yellow birch). Its specimen and lumber-grade photographs show
variation within species; the descriptions and Wood Database anatomy distinguish
colour figure from actual pore structure. [Purdue's sugar maple reference](https://www.arboretum.purdue.edu/explorer/features/fnr-sg-maple/)
also describes the fine ray flecks of quartered maple.

The numeric colours, growth pitch, fibre correlation lengths and relief depths
in `wood_materials.py` are appearance estimates informed by those references.
They are **not** measurements extracted from the photographs: illumination,
finish, white balance and image scale are not controlled. Growth pitch varies
within a tree and is not a species constant. Pore texture is an approximation,
not an anatomical reconstruction. Do not call these presets colour-calibrated.

Compare species on equal-size boards under the same studio and camera before
checking project renders; a small maple tool and a large ash cabinet cannot be
compared by apparent grain density alone. The Blender integration check verifies
physical scale and socket compatibility, not botanical fidelity.

## Review fixtures

Run `blender -b --python-exit-code 1 -P lib/render_wood_samples.py` to regenerate
three 300 × 75 × 19 mm boards per species. From nearest to farthest the cuts are
flat, quarter and rift. Every species uses the same objects, lighting, camera and
scale; these are comparison renders, not scans of reference specimens.

[Maple](renders/materials/maple.png) · [Pine](renders/materials/pine.png) ·
[Walnut](renders/materials/walnut.png) · [Cherry](renders/materials/cherry.png) ·
[Yellow birch](renders/materials/yellow_birch.png) · [Ash](renders/materials/ash.png)

The [dimensioned maple face-grain scan](https://www.wood-database.com/wp-content/uploads/acer-saccharum-full.jpg)
(72 × 18 cm, identified on its species page) is a useful counterexample to the
idea that maple should be featureless: flat-cut growth lines can be clearly
visible. The default describes regular sapwood, not every possible maple board.
Use the raw/sealed specimen pairs on the species pages to separate finish colour
from grain structure; do not copy a sealed photograph's hue as a measured base
reflectance.
