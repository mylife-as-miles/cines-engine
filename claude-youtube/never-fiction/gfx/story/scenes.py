"""The scenes of the one graphic world (kit.py). Every scene is a function of time; word times are those of the recordings and takes themselves.
    <gfx python> gfx/story/scenes.py still NAME T out.png [NAME T out.png ...]
    <gfx python> gfx/story/scenes.py film NAME [...]            -> out/story/NAME.mp4
Words on the screen are only words that are being said, or the name and the time the line is about."""
import json, sys
sys.modules.setdefault("scenes", sys.modules[__name__])
import kit as K
from kit import *
CL = ROOT / "out/clips"; FULL = (1920, 1080, 0, 0)
def shot(i, a=0.0, n=6.0): return footage(CL / f"{i}.mp4", a, a + n, FULL)
S = {}
def scene(seconds, sub=3):
    def reg(f): S[f.__name__] = (seconds, f, sub); return f
    return reg
_L = {}
def line(text, size, wght=600, wdth=100, digits=False):
    k = (text, size, wght, wdth, digits)
    if k not in _L: _L[k] = Line(text, size, wght, wdth, track=-.012 if size > 90 else -.004, digits=digits)
    return _L[k]
RUN, KEY = (58, 480), (126, 720)


def talk(c, t, pages, x, y, align=0.0, lead=1.18):
    """Pages of spoken words. A page: (lines, times, gone). A line: (text, 'r' running | 'k' key | size, colour). Times: one for every word of the page, in order.
    The lines of a page stand where they will end from the start: nothing jumps when the next word comes."""
    for lines, times, gone in pages:
        if gone < 900: gone = max(times[-1] + .28, gone - .21)          # the old words are gone when the next one is said
        if t < times[0] - .1 or t > gone + .45: continue
        L = []
        for text, how, *col in lines:
            size, w = RUN if how == "r" else KEY if how == "k" else (how, 720 if how > 90 else 480); L.append((line(text, size, w), col[0] if col else PAPER))
        yy, n = y, 0; assert sum(len(l.words) for l, _ in L) == len(times), (lines, len(times))
        for i, (l, col) in enumerate(L):
            yy += l.size * (lead if i and L[i - 1][0].size > 90 else 1.12 if i else .74) if i else l.cap
            if i and l.size > 90 > L[i - 1][0].size: yy += l.size * .02
            say(c, l, x, yy, t, times[n:n + len(l.words)], col, align, gone=gone); n += len(l.words)


def full(c, a, dim=0.0):
    c.drawImageRect(image(a), skia.Rect(0, 0, W, H), LIN)
    if dim: c.drawPaint(ink((0, 0, 0), dim))
def shade(c, x0, x1, a, y=False):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, x0), (0, x1)] if y else [(x0, 0), (x1, 0)], [skia.Color(8, 10, 12, int(255 * a)), skia.Color(8, 10, 12, 0)])); c.drawPaint(p)


def fattest(l, i):
    """The place in the i-th letter of a line with the most ink round it: there a word can open."""
    p = l.glyphs[i][0]; b = p.getBounds(); w, h = int(b.width()) + 8, int(b.height()) + 8; q = skia.Path(p); q.offset(4 - b.left(), 4 - b.top()); sf = skia.Surface(w, h); sf.getCanvas().clear(0); sf.getCanvas().drawPath(q, ink((255, 255, 255))); d = cv2.distanceTransform((sf.toarray()[..., 0] > 128).astype(np.uint8), cv2.DIST_L2, 5)
    yy, xx = np.unravel_index(d.argmax(), d.shape); return xx - 4 + b.left(), yy - 4 + b.top()


def opened(c, path, t, a, d, into_, pivot, big=26.0):
    """A word filled with a picture; from a on it opens, through one of its strokes, into the whole frame. into_(canvas) paints the picture."""
    u = smooth(a, a + d, t); k = big ** (u ** 1.25); px, py = pivot; m = skia.Matrix(); m.setTranslate(mix(0, W / 2 - px, u), mix(0, H / 2 - py, u)); m.preScale(k, k, px, py); q = skia.Path(path); q.transform(m)
    if u < 1: c.save(); c.clipPath(q, True)
    into_(c)
    if u < 1: c.restore()


