"""Worked example: a 17-second teaser for *Your Mum Discovers WhatsApp*, made with Cinetic from what the episode already has.

Read it for how the calls fit together; never reuse its moves, order or palette for another film. What it shows:
  A  0.0 s  a moving shot inside a word, opening to the full frame          footage.clip / fill, lettering.shape
  B  2.8 s  words on a curve, shaken by the voice that speaks them          graphic.TypeOnPath, rhythm.pressure
  C  5.3 s  a ball that lands on each word as it is said and becomes an "o" cines.Voice, graphic.Morph
  D  7.7 s  through the hole in that "o" into the next shot, with a super   lettering opening / cover
  E 11.1 s  a colour that breaks in dots around the type, then a rewrite    fx.Halftone, graphic.Rewrite, graphic.Wipe
  F 15.3 s  the "o" of "you" opens on the last picture and the title

    cd claude-youtube/your-mum-discovers-whatsapp && node tools/export.js out/teaser_take.mp4 --from 0 --to 16 --crf 12 --no-audio && cd -
    C=.claude/skills/cines-engine/scripts/cinetic/cinetic
    $C run .claude/skills/cines-engine/assets/cinetic/teaser.py sheet  out/teaser.jpg
    $C run .claude/skills/cines-engine/assets/cinetic/teaser.py movie  out/teaser.mp4
"""
import contextlib, math, sys
from pathlib import Path

import cines
import rhythm
from cines import ft, fx, g, kt, lt, motion, np, sk, st

ROOT = Path(__file__).resolve().parents[5]
EP = ROOT / "claude-youtube/your-mum-discovers-whatsapp"
VOICE, TAKE = EP / "audio/vo/voice.flac", EP / "out/teaser_take.mp4"
FPS, SECONDS, SCREEN = 60, 17.6, (0, 0, 1920, 1080)
NUNITO = Path(__file__).resolve().parents[1] / "fonts/nunito"  # the channel's typeface
FACE, HEAVY = str(NUNITO / "Nunito-ExtraBold.ttf"), str(NUNITO / "Nunito-Black.ttf")
CREAM, INK, TEAL, ORANGE, RED = 0xFFFFF4DF, 0xFF201B22, 0xFF1F6F78, 0xFFFFB14A, 0xFFD8433F


def paint(color):
    return sk.Paint(AntiAlias=True, Color=color)


def moved(path, dx=0., dy=0.):
    out = sk.Path(path); out.offset(dx, dy); return out


def circle(x, y, r):
    return sk.Path().addCircle(x, y, r)


def title(text, size, y=540):
    """One centered line. kinetic.title would do for a medium sans; it refuses a weight like this one, cines.stack does not."""
    return cines.stack(FACE, [text], size=size, center=(960, y))[0]


def center(path):
    b = path.computeTightBounds(); return b.centerX(), b.centerY()


# ---- every time comes from the voice -------------------------------------------------------------------------------------------

voice = cines.Voice(EP / "audio/vo/words.json", fps=FPS, audio=VOICE)
A1 = voice.on(["Your mum", "has", "just", "discovered", "WhatsApp."])
B0 = ["Your", "phone", "will", "never", "be", "the", "same", "again."]
B1 = voice.on(B0)
C0 = ["Stay", "with", "me", "for", "four", "minutes."]
C1 = voice.on(C0)
D0 = ["Five", "messages", "every", "mum", "sends"]
D1 = voice.on(D0)
E1 = voice.on(["the one that", "stops", "your", "heart,"])
E2, E3, E4 = voice.on(["and the one", "at the end", "that gets you."], after=E1[-1])
OPEN, PHONE, BALL = A1[4] + 20, B1[0] - 16, B1[7] + 26           # Mum fills the frame; the phone shot; the window becomes a ball
DIVE, CUT_E = voice.on(["You will"])[0] - 4, E1[0]
OUT = voice.on(["you."], after=E4)[0] + 42

# ---- type, shaped once ---------------------------------------------------------------------------------------------------------

mum = lt.shape(HEAVY, "mum", tracking=-.035).place(610, 960, 500, align=.5, center_ink=True)
your = title("Your", 104, 200)
disc = kt.Phrase(title("has just discovered WhatsApp.", 92, 902), ["has", "just", "discovered", "WhatsApp."])

