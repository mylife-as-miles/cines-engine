D="$WORK/bsmt/new/"
p=D+"basement_room_set.py"
s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("PLY, ROLL, WOOL = 0.0064, 0.0240, 0.0088 ","PLY, ROLL, WOOL = 0.0064, 0.0226, 0.0090 ")
r("puff = 0.90 + 0.17 * np.minimum(edge, 1.3)","puff = 0.94 + 0.07 * np.minimum(edge, 1.3)")
r('''    # no layer lies square on the next, and no edge is straight
    a = 0.030 * np.sin(5.1 * k + 0.6)
    X, Y = x - 0.35, y - 0.236
    x, y = x - a * Y + 0.011 * np.sin(7.3 * k + 1.0), y + a * X + 0.009 * np.sin(6.1 * k + 2.2)
''','''    # thick cloth has no sharp corner: the plan's corners are drawn in to an arc
    X, Y, rc = x - 0.35, y - 0.236, 0.060
    px, py = np.clip((np.abs(X) - 0.35 + rc) / rc, 0, 1.2), np.clip((np.abs(Y) - 0.236 + rc) / rc, 0, 1.2)
    sx, sy = np.sqrt(1 - 0.5 * np.minimum(py, 1) ** 2), np.sqrt(1 - 0.5 * np.minimum(px, 1) ** 2)
    x, y = x - np.sign(X) * rc * px * (1 - sx), y - np.sign(Y) * rc * py * (1 - sy)
    # no layer lies square on the next, and no edge is straight
    a = 0.020 * np.sin(5.1 * k + 0.6)
    X, Y = x - 0.35, y - 0.236
    x, y = x - a * Y + 0.008 * np.sin(7.3 * k + 1.0), y + a * X + 0.006 * np.sin(6.1 * k + 2.2)
''')
open(p,"w").write(s)
