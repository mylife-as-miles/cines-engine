import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shots_lines.py',[
 ("28.5, -.034), D=2.3,","28.5, -.034), D=2.0,"),
 ("s.lag = (.20, .17, .15, .09, .03, .01, 0., -.01, -.02, -.03, -.04); s.tl = (.70, .78, .84, .82, .80, .74, .70, .71, .73, .76, .79); gx = (-.45, -.30, -.13, -.02, .10, .08, .05, .05, .05, .05, .05); s.via = []\n        for i, (a, b) in enumerate(zip(s.H0, s.H1)):",
  "s.lag = (.20, .17, .15, .09, .03, .0); s.tl = (.70, .78, .84, .82, .80, .56); gx = (-.45, -.30, -.13, -.02, .10, .08); s.via = []; s.TA = s.GO + s.lag[5] + s.tl[5]\n        for i, (a, b) in enumerate(zip(s.H0[:6], s.H1)):"),
 ("""        P = s.H0.copy()
        for i in range(len(P)): u = io((t - s.GO - s.lag[i]) / s.tl[i], 2.3); P[i] = s.via[i](u) + (0, -.13 * ss(2.02, s.GO, t) * (1 - ss(s.GO, s.GO + .12, t)) * (i > 1), 0)      # drawn back a little before it goes
        return P""",
  """        P = s.H0.copy(); back = np.array([0, -.13 * ss(2.02, s.GO, t) * (1 - ss(s.GO, s.GO + .12, t)), 0])                                                       # drawn back a little before it goes
        for i in range(6): u = io((t - s.GO - s.lag[i]) / s.tl[i], 2.3); P[i] = s.via[i](u) + back * (i > 1)
        # the end of the line leads; the table and the telephone lie beyond it, and the light runs on there once the end has arrived
        u = min(io((t - s.GO - s.lag[5]) / s.tl[5], 2.3), .97); d = unit(s.via[5](u + .02) - s.via[5](u)); a, w = ss(s.GO, s.GO + .15, t), ss(s.TA - .08, s.TA, t)
        for i in range(6, len(P)): P[i] = (P[5] + (s.H0[i] - s.H0[5]) * (1 - a) + d * .07 * (i - 5) * a) * (1 - w) + s.H1[i] * w
        return P"""),
 ("        if t > s.GO: h2 = L2 + .03\n","        if t > s.GO: h2 = L2 + .03 if t < s.TA - .08 else min(L2 + .03, k[9] + mixf(.35, L2 - k[9] + .03, io((t - s.TA) / .20, 1.6)))\n"),
])
edit('shaders/lines_rooms.glsl',[
 ("if(n<f&&n>tp&&n<t){ t=n; top=(mn.z>=n&&dw.z<0.&&s==rg[i].x)?1.:0.; } }","if(n<f&&f>tp&&n<t){ top=(mn.z>=n&&dw.z<0.&&s==rg[i].x)?1.:0.; t=max(n,tp+.002); } }      // what would stand out of the glass is seen on it"),
])