RING = (960, 935)
ring_line = lt.shape(FACE, " ".join(B0)).place(92, 960, 540, align=.5)  # longer than a straight line may be: it rides a curve
ringing = g.TypeOnPath(ring_line, groups=B0)
load = rhythm.pressure(rhythm.decode(str(VOICE), rate=48000, stereo=True)[:48000 * 8], (120, 3000), floor_db=-46, top_db=-22)
theta = np.linspace(-math.pi * .98, -math.pi * .02, 361)

four_line = title(" ".join(C0), 112)
four = kt.Phrase(four_line, C0)
o = four_line.select("o", 1)
outer, inner = sorted(g.outlines(o.path, resolve=True), key=lambda p: -p.computeTightBounds().width())
OX, OY = center(outer)
R = outer.computeTightBounds().width() / 2
becomes_o = g.Morph(circle(OX, OY, R), outer, "extrema")
hole = o.opening()
FULL = hole.cover(1920 + 16, 1080 + 16)

stops = title("the one that stops your heart", 100)
gets = title("the one at the end that gets you", 100)
parts = kt.Phrase(stops, ["the one that", "stops", "your", "heart"])
rewrite = g.Rewrite(stops, gets, keep=["the one", "that"])
heart = stops.select("heart").anchor()
# Mum's face sits across the thin gap between the m and the u, so both eyes land on solid letter; a counter would hide them.
gap = mum.select("u").path.computeTightBounds().left() - 8
BOX_A = (gap - .455 * 2150, 470 - .265 * 1209, gap + .545 * 2150, 470 + .735 * 1209)
yy, xx = np.indices((1080, 1920), dtype=np.float32)
flood = fx.Halftone(np.hypot(xx - heart[0], (yy - heart[1]) * 1.15) + 60 * np.clip(np.hypot(xx - heart[0], yy - heart[1]) / 700, 0, 1) * np.sin(np.arctan2(yy - heart[1], xx - heart[0]) * 5),
                    cell=16, spread=.2)
read = np.clip((.105 - np.abs(yy / 1080 - .5)) / .03, 0, 1)
calm = g.Wipe((1920, 1080), (240 * np.linspace(0, 1, 41) ** 1.6).tolist(), reverse=True, bleed=60)

you = gets.select("o", 1)  # the second o: "you"
YX, YY = center(max(g.outlines(you.path, resolve=True), key=lambda p: p.computeTightBounds().width()))
YR = you.path.computeTightBounds().width() / 2
name = title("Your Mum Discovers WhatsApp", 96, 826)
show = title("Beyond the Ordinary", 50, 937)


def ring(t, r):
    """The ringing curve: the voice's own level makes it shake, and it settles when the sentence ends."""
    k = 15 * float(load.at(t)) * (1 - st.travel(t * FPS, B1[7] + 6, B1[7] + 24))
    rr = r + k * np.sin(13 * theta) * math.sin(2 * math.pi * 10.5 * t)
    return motion.Polyline(np.column_stack((RING[0] + rr * np.cos(theta), RING[1] + rr * np.sin(theta))))


def hop(f):
    """Center of the ball: one arc per word, touching each word on the frame it is said."""
    spots = [(p.anchor()[0], four_line.baseline - 84 - R) for p in four.parts[:4]] + [(OX, OY)]
    if f <= C1[0]:
        u = st.travel(f, BALL, C1[0])
        return st.arc(u, (RING[0], RING[1]), (420, 250), spots[0])
    i = min(3, int(np.searchsorted(C1[:5], f, side="right")) - 1)
    u = min(1., (f - C1[i]) / (C1[i + 1] - C1[i]))
    (x0, y0), (x1, y1) = spots[i], spots[i + 1]
    rise = (70, 70, 80, 150)[i]
    return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - rise * 4 * u * (1 - u)


# ---- the shots -----------------------------------------------------------------------------------------------------------------