# ------------------------------------------------------------------------------------------------ the opening
@scene(127 / 24, 2)
def half_past(c, t):
    """0.01  'At three thirty-five in the morning, a student in a hospital...': the time is a window on the ward, then the ward."""
    cam = Cam(near=1.0); pic = at(shot("0.01a"), t)
    if t < 2.5: ground(c, cam, ((20, 74, 74), (6, 26, 30)), [(pic, 960, 540, 1100, .5)], t)
    l = line("3.35", 720, 760, 100, True); k = 1 + .05 * t; x, y = (W - l.w) / 2, 540 + l.cap / 2; p = l.path(x, y); m = skia.Matrix(); m.setScale(k, k, 960, 540); p.transform(m)
    if t < 1.5: q = ink((0, 0, 0), .55, 30); r = skia.Path(p); r.offset(14, 26); c.drawPath(r, q)
    px, py = fattest(l, 2); opened(c, p, t, 1.28, 1.15, lambda c: full(c, pic), (960 + (x + px - 960) * k, 540 + (y + py - 540) * k))


@scene(3.75)
def no_idea(c, t):
    """0.04  'The police are at the house now, and he has no idea.': the landing becomes a card, and beside it he still sits."""
    a, b = at(shot("0.04a"), t), at(shot("0.01a"), t + 1.2); u = smooth(.55, 1.9, t); cam = Cam(x=mix(480, 1010, u) + 10 * t, y=mix(392, 560, u), near=mix(1920 / 1080, .93, u), yaw=mix(0, -2.5, u), focus=0, lens=.02)
    ground(c, cam, "night", [(a, 480, 420, 900, .55), (b, 1540, 420, 900, .6)], t)
    L, R = Card(1080, 607, (480, 392, 0), (0, mix(0, 7, u), 0)), Card(1080, 607, (1610, 392, mix(500, 0, out(1.0, 1.1, t))), (0, -7, 0)); th = spline([L.spot(.86, 1.16), L.spot(1.02, .9), (1045, 560, -60), R.spot(-.02, .9), R.spot(.14, 1.16)])
    R.put(c, cam, picture(image(b), 1080, 607), alpha=out(1.0, .5, t)); L.put(c, cam, picture(image(a), 1080, 607))
    c.save(); talk(c, t, [([("He has no idea.", 132)], [2.0, 2.16, 2.28, 2.52], 9)], W / 2, 842, .5); c.restore()


@scene(4.25)
def check_out(c, t):
    """0.06  The officer, in his own voice. One thread comes out of the recording and carries it."""
    ft = footage(BODY, 50.2, 53.3, (608, 650, 0, 418)); pic = at(ft, t - .35); v = vo("0.06", BODY, 50.2, 53.5, .35); cam = Cam(x=940 + 26 * t, y=540, near=1.0 + .018 * t, yaw=-3 + .9 * t, pitch=.6, focus=0, lens=.02)
    ground(c, cam, "night", [(pic, 520, 540, 1150, .9)], t); C = Card(912, 975, (470, 548, 0), (0, 9 - t, 0)); th = spline([(-400, 905, 60), C.spot(.5, .97), (1000, 880, -40), (1500, 868, -10), (2500, 850, 40)])
    thread(c, cam, carry(th, v, t, 78, 2300, 26, .30, 1.0, .05), floor=40); C.put(c, cam, picture(image(pic), 912, 975))
    c.save(); c.concat(cam.plane(([1, 0, 0], [0, 1, 0], [0, 0, -60]))); talk(c, t, [([("I'll be honest with you,", "r", (200, 212, 226)), ("your story", 124), ("doesn't quite", 124), ("check out.", 124, GOLD)], [.55, .95, 1.1, 1.35, 1.5, 1.72, 1.88, 2.1, 2.38, 2.66, 3.1], 9)], 1000, 268); c.restore()


