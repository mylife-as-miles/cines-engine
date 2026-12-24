p="$WORK/bsmt/new/basement_room.py"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''import setkit as sk  # noqa: E402
import basement_room_mats as mt  # noqa: E402
''','''import setkit as sk  # noqa: E402
import basement_room_close as cl  # noqa: E402
import basement_room_mats as mt  # noqa: E402
''')
r('''              phone_on with the light on the wool in the film's orange (the display itself stays white for the compositor)
''','''              phone_on with the light on the wool in the film's orange (the display itself stays white for the compositor)
  phone_close_dark, phone_close_on, phone_close_signal   05.02: the same phone and wool from near, low and oblique, for the
              sign that stands up out of the glass (gfx3/shots_phone.py mixes the three pixel by pixel): the phone turned a
              little, its display 0.40 of the frame's width, a cool or an orange lamp where the sign stands. One camera, seed
              and set-up for all three (basement_room_close.py); corners in color_phone_close_*.corners.json
''')
r('''    <bpy python> -I scenes/shoot.py -- basement_room phone_dark,phone_on,phone_signal,call,call_wide,wall out/stages/basement_room/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080
''','''    <bpy python> -I scenes/shoot.py -- basement_room phone_dark,phone_on,phone_signal,call,call_wide,wall out/stages/basement_room/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080
    python3 tools/room_queue.py add 1 basement_room phone_close_dark,phone_close_on,phone_close_signal out/stages/basement_room/color.png --res 2560x1440 --spp 24 --noise-threshold 0.03
''')
r('''the night. Geometry: basement_room_set.py; materials: basement_room_mats.py.
''','''the night. Geometry: basement_room_set.py; materials: basement_room_mats.py; the close camera's own set-up: basement_room_close.py.
''')
r('''_phone = dict(loc=tuple(_pl), aim=tuple(_pa), lens=50, focus="screen_phone", fstop=5.6, exposure=-0.6)
''','''_phone = dict(loc=tuple(_pl), aim=tuple(_pa), lens=50, focus="screen_phone", fstop=5.6, exposure=-0.6)
_cl, _ca = cl.camera(st.blanket_world(*st.PHONE_LOCAL, st.DISPLAY_Z))
_close = dict(loc=_cl, aim=_ca, lens=cl.LENS, focus="screen_phone", fstop=9.0, exposure=-0.6, close=True)
''')
r('''    "call": dict(loc=behind(210, 4.4, 0.95)''','''    "phone_close_dark": dict(_close, state="dark", beat="05.02: black glass, the window in it"),
    "phone_close_on": dict(_close, state="on", beat="05.02: a white display, a cool light on the wool"),
    "phone_close_signal": dict(_close, state="signal", beat="05.02: a white display, the film's orange on the wool"),
    "call": dict(loc=behind(210, 4.4, 0.95)''')
r('''    LIGHT[_k] = LIGHT["phone"]
''','''    LIGHT[_k] = LIGHT["phone"]
for _k in ("phone_close_dark", "phone_close_on", "phone_close_signal"):
    LIGHT[_k] = dict(LIGHT["phone"], rake=0.0, edge=0.0, show=("phone",))      # its lamps are basement_room_close's
''')
r('''    st.OBJ["phone_light"].data.energy, G["halo"].data.energy = 0.25 * spill, spill
''','''    close = cam.get("close", False)
    if close and not cl.OBJ:
        cl.build(st.blanket_world(*st.PHONE_LOCAL)[:2], st.OBJ, _light, _linked, GLOW_RGB, RAKE_RGB)
    cl.show(cam["state"] if close else None)
    st.OBJ["blanket"].hide_render = close                  # (the close camera has it yarn by yarn)
    bpy.data.objects["phone"].rotation_euler.z = P_YAW + (math.radians(cl.HEAD) if close else 0.0)
    st.OBJ["phone_light"].data.energy, G["halo"].data.energy = 0.25 * spill, 0.0 if close else spill
''')
open(p,"w").write(s)
