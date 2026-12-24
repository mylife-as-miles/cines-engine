p="gfx3/shots_lines.py"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("c = SIGNAL if i == 0 else s.COL[i]; A[k]","c = SIGNAL if i == 0 and s.cold < .5 else s.COL[i]; A[k]")
r('''def make(shot, g, dur):
    return {"v2-05-05": reach, "v2-05-08": ringed, "v2-05-13": crossing}''','''# ------------------------------------------------------------------------------------------------------------------ 07-02
def backs(g, dur):
    """How 0  could .18  they tell .56  who .84  was 1.04  sending 1.18  them 1.46. Go round them as you like: each one turns its dark back to you."""
    R = Ring(g, cold=1.); V, T, B, I = (.30, .05, 1.0), (.0, .62, .74), (.03, .16, 1.0), (.52, .06, .95); R.COL = np.array([V, T, B, V, T, I, B, T, V, B]); hop = lambda *a: a
    talk = [hop(-.10, 2, 7, .34, .6), hop(.12, 7, 3, .32, .7), hop(.40, 3, 9, .32, .7), hop(.62, 9, 5, .30, .6), hop(.86, 6, 1, .30, .75), hop(.95, 8, 4, .30, .6)]
    # sending: every one of them at once, all to the same place, and none shows its face
    talk += [hop(1.18 + .022 * k, i, (i + 5) % 10, .36, .80) for k, i in enumerate((4, 7, 2, 9, 1, 6, 3, 8, 5, 0))]
    lands = [(a + f, j, .8) for a, i, j, f, u in talk] + [(a, i, .9) for a, i, j, f, u in talk]; hits = [(a + f, j, .55, R.COL[i]) for a, i, j, f, u in talk]
    # polar path outside the ring: angle, radius, height
    an = Track((0, 214.), (.55, 200.), (.84, 184.), (1.18, 148.), (1.60, 131.), (dur, 124.)); rr = Track((0, 3.75), (.84, 3.95), (1.18, 4.35), (1.6, 4.85), (dur, 4.55)); hz = Track((0, .74), (.84, .66), (1.3, .92), (dur, .80))
    pol = lambda a, d, z: np.array([math.sin(math.radians(a)) * d, math.cos(math.radians(a)) * d, z])
    ey = lambda t: pol(float(an(t)), float(rr(t)), float(hz(t))); aa = Track((0, 238.), (.84, 214.), (1.3, 120.), (dur, 96.)); ar = Track((0, 1.55), (.84, 1.2), (1.3, .5), (dur, .5))
    roll = Track((0, 4.), (.84, 2.), (1.15, -6.), (1.6, -1.), (dur, 0.)); fov = Track((0, 40.), (.84, 43.), (1.2, 48.), (1.7, 42.), (dur, 39.)); fd = Track((0, 1.35), (.7, 1.5), (1.3, 2.3), (dur, 2.1))
    def view(t): c = look(ey(t), pol(float(aa(t)), float(ar(t)), .52), float(fov(t)), float(roll(t))); return c, float(fd(t)), .020
    def state(t):
        gl = np.full(10, .62)
        for a, j, k in lands:
            if t > a: gl[j] += k * math.exp(-(t - a) * 6) * ss(a, a + .04, t)
        # the turning: a little late, a little past, each in its own time
        yaw = np.zeros(10)
        for i in range(10):
            lag = .035 + .05 * ((i * 7) % 10) / 10; d = ey(max(0., t - lag))[:2] - R.base[i][:2]; yaw[i] = math.atan2(d[0], d[1])
        return dict(glow=np.minimum(gl, 1.6), talk=talk, turn=yaw, dark=1., hits=hits, kind=np.full(10, 2.))
    def shot(t, sub): sub = moments(t, sub, (.80, 5), (1.45, 8), (9, 5)); return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.11, exposure=1.25))
    return shot


def make(shot, g, dur):
    return {"v2-05-05": reach, "v2-05-08": ringed, "v2-05-13": crossing, "v2-07-02": backs}''')
open(p,"w").write(s)
