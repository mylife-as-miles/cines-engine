N="$WORK/bsmt/new/"
def edit(f,pairs):
    s=open(N+f).read()
    for a,b in pairs: assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(N+f,"w").write(s)
edit("basement_room_mats.py",[
('''    `screen_strength` lights it an even neutral white inside rounded corners (0 leaves black glass)."""
''','''    `screen_strength` lights it an even neutral white inside rounded corners (0 leaves black glass), and `corner_cut` = 1
    takes away the sheet's square corners, which from low down stand out over the phone's round ones."""
'''),
('''        m.cycles.emission_sampling = "NONE"                      # the light above the glass does the lighting
''','''        cut = _n(nt, "ShaderNodeValue")
        cut.name = "corner_cut"
        cut.outputs[0].default_value = 0.0
        _link(nt, _inv(nt, _math(nt, "MULTIPLY", _inv(nt, inside), cut.outputs[0])), b.inputs["Alpha"])
        m.cycles.emission_sampling = "NONE"                      # the light above the glass does the lighting
'''),
])
edit("basement_room.py",[
('''    st.OBJ["blanket"].hide_render = close                  # (the close camera has it yarn by yarn)
''','''    mt.M["phone screen"].node_tree.nodes["corner_cut"].outputs[0].default_value = float(close)
    st.OBJ["blanket"].hide_render = close                  # (the close camera has it yarn by yarn)
'''),
])
