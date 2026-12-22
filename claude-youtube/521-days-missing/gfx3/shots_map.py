"""The map shots. 03-03: down out of the cloud onto Oregon, to a small town on its eastern edge. 03-04: Oregon to Utah over
the real country between them, no road and no route drawn. 06-11: the tip, an area and not a place."""
import numpy as np
from gl import FPS, Camera, SIGNAL, Track, cl, io, mixf, out, ss
from terrain import Land, face, place, tracked
import skia

HUNT = place("huntington"); UT = np.array([252.0, -455.0]); OR = np.array([-470.0, 62.0])


def standard(im, cam, p, text, a, b, rise=.17):
    """A town's name on a thin upright of light, standing where the town is."""
    h, w = im.shape[:2]; k = h / 1080; q, z = cam.ndc(p, w / h); x, y = float((q[0] * .5 + .5) * w), float((.5 - q[1] * .5) * h)
    top = y - rise * h * a; rgba = np.dstack([im, np.full((h, w), 255, np.uint8)]).copy(); srf = skia.Surface(rgba, colorType=skia.kRGBA_8888_ColorType)
    with srf as c:
        ln = skia.Paint(AntiAlias=True, StrokeWidth=2.2 * k, Style=skia.Paint.kStroke_Style, Color=skia.Color(255, 250, 238, 235)); c.drawLine(x, y, x, top, ln)
        gl = skia.Paint(AntiAlias=True, Color=skia.Color(255, 244, 225, int(255 * a)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7 * k)); c.drawCircle(x, y, 9 * k, gl)
        c.drawCircle(x, y, 4.6 * k, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, int(255 * a))))
        if b > 0:
            f = face(66 * k, 680, 106); tr = 6 * k; W = sum(f.getWidths(f.textToGlyphs(text))) + tr * (len(text) - 1); tx = x - W / 2 + (1 - b) * 26 * k; ty = top - 20 * k
            sh = skia.Paint(AntiAlias=True, Color=skia.Color(18, 10, 24, int(150 * b)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12 * k)); tracked(c, text, tx, ty + 2 * k, f, sh, tr)
            tracked(c, text, tx, ty, f, skia.Paint(AntiAlias=True, Color=skia.Color(255, 251, 243, int(255 * min(1, b * 1.6)))), tr)
    return rgba[..., :3]


