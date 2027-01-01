# The fine detail of the places

Eight things the author asked for on 1 January 2027, in the order of their list, and how each is done here. Our pictures are
traced by Cycles, not drawn by a game engine, so two of the eight mean something different: shadows and reflections are
already true, and the work is to give them something to be true about.

| The author's list | Part | What it means in this film |
| --- | --- | --- |
| 1 Procedural clutter placement | `clutter.py` | Small things placed by rules: where a hand would leave them, never through each other, never repeated at the same angle |
| 2 Multi-channel material decals | `surface.py` | Marks laid on top of a material that change colour, gloss and relief together: water rings, scuffs, tape residue, fingerprints |
| 3 Curvature and cavity-based wear | `surface.py` | Paint worn on edges, dust and grease in corners, measured from the shape itself |
| 4 Contact shadows on arbitrary surfaces | `clutter.py` | Cycles draws the shadow; the work is that everything truly touches: nothing floats, nothing sinks in. Drawn graphics get theirs by distance |
| 5 Material-specific weathering and aging | `surface.py` | Brick, painted wood, oak, steel, plastic, cloth and tiles each grow old in their own way; also `../ground_field.py`, the damp and moss where things meet the ground |
| 6 Thickness and transmission shading | `through.py` | Curtains, lampshades, leaves, wax, paper, petals, thin plastic: light inside them by their real thickness |
| 7 Multiple local reflection probes | `through.py` | Cycles mirrors what is there; the work is that something is there behind the camera for glass, phones, car paint and wet stone |
| 8 More advanced geometry and silhouette detail | `shape.py` | Rounded and chipped edges, uneven courses, cloth hems, bent leaves, cables, threads: what the outline shows |

## Rules

1. The story decides. Every added thing belongs to the person who lives there and to that hour. Nothing that invents a fact: no evidence, no bottle,
   no medicine, no letter, no toy, no photograph of a person. No readable word, no brand, no logo. No stain that could be taken for blood, anywhere.
2. The subject of the shot stays the first thing seen at 480 pixels wide. Detail is quieter than the subject: lower in contrast, never the brightest or the reddest spot.
3. Mild and damp outside. No rain, no frost. Snow only at the imagined window in Romania.
4. Real sizes, in metres. Before making a thing, know how large it is; before ageing a material, know how it ages.
5. Light stays as the place's owner set it. The mean brightness of the picture may move by 1.5 of 255, no more.
6. A picture may cost up to 15 percent more time and 300 MB more memory than without detail. Count it and say it.
7. Everything is the same every time: random numbers are seeded by place and name.
8. A part edits nothing in `stages/`; it works on the scene after `build()`, and finds materials and objects by name.
9. People are never touched here. No figure is ever shown without clothes.
10. Proof is two pictures with the same camera, light, noise seed and size, DETAIL=none and DETAIL=<part>, looked at enlarged. A change nobody can see at full size is not worth its time and is taken out again.
11. Finals of her_kitchen, romania_table, suitcase_hall and friend_room are put together from planes (table, things, chair, room), each rendered alone.
    So one object for each thing it lies on: a crumb on the table and a mark on the wall are never one mesh. Say where it belongs: `o["plane"] = "table"` or `o["on"] = "her_plate"`.
12. No new lamp and no glowing material anywhere: every light belongs to a light group, and a new one would be missing from the finished picture. Something put
    behind the camera to be mirrored is lit by the lamps that are there; where that is too dark, report it to the lead.
13. Things belong to states ("two", "family", "night"). Copy `o["only"]` from what the new thing lies on, or it floats over a place that is not laid.