def shot_a(c, f, t, src):
    c.clear(INK)  # the take is pale, so the word needs a dark ground to keep its edges
    rise = 90 * (1 - st.arrive(f, -9, A1[0] + 16))
    c.drawPath(your.path, paint(CREAM))
    for word in disc.read(f, A1[1:], half=2.1, offset=(0, 14), balance=True, lead=3, move=15):
        word.draw(c, CREAM, blur=3)
    window = moved(mum.path, 0, rise)
    p = st.phase(f, OPEN, OPEN + 24)
    if p > 0:
        window = sk.Op(window, circle(960, 500, 1160 * p * p * (3 - 2 * p)), sk.PathOp.kUnion_PathOp)
    # Mum's face and her phone sit inside the letters; the crop slides home as they open.
    q = st.travel(f, OPEN - 6, OPEN + 24)
    box = tuple(st.mix(a, b, q) for a, b in zip(BOX_A, SCREEN))
    ft.fill(c, src.at(t), window, box=box)


def shot_b(c, f, t, src):
    c.clear(TEAL)
    shut = st.travel(f, PHONE, PHONE + 22)
    small = st.travel(f, BALL, C1[0], power=2.6)
    r = st.zoom(1180, 505, shut) if small <= 0 else st.zoom(505, R, small)
    x, y = (st.mix(960, RING[0], shut), st.mix(540, RING[1], shut)) if small <= 0 else hop(f)
    port = (x - r, y - r, x + r, min(1080, y + r))  # frame the part of the circle that is on screen
    box = tuple(st.mix(a, b, shut) for a, b in zip(SCREEN, port))
    ft.fill(c, src.at(min(5.6, 3.42 + (f - PHONE) / FPS)), circle(x, y, r), box=box, focus=(.5, .76), pin=(.5, .76 - .14 * shut), zoom=1 + .22 * shut)
    if small > .55:
        c.drawPath(circle(x, y, r), sk.Paint(AntiAlias=True, Color=ORANGE, Alphaf=min(1., (small - .55) / .35)))
    if f < BALL + 16:
        gone = st.travel(f, BALL - 6, BALL + 14)
        for (ink, path), on in zip(ringing.pieces(ring(t, 690 + 420 * gone)), B1):
            if f >= on:
                x0, y0 = center(path)
                left = kt._remaining(f - on, 2.2)
                n = math.hypot(x0 - RING[0], y0 - RING[1])
                c.drawPath(moved(path, -34 * left * (x0 - RING[0]) / n, -34 * left * (y0 - RING[1]) / n),
                           paint(ORANGE if ink.text == "never" else CREAM))


def shot_c(c, f, t, src):
    if f < C1[0]:
        shot_b(c, f, t, src)
    else:
        c.clear(TEAL)
    landed = f - C1[4]
    zoom = st.zoom(1, FULL, st.travel(f, DIVE, DIVE + 26, power=2.8))
    hx, hy = hole.center
    c.save()
    if zoom > 1:
        c.translate(hx, hy); c.scale(zoom, zoom); c.translate(-hx, -hy)
    for i, (word, on) in enumerate(zip(four.parts, C1)):
        if f < on:
            continue
        age = f - on
        dip = 15 * math.exp(-age / 5) * math.cos(age * .55) if i < 5 else 0
        path = word.path
        if i == 4:  # "four" arrives around the ball that is its o
            path = sk.Op(path, sk.Path().addRect(o.path.computeTightBounds()), sk.PathOp.kDifference_PathOp)
        c.drawPath(moved(path, 0, dip), paint(CREAM))
        if i == 4:
            body = sk.Path(moved(becomes_o.at(st.arrive(age, 0, 9)), 0, dip))
            open_ = st.arrive(age, 1, 13)
            if open_ > 0:
                m = sk.Matrix(); m.setScale(open_, open_, OX, OY)
                counter = sk.Path(); inner.transform(m, counter)
                body = sk.Op(body, moved(counter, 0, dip), sk.PathOp.kDifference_PathOp)
            c.drawPath(body, paint(ORANGE))
    if zoom > 1:  # the next shot is already behind the letter, held until the episode's own wipe (7.8 to 8.0 s) is over
        c.save(); c.clipPath(inner, doAntiAlias=True)
        c.translate(hx, hy); c.scale(1 / zoom, 1 / zoom); c.translate(-hx, -hy)
        ft.fill(c, src.at(max(t, 8.02)), sk.Path().addRect(sk.Rect.MakeLTRB(*SCREEN)), box=SCREEN)
        c.restore()
    c.restore()
    if 0 <= f - C1[0] and landed < 0:
        c.drawPath(circle(*hop(f), R), paint(ORANGE))


