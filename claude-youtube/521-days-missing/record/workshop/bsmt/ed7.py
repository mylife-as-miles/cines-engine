D="$WORK/bsmt/new/"
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
p=D+"basement_room_mats.py"; s=open(p).read()
r('(0.430, 0.312, 0.168), (0.215, 0.134, 0.062))','(0.238, 0.208, 0.166), (0.116, 0.096, 0.073))')
r('("crate pine", (0.250, 0.170, 0.084))','("crate pine", (0.150, 0.128, 0.098))')
r("honey-grey pine","old grey-brown pine")
r("seep = _maprange(nt, y, -2.1, -0.9, 0.16, 0.0)","seep = _maprange(nt, y, -2.1, -1.35, 0.16, 0.0)")
open(p,"w").write(s)
p=D+"basement_room.py"; s=open(p).read()
r('''    "phone_on": dict(_phone, state="on", beat="05.02: lit, for gfx/phone_status.html"),
''','''    "phone_on": dict(_phone, state="on", beat="05.02: lit, no signal yet: a white glow, for gfx/phone_status.html noservice"),
    "phone_signal": dict(_phone, state="signal", beat="05.02: the signal is there: its orange on the wool, for phone_status connected"),
''')
r('''for _k in ("phone_dark", "phone_on"):''','''for _k in ("phone_dark", "phone_on", "phone_signal"):''')
r('''SCREEN_ON, SCREEN_SPILL = 1.5, 0.30             # the lit display's emission, and the light it throws on the wool (W)''',
'''SCREEN_ON = 1.5                                  # the lit display's emission: always neutral white (the compositor multiplies it by the status page)
SPILL = {"on": (0.30, (0.93, 0.97, 1.0)), "signal": (0.85, AMBER)}        # the light it throws on the wool (W, colour)''')
r('''if PHONE not in ("dark", "on"):
    raise ValueError(f"basement_room: PHONE must be dark or on, not {PHONE!r}")''','''if PHONE not in ("dark", "on", "signal"):
    raise ValueError(f"basement_room: PHONE must be dark, on or signal, not {PHONE!r}")''')
r('''    on = cam.get("state") == "on"
''','''    spill, tint = SPILL.get(cam.get("state"), (0.0, (1.0, 1.0, 1.0)))
    on = spill > 0.0
''')
r('''    st.OBJ["phone_light"].data.energy = 0.25 * SCREEN_SPILL if on else 0.0
    G["halo"].data.energy = SCREEN_SPILL if on else 0.0
''','''    st.OBJ["phone_light"].data.energy, G["halo"].data.energy = 0.25 * spill, spill
    st.OBJ["phone_light"].data.color = G["halo"].data.color = tint
''')
r('''GLOW_RGB = (0.54, 0.84, 0.91)
''','''GLOW_RGB = (0.54, 0.84, 0.91)
RAKE_RGB = (0.84, 0.93, 0.86)      # the phone frame's key: the same light off the dry ochre wall, so the wool and the slab stay warm
''')
r('''_light("window_rake", "SPOT", at + d * 1.28 + Vector((0, 0, 0.82)), MOON_RGB,''','''_light("window_rake", "SPOT", at + d * 1.28 + Vector((0, 0, 0.82)), RAKE_RGB,''')
i=s.index('        kw["noise_threshold"] = min'); j=s.index("    render._orig = orig")
s=s[:i]+"        return orig(*args, **kw)\n"+s[j:]
r("import json\nimport math","import math")
r("corners in color_phone_*.corners.json (written by install_hook)","corners in color_phone_*.corners.json")
r("  phone_dark, phone_on   the same camera with the state in its name, so one build renders both","  phone_dark, phone_on, phone_signal   the same camera with the state in its name, so one build renders all; phone_signal is\n              phone_on with the light on the wool in the film's orange (the display itself stays white for the compositor)")
r("Outputs color_phone_dark, color_phone_on;","Outputs color_phone_dark, _on, _signal;")
r("PHONE=dark (default) | on    the","PHONE=dark (default) | on | signal    the")
r("--res 1920x1080 --spp 48 --noise-threshold 0.02","--res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080")
r("basement_room phone_dark,phone_on,call,","basement_room phone_dark,phone_on,phone_signal,call,")
r('0.26, 0.30, 0.26, 26.0)','0.26, 0.30, 0.26, 12.0)'); r('0.10, 0.46, 0.14, 30.0)','0.10, 0.46, 0.14, 20.0)'); r('0.30, -0.38, 0.10, 26.0)','0.30, -0.38, 0.10, 12.0)')
r('0.42, 0.0, -0.02, 18.0)','0.42, 0.0, -0.02, 8.0)')
r("back=150.0, room=30.0","back=150.0, room=38.0"); r("back=180.0, room=42.0","back=180.0, room=50.0"); r("spill=84.0, room=16.0","spill=84.0, room=20.0")
open(p,"w").write(s)