def make(shot, g, dur):
    if shot == "v2-01-01": return make_open(shot, g, dur)
    L = Land(g)

    def broad(t, sub):
        at = Track((0, (-330., 40., 0)), (1.3, (-330., 60., 0)), (2.9, (*HUNT, 1.5)), (dur, (HUNT[0] + 1, HUNT[1] + 1.5, 2.2)))
        logd = Track((0, np.log(1500.)), (1.2, np.log(930.)), (2.9, np.log(128.)), (dur, np.log(74.)))
        head = Track((0, -26.), (1.3, -10.), (2.9, 20.), (dur, 50.)); pitch = Track((0, 74.), (1.2, 62.), (2.9, 40.), (dur, 33.)); roll = Track((0, -7.), (1.4, 5.), (2.9, 1.), (dur, 0.))
        def view(t):
            d = float(np.exp(logd(t))); return Camera(at(t), d, head(t), pitch(t), 38, roll(t)), d, mixf(3.2, 15., cl((d - 90) / 900) ** .8)
        def draw(fbo, t, j):
            cam, d, rel = view(t)
            L.draw(fbo, cam, t, j, rel, A=(1.0 * ss(.15, .5, t) * (1 - .92 * ss(1.9, 2.7, t)), io((t - .15) / 1.25, 2), 14 * out((t - .55) / .9) * (1 - ss(1.75, 2.6, t)), .16 * ss(.8, 1.4, t) * (1 - ss(1.8, 2.5, t))),
                   words=[dict(n=0, at=OR + (0, -10), half=205, turn=2, a=ss(.7, .95, t) * (1 - ss(1.95, 2.45, t)), **{"in": io((t - .7) / .6, 2)})],
                   pin=(HUNT, 1.3 * ss(2.3, 2.8, t), max(.35, d * .008)), haze=mixf(.0024, .0011, cl((d - 80) / 700) ** .6), cloud=ss(140, 330, d), zc=(26., 66.), exposure=.60,
                   hole=(-400., 60., 330., 0.), space=ss(300, 900, d))
        def pinned(t):
            a = out((t - 2.75) / .45); cam, d, rel = view(t); h = L.height(HUNT) * rel
            return (lambda im: standard(im, cam, (*HUNT, h), "HUNTINGTON", a, out((t - 2.9) / .5))) if a > 0 else None
        return dict(hdr=g.frame(draw, t, sub, .38), over=pinned(t), finish=dict(glow=.09))
    def drove(t, sub):
        """Prosecutors say he drove from Oregon to Utah. A light leaves Oregon and Utah answers it. No road is drawn."""
        at = Track((0, (-150., 5., 0)), (1.9, (40., -120., 0)), (3.5, (215., -360., 0)), (dur, (232., -402., 0)))
        logd = Track((0, np.log(330.)), (1.9, np.log(560.)), (3.5, np.log(960.)), (dur, np.log(1090.)))
        head = Track((0, -66.), (1.9, -46.), (3.5, -20.), (dur, -13.)); pitch = Track((0, 24.), (1.9, 33.), (3.5, 45.), (dur, 47.)); roll = Track((0, 6.), (1.9, -3.), (3.5, 0.), (dur, 0.))
        a, b, c = HUNT, np.array([-20., -20.]), np.array([120., -205.]); u = np.linspace(0, 1, 17)[:, None]; path = (1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * c
        def draw(fbo, t, j):
            d = float(np.exp(logd(t))); cam = Camera(at(t), d, head(t), pitch(t), 40, roll(t)); rel = mixf(5., 15., cl((d - 250) / 700)); hd = io((t - .25) / 2.35, 1.7); hit = ss(2.45, 2.75, t)
            L.draw(fbo, cam, t, j, rel, A=(.9 * (1 - .65 * ss(1.6, 3., t)), 1, 9 * (1 - ss(.3, 2.2, t)), .10 * (1 - ss(.5, 2.4, t))), B=(1.05 * hit, io((t - 2.5) / 1.3, 2), 34 * io((t - 2.7) / 1.3, 2.4), .20 * ss(2.8, 3.6, t)),
                   words=[dict(n=1, at=UT + (0, 6), half=150, turn=-4, a=ss(3.1, 3.35, t), **{"in": io((t - 3.05) / .6, 2)})],
                   trace=path, trace_k=(hd, max(1.0, d * .0024), 1.0 * (1 - ss(2.7, 3.6, t))), haze=.0011, cloud=.9 * ss(300, 520, d), zc=(26., 66.), exposure=.60, hole=(*(at(t)[:2] + (30, 10)), 300. + d * .12, 0), space=ss(500, 1000, d))
        return dict(hdr=g.frame(draw, t, sub, .38), finish=dict(glow=.09))

    def tip(t, sub):
        """The tip: a wide area of eastern Oregon, closing in, never a point."""
        zc = np.array([-262., 66.])
        at = Track((0, (-150., -40., 0)), (1.5, (zc[0] + 12, zc[1] - 12, 0)), (dur, (*zc, 0))); logd = Track((0, np.log(1250.)), (1.5, np.log(520.)), (dur, np.log(395.)))
        head = Track((0, 34.), (1.5, 8.), (dur, -4.)); pitch = Track((0, 66.), (1.5, 50.), (dur, 44.)); roll = Track((0, 9.), (1.5, -2.), (dur, 0.))
        def draw(fbo, t, j):
            d = float(np.exp(logd(t))); cam = Camera(at(t), d, head(t), pitch(t), 38, roll(t)); rel = mixf(6., 15., cl((d - 300) / 900)); u = out((t - .25) / 1.7, 2.4); beat = .5 + .5 * np.cos(max(0, t - 1.5) * 4.6)
            L.draw(fbo, cam, t, j, rel, A=(.75 * ss(.05, .3, t), 1, 0, .05), colA=(.20, .55, 1.0), words=[dict(n=0, at=OR + (-30, -40), half=190, turn=2, a=.9 * ss(.1, .4, t) * (1 - ss(1.2, 1.7, t)))],
                   pin=(zc, 0, 1), ring=(mixf(520., 88., u), mixf(26., 4.2, u), .75 * ss(.15, .5, t), .42 * ss(1.0, 1.9, t) * (.75 + .25 * beat)), haze=.0010, cloud=.85 * ss(420, 800, d), zc=(26., 66.), exposure=.80,
                   hole=(*zc, 330., 0), space=ss(300, 900, d), night=1.0)
        return dict(hdr=g.frame(draw, t, sub, .38), finish=dict(glow=.13))
    return {"v2-03-03": broad, "v2-03-04": drove, "v2-06-11": tip}[shot]


def make_open(shot, g, dur):
    """v2-01-01, "A Utah teenager was missing for 521 days": the days go by over Utah. Sun, dusk, town lights, leaf, snow and
    spring pass over real mountains while the count climbs, and it stops on a summer-gold evening in the second year."""
    L = Land(g, words=[("1", 760, 112, .02), ("DAYS", 640, 118, .30)])
    LAND, C0 = 3.12, np.array([150., -330.])                             # the count stops as "days" is spoken
    def day(t): u = cl((t - .30) / (LAND - .30)); return 1 + 520 * (u ** 1.35 * (1 - u) + (1 - (1 - u) ** 2.6) * u)
    # year phase from 29 May 2025: spring green, gold, leaf, snow, spring, gold, leaf
    S = Track((0, (0., .75, 0.)), (70, (0., .25, 0.)), (125, (0., 0., .75)), (175, (.45, 0., .5)), (235, (.98, 0., 0.)), (290, (.80, 0., 0.)), (330, (.25, .7, 0.)), (365, (0., .85, 0.)), (440, (0., .2, .05)), (521, (.06, 0., .62)))
    at = Track((0, (175., -250., 0)), (1.5, (170., -320., 0)), (LAND, (160., -400., 0)), (dur, (158., -412., 0)))
    logd = Track((0, np.log(300.)), (1.5, np.log(520.)), (LAND, np.log(800.)), (dur, np.log(850.)))
    head = Track((0, -58.), (1.5, -36.), (LAND, -11.), (dur, -5.)); pitch = Track((0, 17.), (1.5, 27.), (LAND, 44.), (dur, 47.)); roll = Track((0, 5.), (1.5, -3.), (LAND, 0.), (dur, 0.))
    SW = 7.0                                                                # how many times the light crosses the land
    def draw(fbo, t, j):
        d = float(np.exp(logd(t))); cam = Camera(at(t), d, head(t), pitch(t), 40, roll(t)); rel = mixf(5.5, 13., cl((d - 250) / 650)); D = day(round(t * FPS) / FPS); u = (day(t) - 1) / 520
        ph = u * SW + .06; el = np.sin(2 * np.pi * (ph + .10)); settle = ss(LAND - .55, LAND + .15, t); el = mixf(el, .30, settle)
        az = np.radians(mixf(95 + 170 * ((ph + .10) % .5) * 2, 248., settle)); e = np.radians(mixf(9, 38, max(0, el))); sun = np.array([np.sin(az) * np.cos(e), np.cos(az) * np.cos(e), np.sin(e)])
        nt = 1 - ss(-.28, .30, el); sn = S(D); L.say(0, str(int(round(D)))); hit = ss(4.0, 4.1, t); bump = np.exp(-max(0, t - LAND) * 7) * (t >= LAND)
        L.draw(fbo, cam, t * mixf(26, 1, settle), j, rel, season=(*sn, 0), sun=sun, sh_k=.85 * settle, night=.80 * nt, lamps=1.25 * nt ** 1.5 + .35 * settle, haze=.0011, cloud=.8 * ss(330, 620, d), zc=(26., 66.), exposure=.60 + .22 * nt,
               B=(1.15 * ss(LAND - .1, LAND + .5, t), io((t - LAND + .1) / 1.1, 2), 12 * io((t - LAND) / 1.2, 2), 0), colB=(1.0, .50, .62), hole=(150., -330., 330., 0.), space=ss(420, 900, d),
               words=[dict(n=0, at=C0 + (62, 0), half=mixf(100, 205, ss(.2, LAND, t)) * (.62 if D < 99.5 and D >= 9.5 else .34 if D < 9.5 else 1) * (1 + .05 * bump), turn=-3, a=ss(.25, .45, t)),
                      dict(n=1, at=C0 + (66, -150), half=140, turn=-3, a=hit, **{"in": io((t - 4.0) / .4, 2)})])
    return lambda t, sub: dict(hdr=g.frame(draw, t, sub, .38), finish=dict(glow=.10))
