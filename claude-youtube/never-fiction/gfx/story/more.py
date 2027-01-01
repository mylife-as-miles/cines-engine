"""Scenes of the graphic world that lie over finished shots, and the rest of the recordings (see scenes.py, kit.py)."""
import json, re
from kit import *
from scenes import *
from scenes import _L  # noqa: F401


_tr = {}
def track(name, a, n, pts):
    """Where points of a finished shot go while its camera moves: the thread is tied to things, not to the glass."""
    k = (name, a, n, tuple(map(tuple, pts)))
    if k not in _tr:
        f = shot(name, a, n / FPS); g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (960, 540), interpolation=cv2.INTER_AREA) for x in f[:n]]; o = [np.float32(pts) / 2]; base = np.float32([[x + dx, y + dy] for x, y in o[0] for dx in (-22, 0, 22) for dy in (-22, 0, 22)]).reshape(-1, 1, 2); p = base
        for i in range(1, len(g)):
            p, ok, _ = cv2.calcOpticalFlowPyrLK(g[i - 1], g[i], p, None, winSize=(41, 41), maxLevel=3); M = cv2.estimateAffinePartial2D(base.reshape(-1, 2), p.reshape(-1, 2), method=cv2.LMEDS)[0]; o.append(np.hstack([np.float32(pts) / 2, np.ones((len(pts), 1), np.float32)]) @ M.T)
        q = np.array(o) * 2; _tr[k] = np.stack([cv2.GaussianBlur(q[:, j].astype(np.float32), (1, 9), 0, sigmaY=2.2, borderType=cv2.BORDER_REPLICATE) for j in range(q.shape[1])], 1)
    return _tr[k]
def tied(q, t, sag): a, b = q; m = (a + b) / 2; return spline([(*a, 0), (*(a * .72 + b * .28 + [0, sag * .8]), 0), (*(m + [0, sag]), 0), (*(a * .28 + b * .72 + [0, sag * .8]), 0), (*b, 0)], 160)
FLAT = Cam()


@scene(208 / 24, 1)
def sisters(c, t):
    """1.02  'They were like sisters': the thread ties one cup to the other."""
    cut = 115 / 24; i = int(round(t * FPS)); u = smooth(2.3, 3.2, t)
    if t < cut - .01: full(c, at(shot("1.02a"), t)); q = track("1.02a", 0, 115, [(738, 560), (1290, 545)])[min(i, 114)]; shade(c, -300, 700, .34 * out(2.2, .6, t), True); talk(c, t, [([("like sisters", 168)], [2.38, 2.62], 4.5)], 96, 110); thread(c, FLAT, tied(q, t, 62), 0, u, wide=6.5, floor=0)
    else: full(c, at(shot("1.02b"), t - cut)); q = track("1.02b", 0, 93, [(700, 612), (915, 640)])[min(max(i - 115, 0), 92)]; thread(c, FLAT, tied(q, t, 46), 0, 1, wide=8, floor=0)


_heads = None
def heads():
    global _heads
    if _heads is None:
        bad = re.compile(r"sex|prostit|maria|saceanu|blood|stab|butcher|dismember|body|corpse|slit|throat|mum|mother|family|boyfriend|facebook|misog|x account|jeffrey|plastic|horrif|gore|knife|knives|father|hitch|autis|escort|sheets|benjamin|\bday\b|cousin|baby", re.I); _heads = [h for h, *_ in json.load(open(ROOT / "design/headlines.json")) if re.search("dexter", h, re.I) and not bad.search(h) and 34 < len(h) < 82]
    return _heads


