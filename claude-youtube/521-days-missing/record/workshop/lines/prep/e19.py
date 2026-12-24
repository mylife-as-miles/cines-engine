import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shots_lines.py',[
 ("    LAND = (1.02, 1.36, 1.80)\n","    LAND = (1.02, 1.36, 1.80)\n    # the camera of the shot before (v2-07-10), .1 s before the cut and on it: its place in the basement (right, up, forward, in metres from the plate's lens), where it looks (right, forward),\n    # and its base zoom. From tools/dolly.py with that shot's line in design/edit/moves.json; if that move is changed, these are too\n    STOP = ((-.1022, .0173, -.1330), (.0251, .99968)), ((-.1099, .0186, -.1427), (.02695, .99964)), 1.05546\n"),
 ("c, X, N = s.axes(1, 0.); tx = s.g[1][\"r\"][\"view\"][\"tx\"]; e0 = c - N * 1.6 / tx; far = c + N * 2.; s.fov0 = math.degrees(2 * math.atan(tx * 9 / 16 / 1.0341))          # exactly the last frame of the shot before",
  "_, X, N = s.axes(1, 0.); tx = s.g[1][\"r\"][\"view\"][\"tx\"]; (e1, f1), (e0, far) = [(p, p + (X * f[0] + N * f[1]) * (1.6 / tx + 2.)) for p, f in ((s.world(1, q, 0.), f) for q, f in s.STOP[:2])]; s.fov0 = math.degrees(2 * math.atan(tx * 9 / 16 / s.STOP[2]))     # the move of the shot before goes on"),
 ("s.ey = Track((-.1, e0), (0, e0),","s.ey = Track((-.1, e1), (0, e0),"),
 ("s.at = Track((-.1, far), (0, far),","s.at = Track((-.1, f1), (0, far),"),
 ("pnN=np.array([a[2] for a in ax]), pnS=s.pS)","pnN=np.array([a[2] for a in ax]), pnS=s.pS * np.where([[0] * 4, [1, 1, 0, 0], [0] * 4], 1 + .03 * (1 - ss(.02, .14, tt)), 1.))      # the first glass starts a little larger than its picture: no rim in the opening frames"),
])