_v = {}
def vo(k, *a):
    if k not in _v: _v[k] = Voice(*a)
    return _v[k]


# ------------------------------------------------------------------------------------------------ Maria
@scene(6.4, 2)
def maria(c, t):
    """1.01  Her card. The print stands whole, with its white border, and the picture only comes straight closer."""
    global _maria
    try: _maria
    except NameError: a = cv2.imread(str(ROOT / "out/archive/photos/maria_released_wmp.jpg"))[..., ::-1]; _maria = (image(a), a.shape[1] / a.shape[0])
    im, asp = _maria; ph = 800; pw = (ph - 44) * asp + 44; cam = Cam(x=960, y=540, near=.97 + .012 * t); ground(c, cam, ((196, 124, 52), (84, 44, 22)), t=t, level=.92)
    C = Card(pw, ph, (520, 540, 0)); x = 1030; th = spline([(1800, 812, 0), (1560, 786, 0), (1300, 822, 0), (1060, 800, 0), (900, 872, 30), (700, 990, 60), (300, 1010, 60), (-300, 960, 60)], 700); thread(c, cam, th, 0, smooth(1.95, 3.5, t) * .36 + out(3.5, 1.6, t) * .64, wide=6.5)
    C.put(c, cam, picture(im, pw, ph, 22), edge=(200, 192, 176), light=.0, shadow=.55)
    talk(c, t, [([("This is", "r")], [-.4, .33], 9), ], x, 262); talk(c, t, [([("Maria", 210, (255, 250, 238)), ("Saceanu", 118, (255, 250, 238))], [.57, .95], 9)], x, 352)
    # from the east to the west: the thread is the journey
    e, r_ = line("England", 62, 560), line("Romania", 62, 560); u = smooth(2.0, 3.3, t); pass
    say(c, e, x, 912, t, 2.17); say(c, r_, 1800, 912, t, 2.75, align=1.0)
    for X, tt, yy in ((1800, 1.95, 812), (1060, 3.0, 800)):
        q, k = cam.point((X, yy, 0)); s = out(tt, .4, t)
        if s > 0: c.drawCircle(float(q[0]), float(q[1]), 13 * s, ink((0, 0, 0), .35, 6)); c.drawCircle(float(q[0]), float(q[1]), 11 * s, ink(GOLD)); c.drawCircle(float(q[0]) - 2, float(q[1]) - 3, 5 * s, ink((255, 226, 160)))
    y = line("2021", 62, 560, digits=True); say(c, y, (x + e.w + 1800 - r_.w) / 2 - y.w / 2, 912, t, 3.6, (255, 214, 130))