@scene(157 / 24)
def the_night_she_died(c, t):
    """1.03  'Almost everything written about Maria is about the night she died.' Real headlines cover her kitchen; every one of them has the same word. Then the thread clears them away."""
    full(c, at(shot("1.03a"), t)); r = np.random.default_rng(4); H_ = heads(); cam = Cam(near=1 + .012 * t, yaw=-1.5 + .5 * t); front = mix(-900, 3300, smooth(3.9, 5.5, t)); n = 54
    for k in range(n):
        h = H_[(k * 7) % len(H_)]; l = line(h, 46, 640); w, hh = l.w + 64, 104; row = k % 11; x, y = r.uniform(250, 1670), 20 + row * 104 + r.uniform(-16, 16); rz = r.normal(0, 2.6); z = -k * 1.1; t0 = .02 + 3.05 * (k / n) ** .8; u = out(t0, .42, t)
        if u <= 0: continue
        gone = clamp((front - x) / 700); g = gone * gone; C = Card(w, hh, (x + 1500 * g, y - 60 * math.sin(gone * 3) + 300 * g, mix(-700, z, u) - 260 * g), (30 * g, -50 * g, rz + (1 - u) * 7 + 34 * g))
        if x + 1500 * g - w / 2 > 2500: continue
        m = [x for x in re.finditer("dexter", h, re.I)][:1]; o = line(h[:m[0].start()].rstrip() + " ", 46, 640).w + (line("x y", 46, 640).w - line("x", 46, 640).w - line("y", 46, 640).w if m[0].start() and h[m[0].start() - 1] == " " else 0) if m[0].start() else 0; wd = line(h[m[0].start():m[0].end()], 46, 640).w
        def paint(c):
            c.drawRect(skia.Rect(0, 0, w, hh), ink((206, 199, 184) if k % 3 else (190, 185, 174))); v = smooth(2.72 + .25 * (x / 1900), 3.0 + .25 * (x / 1900), t)
            if v > 0: c.drawRect(skia.Rect.MakeXYWH(32 + o - 8, 24, (wd + 16) * v, 58), ink((92, 176, 160), .95))
            c.drawPath(l.path(32, 68), ink((26, 28, 28)))
        C.put(c, cam, paint, alpha=min(1, u * 2), shadow=.5, floor=30, soft=.35, edge=(150, 144, 130), light=.05)
    a = smooth(.0, 1.6, t) * (1 - smooth(4.0, 5.3, t))
    if a > 0: c.drawPaint(skia.Paint(BlendMode=skia.BlendMode.kMultiply, Shader=skia.GradientShader.MakeRadial((900, 500), 1150, [skia.Color(*[int(mix(255, v, a)) for v in q]) for q in ((228, 210, 178), (170, 148, 122), (64, 56, 54))], [0, .45, 1])))
    if 3.9 < t < 5.6: p = np.array([(front + 190 * math.sin(v * 3.1) - 60, y, -300) for v, y in zip(np.linspace(0, 1, 120), np.linspace(-200, 1300, 120))]); thread(c, cam, p, wide=9, floor=30)


@scene(174 / 24, 1)
def better_life(c, t):
    """1.04  Ina Suci's words about her."""
    full(c, at(shot("1.04a"), t)); a = out(2.2, .9, t); shade(c, 1120, 480, .80 * a, True); shade(c, -100, 1100, .42 * a)
    talk(c, t, [([("came to the UK", "r"), ("to have a", "r"), ("better life.", 168)], [2.55, 3.05, 3.25, 3.4, 3.78, 4.05, 4.22, 4.38, 4.62], 5.35)], 96, 690); talk(c, t, [([("She was a", "r"), ("survivor.", 210, (255, 222, 158))], [5.6, 5.72, 5.84, 6.04], 99)], 96, 690)


@scene(284 / 24, 1)
def her_father(c, t):
    """1.05  What she wanted; and the chair the thread is tied to."""
    a, b = 74 / 24, 170 / 24; i = int(round(t * FPS)); full(c, at(shot("1.05a"), t) if i < 74 else at(shot("1.05b"), t - a) if i < 170 else at(shot("1.05c"), t - b))
    if t < 5.5: g = smooth(4.7, 5.2, t); shade(c, -200, 620, .62 * out(2.4, .6, t) * (1 - g), True); talk(c, t, [([("a family of her own.", 124)], [2.74, 2.88, 3.26, 3.52, 3.68], 4.75)], 96, 96)
    if i >= 170: q = track("1.05c", 0, 114, [(870, 205), (1010, 410)])[min(i - 170, 113)]; u = smooth(9.75, 10.9, t); shade(c, -200, 560, .45 * out(10.3, .6, t), True); thread(c, FLAT, spline([(-80, 250, 0), (300, 330, 0), (620, 300, 0), (*q[0], 0), (q[0][0] + 110, q[0][1] + 20, 0), (*q[1], 0)], 300), 0, u, wide=6, floor=0, shadow=.3); talk(c, t, [([("her father.", 150, (255, 222, 158))], [10.6, 10.8], 99)], 96, 96)


