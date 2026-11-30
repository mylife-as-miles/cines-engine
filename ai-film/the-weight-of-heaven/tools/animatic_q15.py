#!/usr/bin/env python3
"""Q15, the Weir: moving sketches of its three shots, for the author's approval. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/animatic_q15.py
        ->  out/review/Q15_animatic.mp4 (17.4 s, 1280x720; shot 1 is the take once it exists, at 24 frames a second, without its sound)

The three shots in the order of the film, each at its planned length, each line shown under the picture for the seconds
it would be spoken. Every picture is a sketch made here in flat shapes: it places things and shows what moves and when.
It is not how a take will look, and no sketch is ever attached to a take. Shot names are in the band above the picture
and the words in the band below, never on the picture. The music is the string theme, low, as a stand-in.
tools/board_q15.py makes the storyboard sheet from the same sketches.
"""
import os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import animatic_q14 as an

FPS, CW, CH, PH, TOP = an.FPS, an.CW, an.CH, an.PH, an.TOP
BOLD, REG, GOLD, PAPER, DIM = an.BOLD, an.REG, an.GOLD, an.PAPER, an.DIM
WALL, WALL_LIT, RIM, DARK, WOOD, WOOD_LIT, IRON = (26, 27, 31), (58, 50, 44), (196, 146, 96), (13, 13, 16), (70, 56, 44), (176, 138, 98), (34, 34, 38)
SHOTS = [('SHOT 1 · THE WHEEL · radial balance · take 1 as it came', 154 / 24, 'Five drive once against the wheel; it holds: Karst has the iron bar that locks it. Then Marl turns her head and looks at him.', None),
         ('SHOT 2 · MARL · rule of thirds · take 1 as it came', 241 / 24, 'Marl at the wheel, her head turned to him, the dusk on her face.', ((1.35, 2.75, 'MARL: "My seal is not on your truce."'), (4.4, 5.25, 'MARL: "All nine gates."'), (6.35, 8.25, 'MARL: "All at once, before she fires."'))),
         ('SHOT 3 · KARST · rule of thirds · take 1 as it came', 121 / 24, 'Karst at the bar, the pale opening behind him, his eyes on her.', ((1.45, 2.4, 'KARST: "She has not fired."'),))]


def wall(c, lit=0.0):
    """the Weir's south face, close: dark fused stone, the dusk raking along it from the left"""
    g = np.linspace(1.0, 0.0, CW, dtype=np.float32)[None, :, None] ** 1.6
    c[:] = np.array(WALL, np.float32) * (1 - g * (0.55 + lit)) + np.array(WALL_LIT, np.float32) * g * (0.55 + lit)
    for xx in range(90, CW, 210):
        c[:, xx:xx + 2] *= 0.82                                              # the joints of its great blocks


def person(c, x, foot, h, lean=0.0, facing=-1, col=DARK, rim=True):
    """a standing figure in flat shapes: foot at (x, foot), h tall, leaning toward `facing` (-1 left, 1 right)"""
    hw = h * 0.16; top = foot - h; dx = lean * h * 0.35 * facing
    body = np.array([(x - hw, foot), (x + hw, foot), (x + hw * 0.9 + dx, top + h * 0.2), (x - hw * 0.9 + dx, top + h * 0.2)], np.int32)
    cv2.fillPoly(c, [body], col, cv2.LINE_AA); cv2.ellipse(c, (int(x + dx * 1.15), int(top + h * 0.1)), (int(h * 0.075), int(h * 0.095)), 0, 0, 360, col, -1, cv2.LINE_AA)
    if rim:
        cv2.line(c, (int(x - hw), int(foot)), (int(x - hw * 0.9 + dx), int(top + h * 0.2)), RIM, 2, cv2.LINE_AA)


STILL = None
TAKE = None


