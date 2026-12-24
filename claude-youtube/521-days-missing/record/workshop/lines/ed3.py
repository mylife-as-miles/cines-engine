p="gfx3/shots_lines.py"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
r("                    X[:, 1:-1] += .10 * (.5 * (X[:, 2:] + X[:, :-2]) - X[:, 1:-1]) * live[:, None, None]\n",
"""                    D = X[:, 2:] - X[:, :-2]; l = np.linalg.norm(D, axis=2, keepdims=True); lo2 = .90 * (L[:, 1:] + L[:, :-1]); e = D / np.maximum(l, 1e-5) * np.maximum(0, lo2 - l) * .16 * live[:, None, None]; X[:, 2:] += e * inv[:, 2:]; X[:, :-2] -= e * inv[:, :-2]   # a cable will not fold sharply
""")
r('"lines_fall3"','"lines_fall4"')
open(p,"w").write(s)