@scene(8.6)
def locker(c, t):
    """2.08  He rents a storage locker. The camera above the yard keeps every moment of it; the thread hangs them up."""
    ft = footage(NEWS, 161.06, 170.7, (608, 800, 0, 0)); pic = at(ft, t); cam = Cam(x=940 + 7 * t, y=540, near=1.0 + .009 * t, yaw=-3.5 + .7 * t, focus=0, lens=.015); ground(c, cam, "cold", [(pic, 400, 540, 1100, .55)], t, 1.15)
    th = spline([(-400, 150, 40), (400, 128, 20), (860, 150, 0), (1230, 176, 0), (1600, 150, 0), (2300, 90, 0)], 500); C = Card(700, 921, (400, 545, 0), (0, 8, 0))
    for k, (ts, x) in enumerate(((1.7, 885), (3.6, 1240), (5.9, 1595))):
        u = out(ts, .75, t)
        if u <= 0: continue
        im = at(ft, ts); P = Card(292, 372, (mix(400, x, u), mix(545, 362 + 10 * math.sin(k * 2), u), mix(-120, 0, u)), (0, mix(8, 0, u), (1.6, -1.2, 2.0)[k] + 1.1 * math.sin(t * 1.3 + k)), mix(2.2, 1, u)); P.put(c, cam, picture(image(im), 292, 372, 12), shadow=.5, edge=(200, 196, 186), light=.05)
    C.put(c, cam, picture(image(pic), 700, 921)); thread(c, cam, th, 0, out(.2, 1.6, t), wide=6, floor=30)
    for k, (ts, x) in enumerate(((1.7, 885), (3.6, 1240), (5.9, 1595))):
        if t > ts + .4: q, z = cam.point((x, 184, -6)); c.drawRoundRect(skia.Rect.MakeXYWH(float(q[0]) - 11, float(q[1]) - 32, 22, 46), 4, 4, ink((214, 160, 66))); c.drawRoundRect(skia.Rect.MakeXYWH(float(q[0]) - 11, float(q[1]) - 32, 9, 46), 4, 4, ink((246, 202, 112)))
    talk(c, t, [([("“for university.”", 128)], [3.1, 3.34], 4.75), ([("his own", "r"), ("phone number", 128)], [5.18, 5.36, 5.64, 6.04], 6.7), ([("and his", "r"), ("home address.", 128, COLD)], [6.78, 6.84, 6.94, 7.22], 99)], 800, 690)


@scene(8.3)
def tape(c, t):
    """2.24b  The first officer asks about the tape in his car."""
    a = 29.98; pic = at(footage(BODY, a, 38.25, (608, 640, 0, 40)), t); v = vo("2.24b", BODY, a, 38.25); cam = Cam(x=965 - 5 * t, y=540, near=1.0 + .012 * t, yaw=4 - .7 * t, focus=0, lens=.015); ground(c, cam, "night", [(pic, 1400, 540, 1150, .9)], t); C = Card(880, 926, (1420, 548, 0), (0, -9, 0))
    th = spline([(2300, 905, 60), C.spot(.5, .97), (900, 890, -40), (400, 880, -10), (-600, 860, 40)]); thread(c, cam, carry(th, v, t, 70, 2300, 26, .30, 1, .05), floor=40, col=turned(t, (2.34, 2.95), (5.8, 6.85))); C.put(c, cam, picture(image(pic), 880, 926))
    talk(c, t, [([("Or brought it with you,", "r"), ("about your person?", "r")], [.0, .36, .72, .88, 1.04, 1.3, 1.6, 1.94], 2.28), ([("Brought it", 104, COLD), ("with me.", 104, COLD)], [2.34, 2.56, 2.68, 2.8], 3.05), ([("Why would you", 108), ("bring tape", 108, GOLD), ("with you?", 108)], [3.1, 3.5, 4.2, 4.44, 4.56, 4.74, 4.96], 5.72), ([("It was", 128, COLD), ("in my car.", 128, COLD)], [5.84, 6.02, 6.16, 6.28, 6.44], 7.05), ([("Where's your car?", 104)], [7.12, 7.35, 7.56], 99)], 130, 330)