# ------------------------------------------------------------------------------------------------ the recordings
@scene(17.2)
def attacked(c, t):
    """2.25, 2.26  The same minute from two cameras: two cards in one space, and the camera goes between them."""
    a = 40.98; near_, wide_ = at(footage(BODY, a, 57.95, (608, 650, 0, 418)), min(max(t, .42), 13.6)), at(footage(BODY, a, 57.95, (542, 340, 0, 2)), max(t, .42)); v = vo("2.25", BODY, a, 57.95)
    k = keys(t, (0, (960, 540, 1.0, -4)), (5.6, (1000, 540, 1.05, -1)), (6.9, (1010, 500, 1.02, 3)), (11.0, (980, 540, 1.04, 4)), (13.4, (960, 540, 1.04, 1)), (17.2, (1000, 540, 1.09, 3))); cam = Cam(k[0], k[1], 0, k[2], k[3], .8, focus=0, lens=.0)
    ground(c, cam, "night", [(near_, 430, 560, 1100, .85), (wide_, 1420, 300, 900, .5)], t); A, B = Card(800, 855, (430, 560, 0), (0, 9, 0)), Card(860, 540, (1400, 300, 60), (0, -8, 0))
    g = smooth(13.3, 14.4, t); A2, B2 = Card(800, 855, (mix(430, 330, g), 560, mix(0, 190, g)), (0, 9, 0)), Card(860, 540, (mix(1400, 1180, g), mix(300, 350, g), mix(60, -240, g)), (0, mix(-8, -3, g), 0))
    th = spline([(-400, 960, 60), A.spot(.6, .98), (1000, 930, -30), (1500, 920, -10), (2500, 900, 40)]); thread(c, cam, carry(th, v, t, 48, 2300, 26, .30, 1, .05), floor=40, col=turned(t, (8.25, 8.85), (15.98, 17.2)))
    A2.put(c, cam, picture(image(near_), 800, 855, dim=.35 * g)); B2.put(c, cam, picture(image(wide_), 860, 540, dim=.42 * (1 - g) * smooth(8.6, 9.4, t)))
    p = [([("What's gone on?", 104)], [.45, .66, .84], 1.72), ([("Have you been", "r"), ("attacked?", 120)], [1.8, 1.9, 2.05, 2.24], 2.74), ([("Have you been somewhere", "r"), ("to meet someone", "r"), ("and something's gone on", "r"), ("and then you've ended up injured?", "r")], [2.8, 2.9, 3.0, 3.16, 3.7, 4.0, 4.25, 4.5, 4.75, 5.1, 5.38, 5.5, 5.95, 6.1, 6.3, 6.5, 6.8], 7.9),
         ([("No.", 150, COLD)], [8.32], 8.84), ([("Because I'll be honest with you,", "r"), ("your story doesn't", 92), ("quite check out.", 92, GOLD)], [8.95, 9.5, 10.0, 10.1, 10.34, 10.52, 10.7, 10.88, 11.1, 11.4, 11.68, 12.1], 13.7)]
    talk(c, t, p, 960, 622); talk(c, t, [([("So where did it actually happen?", "r")], [14.35, 14.6, 14.78, 14.95, 15.1, 15.45], 9e9), ([("I said I don't know.", 104, COLD)], [16.05, 16.2, 16.32, 16.45, 16.7], 9e9)][:1], 960, 742)
    if t > 15.9: talk(c, t, [([("I said I don't know.", 104, COLD)], [16.05, 16.2, 16.32, 16.45, 16.7], 9e9)], 960, 812)


def monitor(c, cam, C, pic, t, desk=905):
    """A plain screen on a desk in a dark room: a frame of black glass, the recording on it, its light on the desk in front of it."""
    b = 26; w, h = C.w, C.h
    def go(c):
        c.drawRect(skia.Rect(0, 0, w, h), ink((13, 15, 17))); c.drawRect(skia.Rect(2, 2, w - 2, h - 2), ink((27, 31, 34))); c.drawRect(skia.Rect(7, 7, w - 7, h - 7), ink((9, 10, 12)))
        r = skia.Rect(b, b, w - b, h - b - 14); c.save(); c.clipRect(r); k = max(r.width() / pic.shape[1], r.height() / pic.shape[0]); iw, ih = pic.shape[1] * k, pic.shape[0] * k; c.drawImageRect(image(pic), skia.Rect.MakeXYWH(r.centerX() - iw / 2, r.top(), iw, ih), SAMPLE); c.restore()
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(w * .15, 0), (w * .75, h * .8)], [skia.Color(255, 255, 255, 26), skia.Color(255, 255, 255, 5), skia.Color(255, 255, 255, 0)], [0, .42, .43])); c.drawRect(r, p)
    return go