def shot_d(c, f, t, src):
    ft.fill(c, src.at(t), sk.Path().addRect(sk.Rect.MakeLTRB(*SCREEN)), box=SCREEN)
    # The studio's super: one chip, 48 px at least, clear of the action.
    if f >= D1[0]:
        l, a, _, b = chip.run.ink
        ends = [p.path.computeTightBounds().right() for p in chip.parts]
        r = ends[0] + sum((e1 - e0) * st.arrive(f, on - 3, on + 11) for e0, e1, on in zip(ends, ends[1:], D1[1:]))
        up = 1 - st.arrive(f, D1[0], D1[0] + 14)
        c.save(); c.translate(960 - (l + r) / 2, 40 * up)  # the chip grows with the sentence and stays centered
        c.drawRoundRect(sk.Rect.MakeLTRB(l - 36, a - 24, r + 36, b + 22), 18, 18, sk.Paint(AntiAlias=True, Color=INK, Alphaf=.86 * (1 - up)))
        for word in chip.read(f, D1, half=1.8):
            word.draw(c, CREAM)
        c.restore()


chip = kt.Phrase(title(" ".join(D0), 56, 940), D0)


def shot_e(c, f, t, src):
    def words(color, active):
        if f < E2 - 4:
            for word, on in zip(parts.read(f, E1, half=2., offset=(0, 16)), E1):
                word.draw(c, active if word.ink.text == "heart" else color, blur=3)
            return
        p = st.travel(f, E2 - 2, E2 + 20)
        held, edits = rewrite.at(p)
        c.drawPath(held, paint(color))
        insert, tail = edits
        view = (tail.baseline - 92, tail.baseline + 30)
        leave = st.travel(f, E2 - 4, E2 + 8)
        if leave < 1:
            tail.draw(c, paint(color), dy=-126 * leave, mask=view)
        insert.draw(c, paint(color), incoming=True, dy=126 * (1 - st.arrive(f, E3 - 2, E3 + 12)), mask=(insert.baseline - 92, insert.baseline + 30))
        e = voice.on(["gets you."], after=E4)[0]
        tail.draw(c, paint(active), incoming=True, dy=126 * (1 - st.arrive(f, e - 2, e + 12)), mask=view)

    beat = E1[3]
    if f < beat:
        c.clear(CREAM); words(INK, RED)
    elif f < E2 - 4:
        p = st.phase(f, beat, beat + 26)
        c.clear(CREAM); words(INK, RED)
        if p > 0:
            cover = flood.at(p * (2 - p), protect=read)
            c.save()
            plate = sk.Surface(1920, 1080); pc = plate.getCanvas(); pc.clear(RED)
            thump = 1 + .035 * sum(math.exp(-((f - beat - k) / 4) ** 2) for k in (5, 14))
            for word, on in zip(parts.read(f, E1, half=2., offset=(0, 16)), E1):
                pc.save()
                if word.ink.text == "heart":
                    pc.translate(*heart); pc.scale(thump, thump); pc.translate(-heart[0], -heart[1])
                word.draw(pc, CREAM)
                pc.restore()
            shader = plate.makeImageSnapshot().makeShader(sk.TileMode.kClamp, sk.TileMode.kClamp, sk.SamplingOptions())
            g.cover(c, cover, sk.Paint(Shader=shader), SCREEN)
            c.restore()
    else:
        edge = calm.at(st.travel(f, E2 - 4, E2 + 24))
        c.clear(RED)
        c.drawPath(edge.path(), paint(TEAL))
        words(CREAM, ORANGE)