T1, T2, AR = 7.55, 9.35, 9.55                       # 'Seven minutes later'; the time is 3.42; the arrest begins
@scene(AR + 5.35)
def under_arrest(c, t):
    """3.17-3.19  Two times on one thread, an hour apart; seven minutes more, and the time itself opens into the arrest."""
    if t < AR + .9:
        a, b = at(shot("0.04a"), min(t, 5.5)), at(shot("0.01a"), min(t + 1, 6)); X1, X2 = 330, 1870; k = keys(t, (0, (X2 - 40, 560, 1.28, -4)), (1.9, (X2 - 60, 560, 1.34, -2)), (3.3, (X1 + 120, 560, 1.28, 4)), (4.5, (X1 + 180, 560, 1.32, 3)), (6.0, (1100, 600, .84, 0)), (T1 - .25, (1110, 600, .86, 0)), (T1 + .75, (X2, 850, 2.35, 0)), (AR, (X2, 850, 2.5, 0))); cam = Cam(k[0], k[1], 0, k[2], k[3], focus=0, lens=.0)
        ground(c, cam, ((36, 56, 84), (11, 18, 32)), [(a, X1, 400, 900, .5), (b, X2, 400, 900, .6)], t, 1.1); A, B = Card(860, 484, (X1, 370, 0), (0, 4, 0)), Card(860, 484, (X2, 370, 0), (0, -4, 0)); A.put(c, cam, picture(image(a), 860, 484)); B.put(c, cam, picture(image(b), 860, 484))
        th = spline([(-1500, 690, 0), (X1, 690, 0), (1100, 704, 0), (X2, 690, 0), (3600, 690, 0)], 600); thread(c, cam, th, 0, 1, wide=5, floor=30, alpha=1 - smooth(T1, T1 + .5, t)); c.save(); c.concat(cam.plane(([1, 0, 0], [0, 1, 0], [0, 0, -12])))
        for X in (X1, X2): c.drawCircle(X, 690, 13, ink((0, 0, 0), .4, 6)); c.drawCircle(X, 690, 12, ink(GOLD)); c.drawCircle(X - 3, 687, 5, ink((255, 228, 166)))
        say(c, line("2.40", 190, 740, 100, True), X1, 890, t, 2.3, align=.5)
        talk(c, t, [([("nearly an hour", 96, GOLD)], [3.44, 3.66, 4.0], 7.3)], 1100, 790, .5)
        step = int(clamp(math.floor((t - T1 - .75) / .135) + 1, 0, 7)); now = "3.%02d" % (35 + step); l = line(now, 190, 740, 100, True); c.restore()
        if t < AR: c.save(); c.concat(cam.plane(([1, 0, 0], [0, 1, 0], [0, 0, -12]))); say(c, l, X2, 890, t, -1, align=.5); c.restore()
    if t >= T2:
        a = 60.76; pic = at(footage(BODY, a, 66.0, (540, 576, 0, 90)), t - AR); v = vo("3.19", BODY, a, 66.0, AR); u = smooth(AR + .75, AR + 2.1, t)
        def world(c):
            cam = Cam(x=mix(520, 965, u), y=mix(660, 540, u), near=mix(2.35, 1.0, u) + .01 * (t - AR), yaw=mix(0, -3, u) + .5 * (t - AR) * u, focus=0, lens=.015); ground(c, cam, ((70, 84, 92), (22, 30, 38)), [(pic, 480, 540, 1100, .6)], t); C = Card(870, 928, (480, 548, 0), (0, 8 * u, 0))
            th = spline([(-400, 905, 60), C.spot(.5, .97), (1000, 890, -40), (1500, 880, -10), (2500, 860, 40)]); thread(c, cam, carry(th, v, t, 66, 2300, 26, .30, 1, .05), floor=40, alpha=u); C.put(c, cam, picture(image(pic), 870, 928)); tt = t - AR
            talk(c, tt, [([("…and you're", "r"), ("under arrest", 124), ("on suspicion", 124), ("of murder.", 124, GOLD)], [2.2, 2.66, 2.9, 3.08, 3.3, 3.46, 3.72, 3.94], 99)], 990, 300)
        if t < AR + .8:
            k2 = Cam(1870, 850, 0, 2.5); p = skia.Path(l.path(1870 - l.w / 2, 890)); m = k2.plane(([1, 0, 0], [0, 1, 0], [0, 0, -12])); p.transform(m); px, py = fattest(l, 2); q = m.mapXY(1870 - l.w / 2 + px, 890 + py); opened(c, p, t, AR - .05, .85, world, (q.x(), q.y()), 34)
        else: world(c)