@scene(18.7)
def no_comment(c, t):
    """4.03  The interview, on a screen in a dark room; his two words land twice in the same place."""
    pic = at(footage(NEWS, 0, 18.6, (608, 640, 0, 0)), t); v = vo("4.03", NEWS, 0, 18.6); cam = Cam(x=945 + 3 * t, y=520, near=.93 + .0085 * t, yaw=4 - .32 * t, pitch=-.6, focus=0, lens=.012)
    ground(c, cam, ((30, 66, 76), (9, 24, 32)), [(pic, 540, 460, 1250, .75)], t); dy = 930
    c.save(); c.concat(cam.plane(([1, 0, 0], [0, 0, -1], [0, dy, 0]))); c.drawRect(skia.Rect(-3000, -460, 5000, 1100), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -460), (0, 700)], [skia.Color(30, 42, 44), skia.Color(12, 18, 21)]))); c.restore()
    C = Card(840, 890, (520, 462, 0), (0, 0, 0)); go = monitor(c, cam, C, pic, t)
    M = C.M(); m2 = ([1, 0, 0], [0, -1, 0], [C.pos[0] - 420, 2 * dy - (C.pos[1] - 445), 0]); c.save(); c.concat(cam.plane(m2)); q = skia.Paint(Alphaf=.5); q.setImageFilter(skia.ImageFilters.Blur(13, 24)); c.saveLayer(None, q); go(c); c.restore(); c.restore()
    th = spline([(500, 800, 30), (1100, 806, -30), (1500, 800, -20), (2500, 790, 20)]); thread(c, cam, carry(th, v, t, 64, 2300, 26, .2, 1, .08), 0, 1, shadow=.3, col=turned(t, (9.75, 11.0), (14.85, 16.2)))
    c.drawRect(skia.Rect(0, 0, 0, 0), skia.Paint()); neck = Card(150, 60, (520, 916, 14)); neck.put(c, cam, lambda c: c.drawRect(skia.Rect(0, 0, 150, 60), ink((20, 23, 25))), shadow=0, light=.05); C.put(c, cam, go, shadow=.35, light=0, edge=(8, 9, 10))
    x = 1040; Q = [([("The scene, we believe,", "r"), ("has similarities to", "r"), ("the programme Dexter.", "r")], [.2, .5, 1.4, 2.7, 3.9, 4.45, 5.05, 5.6, 5.75, 6.15], 7.0), ([("Are you familiar", "r"), ("with that show?", "r")], [7.2, 7.36, 7.55, 7.9, 8.38, 8.66], 9.5), ([("No", 200, COLD), ("comment.", 150, COLD)], [9.82, 10.02], 11.6),
                   ([("What, is that funny?", "r")], [11.85, 12.02, 12.12, 12.35], 14.5), ([("No", 200, COLD), ("comment.", 150, COLD)], [14.92, 15.15], 16.5), ([("It's not funny?", "r")], [16.85, 17.05, 17.4], 99)]
    talk(c, t, Q, x, 420)


@scene(3.4, 2)
def stand_up(c, t):
    """4.10  'Stand up, Mr Day.' The court, as wide as it was filmed."""
    pic = at(footage(COURT, 10.9, 14.1, (920, 518, 160, 57)), t); cam = Cam(near=1.10 + .02 * t, yaw=-1.5 + .5 * t, x=985); ground(c, cam, "record", [(pic, 960, 540, 1400, .8)], t); C = Card(1700, 957, (960, 540, 0)); C.put(c, cam, picture(image(pic), 1700, 957)); shade(c, 1080, 560, .78, True)
    v = vo("4.10s", COURT, 10.9, 14.1); th = spline([(-200, 960, -60), (700, 958, -60), (1300, 958, -60), (2200, 950, -60)]); thread(c, cam, carry(th, v, t, 60, 2600, 26, 0, 1, .05)); talk(c, t, [([("Stand up, Mr Day.", 128)], [.62, 1.02, 1.34, 1.68], 9)], 960, 742, .5)


def rolling(c, n, x, y, size, t, a, d, col, wght=780):
    """A number that counts up to n and comes to rest: each place of it turns like a wheel."""
    u = out(a, d, t); val = n * u; g = [line(str(i), size, wght, 100, True) for i in range(10)]; cw = max(l.w for l in g) * 1.02; digits = len(str(n)); cap = g[0].cap
    for p in range(digits):
        ten = 10 ** (digits - 1 - p); v = val / ten; f = v - math.floor(v); lower = (val % ten) / ten if ten > 1 else 0; f = clamp((lower - .9) * 10) if ten > 1 else f; d_ = int(v) % 10
        c.save(); c.clipRect(skia.Rect(x + p * cw - 8, y - cap * 1.12, x + (p + 1) * cw + 8, y + cap * .12), True)
        for o_, dg in ((-f, d_), (1 - f, (d_ + 1) % 10)):
            l = g[dg]; q = l.path(x + p * cw + (cw - l.w) / 2, y + o_ * cap * 1.25); c.drawPath(q, ink((0, 0, 0), .45 * min(1, u * 6), size * .05)); c.drawPath(q, ink(col, min(1, u * 6)))
        c.restore()
    return digits * cw


