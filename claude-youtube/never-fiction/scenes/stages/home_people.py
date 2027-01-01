"""home_people: the finished people of this film (scenes/cast_link.py) in the home places. A camera that wants somebody says so:

    "door_open": dict(..., spots={"maria": ((x, y, z), facing)}, cast={"maria": "door"}, second=0.0)

romania_table_kit.by_camera calls come() before that camera's picture, never otherwise, so a place without people is built as quickly as before. Each
comes once, is hidden from every camera that does not ask, and is only ever seen from behind where cast_spec.json says so (behind() refuses else).
A camera whose person is not finished yet makes no picture."""
import os
import sys

import bpy

HERE: dict = {}


def come(name, c):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import cast_link
    want = c.get("cast", {})
    for who, pose in want.items():
        if (who, pose) not in HERE:
            p = HERE[who, pose] = cast_link.place(who, pose, at=f"{who}_spot.{name}")
            for o in p.objects:                                    # one name to hold them by, for the planes
                o.name = f"cast_{who}_{o.name}"
                if who == "maria":
                    o.visible_glossy = False                       # nobody finds her face in a window pane
    for (who, pose), p in HERE.items():
        on = want.get(who) == pose
        p.show(on)
        if not on:
            continue
        mark = bpy.data.objects[f"{who}_spot.{name}"]
        bpy.context.view_layer.update()
        where = mark.matrix_world.copy()
        seat = p.spec.get("props", {}).get("seat")
        if seat and where.translation.z > 0.05:
            where.translation.z -= seat[1][2]
        p.root.matrix_world = where
        if p.can_move:
            p.second(c.get("second", 0.0))
        bpy.context.view_layer.update()
        print(f"CAST {who} {pose} at {tuple(round(v, 3) for v in where.translation)}, {p.behind(bpy.context.scene.camera):.0f} degrees from the way they face", flush=True)
    return {who: HERE[who, pose] for who, pose in want.items()}