def shot1(u):
    """the wheel, square on, low and far. Once the still of the wide exists it is shown as it came back, held: it is
    the take's first frame. Before that, the sketch below: the wall runs out of the top; an arch of pale light either
    side; the fighters small at the wheel's lower right, Karst at the pin under its hub"""
    global STILL, TAKE
    if TAKE is None and os.path.exists(P('out/takes/Q15A_t1.mp4')):                 # the take, every frame of it, at the film's 24 a second
        cap = cv2.VideoCapture(P('out/takes/Q15A_t1.mp4')); TAKE = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            TAKE.append(cv2.cvtColor(cv2.resize(f, (CW, PH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
    if TAKE:
        return TAKE[min(len(TAKE) - 1, int(round(u * (len(TAKE) - 1))))]
    if STILL is None and os.path.exists(P('refs/candidates/Q15A_plate_t1.jpg')):
        STILL = cv2.cvtColor(cv2.resize(cv2.imread(P('refs/candidates/Q15A_plate_t1.jpg')), (CW, PH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    if STILL is not None:
        return STILL
    c = np.zeros((PH, CW, 3), np.float32); wall(c)
    for ax in (140, 1140):                                                    # two of the arches, full of pale light: about as tall as the wheel, a third as wide, their round heads inside the frame
        cv2.rectangle(c, (ax - 84, 118), (ax + 84, PH - 46), (176, 160, 136), -1); cv2.ellipse(c, (ax, 118), (84, 84), 0, 180, 360, (176, 160, 136), -1, cv2.LINE_AA)
    c[PH - 46:] = np.array([17, 16, 17], np.float32); c[PH - 46:PH - 43] = np.array([92, 68, 46], np.float32)   # the ground: black basalt, the dusk along its edge
    cx, cy, R = 640, 262, 236                                                 # the wheel: its top out of the frame
    turn = 0.0                                                                # the wheel does not turn: the pin holds it
    cv2.circle(c, (cx, cy), R, WOOD, 16, cv2.LINE_AA); cv2.circle(c, (cx, cy), R + 9, IRON, 4, cv2.LINE_AA)
    for k in range(20):
        a = turn + k * np.pi / 10; p = (int(cx + R * np.cos(a)), int(cy + R * np.sin(a)))
        cv2.line(c, (cx, cy), p, WOOD_LIT if np.cos(a) < -0.2 else WOOD, 5, cv2.LINE_AA)
        q = (int(cx + (R + 34) * np.cos(a)), int(cy + (R + 34) * np.sin(a))); cv2.line(c, p, q, (206, 186, 150), 7, cv2.LINE_AA)   # the handles round its rim, worn bright
    cv2.circle(c, (cx, cy), 22, IRON, -1, cv2.LINE_AA)
    for sx in (-1, 1):                                                        # its frame
        cv2.line(c, (cx, cy), (cx + sx * 150, PH - 46), (52, 42, 34), 12, cv2.LINE_AA)
    cv2.line(c, (cx - 190, PH - 50), (cx + 190, PH - 50), (52, 42, 34), 12, cv2.LINE_AA)
    lean = float(np.clip((u - 0.1) / 0.5, 0, 1)); lean = lean * lean * (3 - 2 * lean)
    lean2 = float(np.clip((u - 0.35) / 0.5, 0, 1)); lean2 = lean2 * lean2 * (3 - 2 * lean2)
    for k, x in enumerate((700, 724, 748, 812, 836, 860)):                    # six fighters in two knots at the two lowest handles on the right, facing the dusk; Marl nearest the middle
        person(c, x, PH - 46, 66 if k == 0 else 62, lean=(lean if k < 3 else lean2) * 0.9, facing=-1)      # one knot leans in, then the other; the wheel does not turn
    person(c, 520, PH - 46, 66, facing=1)                                     # Karst at the pin, left of the middle, clear ground between him and her
    cv2.line(c, (538, PH - 86), (556, PH - 86), (150, 150, 156), 3, cv2.LINE_AA)   # the pin
    rng = np.random.default_rng(4)
    for _ in range(int(60 * lean2)):                                          # dust shaken from the rim, drifting right in the low light
        a = rng.uniform(-0.3, 1.2); px = cx + R * np.sin(a) + rng.uniform(0, 60) * lean2; py = cy + R * np.cos(a) + rng.uniform(0, 80) * lean2
        if py < PH - 46:
            cv2.circle(c, (int(px), int(py)), 1, (150, 120, 90), -1)
    return np.clip(c, 0, 255).astype(np.uint8)


TAKE2 = None


def shot2(u):
    """Marl's line. Once her take exists it is shown as it came, every frame. Before that, the sketch below: Marl,
    chest up, on the right third, looking left into the empty two thirds, toward the pin and the dusk: the low light
    on her face from the side her eyes go to; behind her the wheel's spokes and the dark wall"""
    global TAKE2
    if TAKE2 is None and os.path.exists(P('out/takes/Q15B_t1.mp4')):
        cap = cv2.VideoCapture(P('out/takes/Q15B_t1.mp4')); TAKE2 = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            TAKE2.append(cv2.cvtColor(cv2.resize(f, (CW, PH), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB))
    if TAKE2:
        return TAKE2[min(len(TAKE2) - 1, int(round(u * (len(TAKE2) - 1))))]
    c = np.zeros((PH, CW, 3), np.float32); wall(c, lit=-0.2)
    for k, (x0, y0, x1, y1) in enumerate(((1280, 40, 420, 544), (1280, 300, 760, 544), (980, -20, 1220, 544))):
        cv2.line(c, (x0, y0), (x1, y1), WOOD_LIT if k == 0 else WOOD, 46, cv2.LINE_AA)        # spokes, soft behind her
    c[:] = cv2.GaussianBlur(c, (0, 0), 7)
    x = 880; breath = 3 * np.sin(u * 7.5 * 2.2)
    cv2.fillPoly(c, [np.array([(x - 210, PH), (x - 150, 330 + breath), (x - 40, 290 + breath), (x + 70, 290 + breath), (x + 190, 340 + breath), (x + 230, PH)], np.int32)], (60, 58, 58), cv2.LINE_AA)   # shoulders: the rusted white plate, grey in this light
    cv2.rectangle(c, (x - 36, 250), (x + 44, 300), (86, 62, 46), -1); cv2.ellipse(c, (x, 190), (70, 88), 0, 0, 360, (104, 76, 56), -1, cv2.LINE_AA)   # neck, head
    cv2.ellipse(c, (x - 26, 190), (52, 84), 0, 90, 270, (176, 128, 90), -1, cv2.LINE_AA)       # the dusk on the left of her face
    cv2.ellipse(c, (x + 12, 150), (74, 62), 0, 180, 360, (36, 30, 28), -1, cv2.LINE_AA); cv2.line(c, (x + 60, 190), (x + 92, 330), (36, 30, 28), 22, cv2.LINE_AA)   # her hair, her braid
    cv2.line(c, (x - 200, PH), (x - 152, int(332 + breath)), RIM, 3, cv2.LINE_AA)
    return np.clip(c, 0, 255).astype(np.uint8)


TAKE3 = None


def shot3(u):
    """Karst's answer. Once his take exists it is shown as it came, every frame. Before that, the sketch below: Karst,
    chest up, on the left third, three-quarter to us, his eyes to the right, on her; behind him the dark wall and the
    left arch full of pale light; his back to the dusk, his face in the cloud's cold light, readable"""
    global TAKE3
    if TAKE3 is None and os.path.exists(P('out/takes/Q15C_t1.mp4')):
        cap = cv2.VideoCapture(P('out/takes/Q15C_t1.mp4')); TAKE3 = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            TAKE3.append(cv2.cvtColor(cv2.resize(f, (CW, PH), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB))
    if TAKE3:
        return TAKE3[min(len(TAKE3) - 1, int(round(u * (len(TAKE3) - 1))))]
    c = np.zeros((PH, CW, 3), np.float32); wall(c, lit=-0.25)
    cv2.rectangle(c, (150, 60), (560, PH), (170, 154, 130), -1); cv2.ellipse(c, (355, 60), (205, 150), 0, 180, 360, (170, 154, 130), -1, cv2.LINE_AA)   # the arch of pale light
    for x0, y0, x1, y1 in ((640, -40, 1280, 300), (700, 544, 1280, 120)):
        cv2.line(c, (x0, y0), (x1, y1), WOOD, 40, cv2.LINE_AA)               # spokes, soft
    c[:] = cv2.GaussianBlur(c, (0, 0), 7)
    x = 400; breath = 2 * np.sin(u * 3.5 * 2.2)
    cv2.fillPoly(c, [np.array([(x - 250, PH), (x - 190, 340 + breath), (x - 60, 296 + breath), (x + 70, 296 + breath), (x + 200, 344 + breath), (x + 250, PH)], np.int32)], (30, 29, 30), cv2.LINE_AA)   # his coat
    cv2.rectangle(c, (x - 34, 250), (x + 40, 304), (40, 33, 28), -1); cv2.ellipse(c, (x + 6, 192), (68, 86), 0, 0, 360, (46, 38, 32), -1, cv2.LINE_AA)
    cv2.ellipse(c, (x + 30, 196), (44, 80), 0, 270, 450, (84, 86, 92), -1, cv2.LINE_AA)        # his face, turned to the right, in the cloud's cold light
    cv2.ellipse(c, (x + 6, 192), (68, 86), 0, 120, 250, RIM, 2, cv2.LINE_AA)                   # the dusk on the back of his head
    cv2.rectangle(c, (760, PH - 70), (800, PH), IRON, -1); cv2.ellipse(c, (770, PH - 78), (34, 20), -10, 0, 360, (56, 44, 36), -1, cv2.LINE_AA)   # the pin, his hand on it
    cv2.line(c, (x + 180, 400), (742, PH - 76), (30, 29, 30), 34, cv2.LINE_AA)
    return np.clip(c, 0, 255).astype(np.uint8)


MAKE = [shot1, shot2, shot3]


def main():
    an.load()
    T = lambda s: int(round(s * FPS)); total = sum(s[1] for s in SHOTS)
    f0, f2, f3 = ImageFont.truetype(BOLD, 19), ImageFont.truetype(REG, 22), ImageFont.truetype(REG, 17)
    vid = P('out/edits/_q15_animatic_v.mp4'); wav = P('out/edits/_q15_animatic.wav'); out = P('out/review/Q15_animatic.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-', '-an',
                            '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    i = 0
    for (name, secs, what, lines), make in zip(SHOTS, MAKE):
        n = T(secs)
        for k in range(n):
            t = i / FPS; ts = k / FPS; pic = make(k / max(1, n - 1))
            c = Image.new('RGB', (CW, CH), (0, 0, 0)); c.paste(Image.fromarray(pic), (0, TOP)); d = ImageDraw.Draw(c)
            d.text((24, 18), 'Q15 · THE WEIR · the scene as its takes came: straight cuts, each take whole, its own sound, nothing mixed', fill=DIM, font=f3); d.text((24, 44), name, fill=GOLD, font=f0)
            clock = f'{int(t // 60)}:{t % 60:04.1f} / 0:{total:.0f}'; d.text((CW - 24 - d.textlength(clock, font=f3), 18), clock, fill=DIM, font=f3)
            said = next((txt for a, b, txt in (lines or ()) if a <= ts < b), None)
            txt = said or what; col = PAPER if said else DIM; rows, row = [], ''
            for wd in txt.split():
                if d.textlength(row + wd, font=f2) > CW - 120:
                    rows.append(row.rstrip()); row = wd + ' '
                else:
                    row += wd + ' '
            rows.append(row.rstrip()); y0 = TOP + PH + (30 if len(rows) == 1 else 14)
            for r, tx in enumerate(rows):
                d.text(((CW - d.textlength(tx, font=f2)) / 2, y0 + r * 30), tx, fill=col, font=f2)
            enc.stdin.write(np.asarray(c).tobytes()); i += 1
    enc.stdin.close(); assert enc.wait() == 0
    from stretch import tape
    import soundfile as sf
    SR = 48000; L = int(total * SR); m = np.zeros((L, 2), np.float32)

    def sound(path):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    takes = [(P('out/takes/Q15A_t1.mp4'), 12 * np.log2(24 / 25)), (P('out/takes/Q15B_t1.mp4'), None), (P('out/takes/Q15C_t1.mp4'), None)]
    at = 0.0; own = False
    for (name, secs, what, lines), (path, semis) in zip(SHOTS, takes):
        if os.path.exists(path):                                              # the take's own sound, under its own picture
            x = sound(path); x = tape(x, semis) if semis else x; n = min(len(x), int(secs * SR)); k = int(0.02 * SR)
            x = x[:n].copy(); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
            a = int(at * SR); m[a:a + n] += x[:max(0, min(n, L - a))]; own = True
        at += secs
    if not own:                                                               # no take yet: the string theme, low, as a stand-in
        th = tape(sound(P('audio/score/THEME_demo1.mp3')), -1.0); a0 = int(118.0 * SR); m = th[a0:a0 + L] * 10 ** (-16 / 20)
        k = int(1.5 * SR); m[:k] *= np.linspace(0, 1, k)[:, None]; m[-k:] *= np.linspace(1, 0, k)[:, None]
    sf.write(wav, m, SR, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    os.remove(vid); os.remove(wav)
    print('wrote', os.path.relpath(out, HERE), f'{total:.1f} s, {i} frames')


if __name__ == '__main__':
    main()