@scene(19.3)
def nightmare(c, t):
    """4.09  The judge on what she walked into."""
    a = 138.62; ft = footage(NEWS, a, 152.44, (608, 656, 0, 4)); pic = at(ft, min(t, 13.7)); v = vo("4.09", NEWS, a, 157.9); g = smooth(13.4, 14.8, t); cam = Cam(x=950 + 4 * t + 40 * g, y=540, near=1.0 + .006 * t, yaw=-3.4 + .36 * t, focus=0, lens=.02); ground(c, cam, "record", [(pic, 480, 540, 1150, .75 * (1 - .5 * g))], t); C = Card(870, 938, (mix(480, 330, g), 548, mix(0, 320, g)), (0, mix(8, 16, g), 0))
    th = spline([(-400, 905, 60), (500, 900, 30), (1000, 890, -40), (1500, 880, -10), (2500, 860, 40)]); thread(c, cam, carry(th, v, t, 62, 2300, 26, .30, 1, .05), floor=40); C.put(c, cam, picture(image(pic), 870, 938, dim=.5 * g))
    talk(c, t, [([("The scene Maria faced", "r"), ("upon arrival at the Airbnb", "r"), ("and upon entering your bedroom,", "r")], [.02, .38, .72, 1.06, 1.48, 1.78, 2.18, 2.84, 3.02, 3.56, 4.36, 4.62, 5.0, 5.28], 7.4), ([("was the stuff of", "r"), ("nightmares.", 138)], [7.6, 7.96, 8.16, 8.42, 8.8], 10.15), ([("But sadly this was", "r"), ("no nightmare", 124), ("but the", "r"), ("reality", 138, GOLD)], [9.9 + .3, 10.34, 10.72, 11.06, 11.24, 11.5, 12.1, 12.7, 12.88], 13.55)], 985, 320)
    talk(c, t, [([("of what you had planned", "r"), ("and staged in the form of a", "r"), ("Dexter-style", 138), ("kill room.", 138)], [13.65, 13.74, 13.88, 14.08, 14.24, 14.56, 14.92, 15.44, 16.26, 16.34, 16.7, 17.02, 17.14, 18.1, 18.5], 99)], 900, 330)


@scene(16.3)
def the_rest_of_their_lives(c, t):
    """4.13b  The detective, for the people who were waiting. The same world the other way round, and warm."""
    a = 88.93; pic = at(footage(NEWS, a, 104.72, (608, 656, 0, 10)), t); v = vo("4.13b", NEWS, a, 104.75); cam = Cam(x=965 - 3 * t, y=540, near=1.0 + .007 * t, yaw=3.6 - .4 * t, focus=0, lens=.015); ground(c, cam, ((122, 78, 40), (44, 26, 18)), [(pic, 1420, 540, 1150, .6)], t); C = Card(870, 938, (1430, 548, 0), (0, -8, 0))
    th = spline([(2300, 905, 60), C.spot(.5, .97), (900, 890, -40), (400, 880, -10), (-600, 860, 40)]); thread(c, cam, carry(th, v, t, 62, 2300, 26, .30, 1, .05), floor=40); C.put(c, cam, picture(image(pic), 870, 938)); o = -.43
    w = lambda *x: [v + o for v in x]
    talk(c, t, [([("For them to hear about", "r"), ("Maria's final moments,", "r")], w(.45, .55, .68, .9, 1.35, 2.16, 2.52, 2.8), w(3.4)[0]), ([("to know that Benjamin Day", "r"), ("had planned this murder,", "r")], w(3.48, 3.56, 3.76, 3.9, 4.2, 4.46, 4.64, 4.9, 5.1), w(5.55)[0]), ([("to know about the injuries", "r"), ("that he inflicted on Maria", "r"), ("and the way that he left her", "r"), ("inside that address", "r")], w(5.62, 5.7, 5.9, 6.1, 6.24, 6.5, 6.74, 6.9, 7.26, 7.48, 7.7, 8.34, 8.6, 8.76, 8.92, 9.08, 9.28, 9.52, 9.84, 10.06), w(10.3)[0]), ([("is just", "r"), ("really sad", 138), ("for them,", "r")], w(10.36, 10.6, 10.78, 11.02, 11.34, 11.52), w(11.68)[0]),
                   ([("and something that", "r"), ("they're never", 112), ("going to", 112), ("get over,", 112)], w(11.7, 11.92, 12.18, 12.38, 12.5, 12.64, 12.76, 12.86, 12.96), w(13.1)[0]), ([("this is going to continue", "r"), ("to affect them", "r"), ("for the rest", 120), ("of their lives.", 120, GOLD)], w(13.15, 13.4, 13.54, 13.64, 13.78, 14.2, 14.4, 14.6, 14.74, 14.88, 14.96, 15.06, 15.22, 15.36), 99)], 120, 320)
