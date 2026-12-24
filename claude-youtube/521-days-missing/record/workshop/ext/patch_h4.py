D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
import os
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:100]); s=s.replace(a,b)
    compile(s,f,"exec"); open(D+f+".tmp","w").write(s); os.replace(D+f+".tmp",D+f)
edit("house_exterior_set.py",[
('WEST_LAMP = (-30.0, -5.6)    ','WEST_LAMP = (-36.0, -5.6)    '),
('street_lamp("lamp_west", x, y, z0 + 6.9, 1.0, 12200.0)','street_lamp("lamp_west", x, y, z0 + 6.9, 1.0, 24000.0)'),
('street_lamp(name, x, y, z0 + h - 3.0, -1.0, 11000.0, house=8600.0)','street_lamp(name, x, y, z0 + h - 3.0, -1.0, 16000.0, house=8600.0)'),
('WORD_ARTICLES = ("THE ARTICLES", 0.50, (-17.0, -7.25), -50.0) ','WORD_ARTICLES = ("THE ARTICLES", 0.50, (-16.88, -7.3), -50.0)'),
('''def _sight(x, y, lat, d1=180.0):''','''def _pool_view(x, y):
    """0 on the south verge between the wide lens and the east lamp's pool on the road, where nothing tall may stand."""
    a = np.arctan2(np.asarray(y, float) - WIDE_EYE[1], np.asarray(x, float) - WIDE_EYE[0])
    d = np.hypot(np.asarray(x, float) - WIDE_EYE[0], np.asarray(y, float) - WIDE_EYE[1])
    return 1.0 - ((a > math.radians(11.5)) & (a < math.radians(24.5)) & (np.asarray(y) < -ROAD_HW) & (d > 9.0))


def _sight(x, y, lat, d1=180.0):'''),
('    k = _below_word(sx, sy, rng.uniform(0.5, 1.5, len(sx)), 0.6)\n','    k = _below_word(sx, sy, rng.uniform(0.5, 1.5, len(sx)), 0.6)\n    k = np.where(_pool_view(sx, sy) > 0.5, k, np.minimum(k, 0.55))\n'),
('        & (_below_word(qx, qy, np.full(len(qx), 1.45), 0.52) > 1.4)\n','        & (_below_word(qx, qy, np.full(len(qx), 1.45), 0.52) > 1.4) & (_pool_view(qx, qy) > 0.5)\n'),
('lambda x, y: sage_mask(x, y) * veg.smooth(9.0, 14.0,','lambda x, y: sage_mask(x, y) * _pool_view(x, y) * veg.smooth(9.0, 14.0,'),
])
edit("house_exterior_mats.py",[
('''    crum = _maprange(nt, _math(nt, "ADD", ay,''','''    # dirt off the drive, carried out and run along the road in both lanes round its mouth and under the lamp
    far = _math(nt, "ADD", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", x, 16.0)), _math(nt, "MULTIPLY", _noise(nt, o, 0.6, 4.0, 0.65, mapping=(0.35, 1.6, 1.0)), 14.0))
    col = _mix(nt, _maprange(nt, far, 9.0, 23.0, 0.62, 0.0), col, (0.215, 0.150, 0.098))
    crum = _maprange(nt, _math(nt, "ADD", ay,'''),
])