def shot_f(c, f, t, src):
    c.clear(TEAL)
    p = st.travel(f, OUT, OUT + 34, power=2.6)
    if p < 1:
        fade = 1 - st.phase(f, OUT, OUT + 9)
        if fade > 0:
            c.save(); c.translate(0, -30 * (1 - fade) ** 2)
            for ink, color in ((gets.select("the one at the end that"), CREAM), (gets.select("gets you"), ORANGE)):
                c.drawPath(ink.path, sk.Paint(AntiAlias=True, Color=color, Alphaf=fade))
            c.restore()
    r = st.zoom(YR, 290, p) + 5 * math.sin(t * 1.7) * p
    x, y = st.arc(p, (YX, YY), (YX, 330), (960, 372))
    ft.fill(c, src.at(14.9 + (f - OUT) / FPS * .4), circle(x, y, r), focus=(.275, .22), pin=(.5, .46), zoom=1.55)
    c.drawPath(circle(x, y, r), sk.Paint(AntiAlias=True, Color=ORANGE, Style=sk.Paint.kStroke_Style, StrokeWidth=st.mix(4, 12, p)))
    for line, on, color, lift in ((name, OUT + 20, CREAM, 70), (show, OUT + 30, ORANGE, 44)):
        q = st.arrive(f, on, on + 18)
        if q > 0:
            l, a, rr, b = line.ink
            c.save(); c.clipRect(sk.Rect.MakeLTRB(0, a - 6, 1920, b + 6))
            c.drawPath(moved(line.path, 0, (lift + 20) * (1 - q)), paint(color)); c.restore()


CUTS = [PHONE, CUT_E, OUT]
FAST = [(OPEN, OPEN + 24, 8), (PHONE, PHONE + 22, 8), (BALL, C1[0], 8), (DIVE, DIVE + 26, 20), (OUT, OUT + 34, 12)]


def samples(t):
    """Exposures per frame. Large fast ink shows its copies at four, so the zooms get more."""
    return next((n for a, b, n in FAST if a <= t * FPS <= b), 4)


@contextlib.contextmanager
def film():
    with cines.clip(TAKE, 0, 384, max_mib=3200) as src:
        def scene(t, frame):
            f = t * FPS
            surface = sk.Surface(1920, 1080)
            c = surface.getCanvas()
            shot = (shot_a if frame < PHONE else shot_b if frame < BALL else shot_c if frame < DIVE + 26 else
                    shot_d if frame < CUT_E else shot_e if frame < OUT else shot_f)
            shot(c, f, t, src)
            return g.rgb(surface.makeImageSnapshot())
        yield scene


def sound(picture, out):
    sfx = EP / "audio/sfx"
    bed = cines.under_voice(VOICE, EP / "audio/score/T1.mp3", SECONDS, voice_stop=voice.end("that gets you.", after=E4) / FPS + .3, music_db=-5)

    def cue(file, frame, db, action, **k):
        y = st._decode(str(sfx / file), 0, 4)
        length = min(len(y) / st.RATE, k.pop("length", 9))
        peak = int(np.abs(y[:round(length * st.RATE)]).max(1).argmax()) / st.RATE
        return st.Cue(str(sfx / file), frame, k.pop("hit", peak * 1000), 0, length, db, action, tail=.12, **k)

    cues = [cue("phone_buzz.flac", B1[1] + 4, -21, "The phone rings on the table", length=1.6),
            *[cue(f"pop{n}.flac", at, -27 + n.count("_"), f"The ball lands on {w}") for n, at, w in zip(("", "_2", "_3", "_2", ""), C1, C0)],
            cue("heartbeat.flac", E1[3] + 5, -17, "The heart", length=1.2)]
    report = st.finish(str(picture), str(out), SECONDS, FPS, bed, cues, lufs=-14, max_peak=-1.5, fade=.9)
    print(out, report)


if __name__ == "__main__":
    what, out = sys.argv[1], Path(sys.argv[2])
    with film() as scene:
        if what == "sheet":
            frames = [int(x) for x in sys.argv[3:]] or np.linspace(0, SECONDS * FPS - 1, 32).astype(int).tolist()
            cines.sheet(scene, frames, out, width=480, cols=4)
        else:
            a, b = (int(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, round(SECONDS * FPS))
            picture = out if what == "proof" else out.with_name(out.stem + "_picture.mp4")
            cines.render(scene, picture, SECONDS, fps=FPS, start=a, stop=b, samples=samples, cuts=CUTS)
    if what == "movie":
        sound(picture, out)
