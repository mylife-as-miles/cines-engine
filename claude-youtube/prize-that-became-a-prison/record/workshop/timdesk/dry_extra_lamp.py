# how much of the lamp each point of Tim's face sees, as the glowing end sits further toward the shade's mouth
import math
from mathutils import Matrix, Vector
import tim_desk as td
import tim_desk_set as st
import rigged
holder = bpy.data.objects["Tim"]
f = td.face_points(holder)
x, y, t = st.LAMP
place = Matrix.Translation((x, y, st.TOP)) @ Matrix.Rotation(math.radians(t), 4, "Z")
rig = rigged.rig_of(holder)
extra = {"r hand": td._wpos(rig, "hand_fk.R", tail=True) + Vector((0, 0, 0.03)), "pad": Vector((st.PAD[0], st.PAD[1], st.TOP + 0.02)),
         "chest": f["chin"] + Vector((0, 0.03, -0.15)), "pad foot": Vector((-0.05, 0.3, st.TOP + 0.02)), "pad head": Vector((0.02, 0.03, st.TOP + 0.02)),
         "phone": Vector((-0.215, -0.1, st.TOP + 0.02)), "mug": Vector((-0.265, 0.085, st.TOP + 0.06)), "loose pile": Vector((-0.52, 0.22, st.TOP + 0.03)),
         "letter": Vector((-0.47, -0.02, st.TOP + 0.02)), "frame": Vector((-0.2, -0.24, st.TOP + 0.1)), "l hand": td._wpos(rig, "hand_fk.L", tail=True) + Vector((0, 0, 0.03)),
         "glasses": Vector((0.015, 0.06, st.TOP + 0.03)), "back wall": Vector((0.0, 4.3, 1.2)), "floor behind": Vector((0.6, 1.6, 0.02))}
for out in (0.0, 0.006, 0.012, 0.018, 0.024, 0.03):
    src = place @ (st.BULB + st.AXIS * out)
    row = [f"{n} {td.lit_fraction(src, 0.026, f[n]):.2f}" for n in ("brow", "nose", "mouth", "chin")]
    row += [f"{n} {td.lit_fraction(src, 0.026, p):.2f}" for n, p in extra.items()]
    print(f"EXTRA spot out {out * 1000:.0f} mm: " + ", ".join(row), flush=True)