@scene(9.45)
def life(c, t):
    """4.10  The sentence, by the judge himself. 'Life' is big enough to hold him; then the years count up beside him."""
    pic = at(footage(COURT, 104.6, 114.0, (920, 518, 160, 57)), t); v = vo("4.10", COURT, 104.6, 114.0); u = smooth(3.5, 4.7, t); cam = Cam(x=mix(960, 1000, u) + 4 * t, y=540, near=mix(1.06, 1.0, u) + .008 * t, yaw=mix(0, -3, u) + .2 * t, focus=0, lens=.015)
    ground(c, cam, "record", [(pic, mix(960, 520, u), 500, 1300, .8)], t); C = Card(1560, 878, (mix(960, 500, u), mix(540, 470, u), mix(0, 160, u)), (0, 9 * u, 0), mix(1.12, .70, u)); C.put(c, cam, picture(image(pic), 1560, 878, dim=.55 * smooth(2.3, 2.75, t) * (1 - smooth(3.5, 4.0, t))))
    if t < 3.8: shade(c, 1080, 560, .72 * (1 - smooth(2.2, 2.8, t)), True)
    talk(c, t, [([("The sentence I pass", "r"), ("is one of custody", "r")], [.05, .35, .68, 1.0, 1.44, 2.0, 2.2, 2.42], 2.5)], 960, 830, .5)
    l = line("for life,", 380, 780); y = 880
    if 2.6 < t < 4.6: say(c, l, 960, y, t, [2.62, 2.84], PAPER, .5, gone=3.5)
    th = spline([(-200, 965, -30), (600, 962, -40), (1300, 960, -40), (2300, 950, -30)]); thread(c, cam, carry(th, v, t, 62, 2600, 26, 0, 1, .05))
    talk(c, t, [([("and I set the minimum term at", "r")], [3.62, 4.4, 4.52, 4.66, 4.92, 5.2, 5.6], 99)], 1090, 262)
    if t > 5.9: c.save(); w = rolling(c, 25, 1090, 560, 330, t, 5.98, .95, PAPER); say(c, line("years", 104, 700), 1090 + w + 26, 560, t, 6.66); c.restore()
    if t > 7.0: w = rolling(c, 8, 1090, 790, 220, t, 7.5, .5, PAPER); say(c, line("months", 104, 700), 1090 + w + 22, 790, t, 7.98)


@scene(1.5, 2)
def take_down(c, t):
    pic = at(footage(COURT, 178.45, 179.78, (920, 518, 160, 57)), t); cam = Cam(near=1.14 + .03 * t, yaw=1.2, x=985); ground(c, cam, "record", [(pic, 960, 540, 1400, .8)], t); Card(1700, 957, (960, 540, 0)).put(c, cam, picture(image(pic), 1700, 957)); shade(c, 1080, 560, .78, True)
    talk(c, t, [([("Take him down.", 128)], [.1, .42, .58], 9)], 960, 742, .5); v = vo("4.10t", COURT, 178.45, 179.78); thread(c, cam, carry(spline([(-200, 960, -60), (700, 958, -60), (1300, 958, -60), (2200, 950, -60)]), v, t, 60, 2600, 26, 0, 1, .05))


import more  # noqa: E402,F401  (the scenes laid over finished shots, and the rest of the recordings)

if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "still":
        for n, t, f in zip(a[::3], a[1::3], a[2::3]): F.still(film(S[n][1], S[n][2])(float(t)), f)
    else:
        for n in a: F.clip(film(S[n][1], S[n][2]), S[n][0], ROOT / f"out/story/{n}.mp4", (W, H))
