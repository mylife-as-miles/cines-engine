D="$WORK/bsmt/new/"
p=D+"basement_room_mats.py"
s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''(0.330, 0.245, 0.128), (0.200, 0.142, 0.072)))''','''(0.322, 0.245, 0.136), (0.194, 0.142, 0.080)))''')
r('''0.002, 0.020, 1.0, 0.0, smooth=True)
    stain''','''0.000, 0.030, 1.0, 0.0, smooth=True)
    stain''')
r('''_math(nt, "MULTIPLY", ring, 0.38), col, (0.120, 0.078, 0.036))''','''_math(nt, "MULTIPLY", ring, 0.26), col, (0.115, 0.080, 0.042))''')
r('''_math(nt, "ABSOLUTE", _add(nt, du, sway)), 0.004, 0.017, 1.0, 0.0''','''_math(nt, "ABSOLUTE", _add(nt, du, sway)), 0.003, 0.028, 1.0, 0.0''')
r('''_math(nt, "MULTIPLY", weep, 0.62), col''','''_math(nt, "MULTIPLY", weep, 0.50), col''')
r('''mapping=(1.1, 0.0, 0.0)), 0.44))''','''mapping=(1.1, 0.0, 0.0)), 0.40),
                _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, o, 7.0, 6.0, 0.68, offset=(6.0, 0.0, 3.0)), 0.5), 0.34))''')
r('''wet = _maprange(nt, over, -0.05, 0.03, 1.0, 0.0, smooth=True)''','''wet = _maprange(nt, over, -0.16, 0.06, 1.0, 0.0, smooth=True)''')
r('''0.48, 0.62, 0.0, 0.70))
    col = _mix(nt, alga, col, (0.066, 0.120, 0.050))''','''0.48, 0.66, 0.0, 0.50))
    col = _mix(nt, alga, col, (0.072, 0.112, 0.056))''')
r('''_maprange(nt, x, win[0] - 0.10, win[0] + 0.05, 0.0, 1.0), _maprange(nt, x, win[1] - 0.05, win[1] + 0.10, 1.0, 0.0)''','''_maprange(nt, x, win[0] - 0.16, win[0] + 0.22, 0.0, 1.0, smooth=True), _maprange(nt, x, win[1] - 0.22, win[1] + 0.16, 1.0, 0.0, smooth=True)''')
r('''_math(nt, "MULTIPLY", drip, 0.62), col, _mix''','''_math(nt, "MULTIPLY", drip, 0.55), col, _mix''')
r('''                    _math(nt, "MULTIPLY", leak, 0.035))
''','''                    _math(nt, "MULTIPLY", leak, 0.035))
        # paint lets go in plates: small cracked cells give the coast its corners
        for size, amount in ((9.0, 0.040), (24.0, 0.030)):
            cell = _vor(nt, o, size)
            loss = _add(nt, loss, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _xyz(nt, cell.outputs["Color"])[0], 0.5), amount))
''')
r('''offset=(3.7, 8.1, 0.0)), 0.44, 0.58, 0.0, 0.86, smooth=True)''','''offset=(3.7, 8.1, 0.0)), 0.38, 0.64, 0.0, 0.86, smooth=True)''')
r('''offset=(0.4, 3.3, 0.0)), seep), 0.52, 0.60, 0.0, 1.0, smooth=True)''','''offset=(0.4, 3.3, 0.0)), seep), 0.49, 0.66, 0.0, 1.0, smooth=True)''')
open(p,"w").write(s)
