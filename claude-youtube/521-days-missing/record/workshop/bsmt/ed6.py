D="$WORK/bsmt/new/"
p=D+"basement_room_set.py"
s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("DISPLAY_Z = 0.0944 ","DISPLAY_Z = 0.0935 ")
open(p,"w").write(s)
p=D+"basement_room.py"; s=open(p).read()
r('''MOON_RGB = (0.54, 0.84, 0.94)      # blue-green
GLOW_RGB = (0.47, 0.82, 0.92)
''','''MOON_RGB = (0.60, 0.86, 0.93)      # blue-green
GLOW_RGB = (0.54, 0.84, 0.91)
''')
r('''AMBER_ON = (1.0, 0.40, 0.055)      # the same orange on her: plum cloth and brown hair take the green out of it, this gives it back
''','''# the same orange as it must fall on her so that it still looks orange there: plum takes the green out of it, denim the red
AMBER_ON = {"hair": (1.0, 0.36, 0.045), "hoodie": (1.0, 0.85, 0.12), "denim": (1.0, 0.20, 0.012)}
''')
i=s.index("    # the same glow where it leaves her"); j=s.index('    G["teen"] = who.objects\n')
s=s[:i]+'''    # the same glow where it leaves her: under the bowed head; as an edge along her hair, shoulder, sleeve and knee; and past
    # her shins on the slab and the crate (each a small lamp nobody sees, lighting only what it is named for). None of the edge
    # lamps lights her skin: a lit ear or cheek would be the one feature in the frame
    f = who.front()
    right, up = Vector((f.y, -f.x, 0.0)), Vector((0, 0, 1))
    on = {"hair": [o for o in who.objects if o.type == "CURVES" or "scalp" in o.name], "hoodie": [o for o in who.objects if "hoodie" in o.name],
          "denim": [o for o in who.objects if "trousers" in o.name or "shoes" in o.name],
          "slab": [o for o in bpy.data.objects if o.name in ("floor", "grit")], "crate": st.OBJ["crate"]}
    for nm, k, ahead, side, high, watts in (("face_hair", "hair", 0.10, 0.0, 0.08, 6.0), ("face_cloth", "hoodie", 0.10, 0.0, 0.08, 9.0), ("face_denim", "denim", 0.10, 0.0, 0.08, 9.0),
                                            ("edge_hair", "hair", 0.26, 0.30, 0.26, 26.0), ("edge_sleeve", "hoodie", 0.10, 0.46, 0.14, 30.0),
                                            ("edge_sleeve_far", "hoodie", 0.30, -0.38, 0.10, 26.0), ("edge_knee", "denim", 0.22, 0.30, -0.02, 14.0),
                                            ("floor", "slab", 0.42, 0.0, -0.10, 28.0), ("crate", "crate", 0.42, 0.0, -0.02, 18.0)):
        q = _light("amber_" + nm, "POINT", c + f * ahead + right * side + up * high, AMBER_ON.get(k, AMBER), shadow_soft_size=0.05)
        q.visible_glossy = q.visible_volume_scatter = False      # (in the haze their orange would only grey the blue-green)
        q["watts"] = watts
        _linked(q, "receiver", q.name + " on", on[k])
        G["amber"].append(q)
'''+s[j:]
r('''spill=60.0, spill_x=0.75, rim=800.0, back=150.0, room=16.0, haze=0.014,''','''spill=85.0, spill_x=0.75, rim=620.0, back=150.0, room=30.0, wool=80.0, haze=0.013,''')
r('''sun=17.0, lift=0.12, glow=225.0''','''sun=15.0, lift=0.12, glow=225.0''')
r('''spill=80.0, spill_x=0.75, rim=900.0, back=180.0, room=24.0, haze=0.0135,''','''spill=112.0, spill_x=0.75, rim=720.0, back=180.0, room=42.0, wool=110.0, haze=0.0125,''')
r('''sun=8.0, lift=0.34, glow=180.0, spill=58.0, room=8.0, haze=0.014, air=150.0''','''sun=12.0, lift=0.34, glow=168.0, spill=84.0, room=16.0, haze=0.011, air=170.0''')
r('''    # the phone frame's key''','''    # the window on the blanket alone, where it lies under the sill out of the moon: enough to see its two colours
    w = _light("window_on_wool", "POINT", (xm + 0.15, st.WY + 0.55, 1.9), (0.78, 0.90, 0.90), shadow_soft_size=0.22)
    w.visible_glossy = w.visible_volume_scatter = False
    _linked(w, "receiver", "wool only", [st.OBJ["blanket"]])
    G["wool"] = w
    # the phone frame's key''')
r('''    G["edge"].data.energy = L.get("edge", 0.0)
''','''    G["edge"].data.energy = L.get("edge", 0.0)
    G["wool"].data.energy = L.get("wool", 0.0)
''')
r('''G["rake"], G["edge"], *G''','''G["rake"], G["edge"], G["wool"], *G''')
open(p,"w").write(s)
