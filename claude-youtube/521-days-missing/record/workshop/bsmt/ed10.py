N="$WORK/bsmt/new/"
def edit(f,pairs):
    s=open(N+f).read()
    for a,b in pairs: assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(N+f,"w").write(s)
edit("basement_room_mats.py",[
('def reflection_card(name="glass card", rgb=(0.52, 0.87, 0.95), pane=17.0, base=1.6):','def reflection_card(name="glass card", rgb=(0.52, 0.87, 0.95), pane=17.0, base=1.6, at=(0.045, -0.085), turn=-17.0, half=(0.095, 0.105)):'),
('''    window's two soft panes across the upper left of the display, over a faint slope of light."""''','''    window's two soft panes across the upper left of the display, over a faint slope of light. at, turn, half: where the
    window's middle lies on the card, how it is turned (degrees), its half sizes."""'''),
('mp.inputs["Location"].default_value = (0.045, -0.085, 0.0)','mp.inputs["Location"].default_value = (*at, 0.0)'),
('mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-17))','mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(turn))'),
('k = _maprange(nt, ax, 0.095, 0.095 + soft, 1.0, 0.0, smooth=True)','k = _maprange(nt, ax, half[0], half[0] + soft, 1.0, 0.0, smooth=True)'),
('_maprange(nt, ay, 0.105, 0.105 + soft, 1.0, 0.0, smooth=True)','_maprange(nt, ay, half[1], half[1] + soft, 1.0, 0.0, smooth=True)'),
])
edit("basement_room_close.py",[
('''GLYPH = 0.100                                      # the light that stands on the glass: its height
# what the lit display's sign throws on the wool (W, colour)
SPILL = {"dark": (0.0, (1.0, 1.0, 1.0)), "on": (1.0, (0.60, 0.84, 1.0)), "signal": (1.5, (1.0, 0.30, 0.03))}
''',''),
('''    # the light of the sign that stands on the glass
    p = light("close_glyph", "POINT", Vector(_world((0.0, 0.0, DISPLAY_Z + GLYPH), at)), (1.0, 1.0, 1.0), shadow_soft_size=0.030)
    p.visible_glossy = s.visible_glossy = False
    OBJ["lamps"] = {"key": (k, 131.0), "slab": (s, 6.0), "edge": (e, 0.8)}
    OBJ["glyph"] = p
''','''    s.visible_glossy = False
    OBJ["lamps"] = {"key": (k, 131.0), "slab": (s, 6.0), "edge": (e, 0.8)}
'''),
('mt.reflection_card("close glass card", pane=13.0, base=1.3)','mt.reflection_card("close glass card", pane=8.0, base=1.1, at=(0.050, -0.060), turn=-20.0, half=(0.048, 0.070))'),
('    c.matrix_world = M @ Matrix.Scale(1.5, 4)\n','    c.matrix_world = M\n'),
('''def show(state):
    """Switch the close set-up to a state (None: away with it)."""
    if not OBJ:
        return
    on = state is not None
''','''def show(on):
    """The close set-up in the picture, or away with it (what the display throws on the wool is the stage's own halo)."""
    if not OBJ:
        return
'''),
('''    watts, rgb = SPILL[state] if on else (0.0, (1.0, 1.0, 1.0))
    OBJ["glyph"].data.energy, OBJ["glyph"].data.color = watts, rgb
    for o, w in OBJ["lamps"].values():
        o.data.energy = w if on else 0.0
    for o in (OBJ["glyph"], *(o for o, _w in OBJ["lamps"].values())):
        o.hide_render = o.data.energy <= 0.0
''','''    for o, w in OBJ["lamps"].values():
        o.data.energy, o.hide_render = w if on else 0.0, not on
'''),
])
edit("basement_room.py",[
('    cl.show(cam["state"] if close else None)\n','    cl.show(close)\n'),
('G["halo"].data.energy = 0.25 * spill, 0.0 if close else spill\n','G["halo"].data.energy = 0.25 * spill, spill\n'),
('focus="screen_phone", fstop=9.0, exposure=-0.6, close=True)','focus="screen_phone", fstop=16.0, exposure=-0.6, close=True)'),
('its display 0.40 of the frame\'s width, a cool or an orange lamp where the sign stands. One camera, seed\n              and set-up for all three (basement_room_close.py); corners in color_phone_close_*.corners.json','its display 0.40 of the frame\'s width; the display and its halo are those of phone_on and phone_signal. One\n              camera, seed and set-up for all three (basement_room_close.py); corners in color_phone_close_*.corners.json'),
])
