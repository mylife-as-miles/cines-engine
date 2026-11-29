#!/usr/bin/env python3
"""Q15, the Weir: moving sketches of its three shots, for the author's approval. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/animatic_q15.py
        ->  out/review/Q15_animatic.mp4 (17 s, 1280x720)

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
SHOTS = [('SHOT 1 · THE WHEEL · radial balance, the frame with size', 6.0, 'The Weir at dusk, square on: the wheel that works its nine gates, forty feet across. Fighters set their shoulders to its lower spokes. One man stands at the lock-pin.', None),
         ('SHOT 2 · MARL · rule of thirds', 7.5, 'Marl at the spoke, the dusk on her face.', ((0.6, 2.9, 'MARL: "My seal is not on your truce."'), (3.9, 7.0, 'MARL: "All nine gates. All at once, before she fires."'))),
         ('SHOT 3 · KARST · rule of thirds, a silhouette against the dusk', 3.5, 'Karst at the pin, his back to the dusk and the fleet, his hand on the iron.', ((0.9, 2.4, 'KARST: "She has not fired."'),))]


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


def shot1(u):
    """the wheel, square on, low and far: the wall runs out of the top; an arch of pale light either side; the fighters
    small at the wheel's lower right, Karst at the pin under its hub"""
    c = np.zeros((PH, CW, 3), np.float32); wall(c)
    for ax in (150, 1130):                                                    # two of the nine gates, their arches full of pale light, cut by the top of the frame
        cv2.rectangle(c, (ax - 70, 150), (ax + 70, PH - 46), (196, 178, 150), -1); cv2.ellipse(c, (ax, 150), (70, 150), 0, 180, 360, (196, 178, 150), -1, cv2.LINE_AA)
    c[PH - 46:] = np.array([17, 16, 17], np.float32); c[PH - 46:PH - 43] = np.array([92, 68, 46], np.float32)   # the ground: black basalt, the dusk along its edge
    cx, cy, R = 640, 262, 236                                                 # the wheel: its top out of the frame
    turn = 0.012 * np.sin(np.clip((u - 0.35) / 0.4, 0, 1) * np.pi)            # it strains a hand's breadth against the pin, and holds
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
    for k, x in enumerate((790, 826, 858, 894, 932, 968)):                    # the fighters at the lower spokes, on the right, facing the dusk; Marl at their head
        person(c, x, PH - 46, 62 if k else 66, lean=lean * (0.9 if k else 1.0), facing=-1)
    person(c, 610, PH - 46, 66, facing=1)                                     # Karst at the pin, under the hub
    cv2.line(c, (628, PH - 86), (642, PH - 86), (150, 150, 156), 3, cv2.LINE_AA)   # the pin
    return np.clip(c, 0, 255).astype(np.uint8)


def shot2(u):
    """Marl, chest up, on the right third, looking left into the empty two thirds, toward the pin and the dusk: the
    low light on her face from the side her eyes go to; behind her the wheel's spokes and the dark wall"""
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


def shot3(u):
    """Karst, chest up, on the left third, his back to the dusk: dark against the pale band and the hulls over the plain,
    looking right at her; his hand on the pin at the bottom of the frame. On his line his eyes do not leave her"""
    g = np.linspace(0, 1, PH, dtype=np.float32)[:, None, None]
    c = np.array([52, 56, 64], np.float32) * (1 - g) + np.array([116, 112, 112], np.float32) * g + np.zeros((PH, CW, 3), np.float32)
    c *= (1 + 0.10 * an.noise(15, u * 20)[..., None]); hz = int(PH * 0.70)
    c[hz - 16:hz] = np.array([232, 196, 152], np.float32); c[hz:] = np.array([16, 16, 18], np.float32)
    rs, als = an.SHIP_SIDE
    for sc, x, y in ((0.42, 520, 40), (0.16, 380, 250), (0.10, 1080, 290)):
        an.paste(c, an.dusk(rs, als, haze=0.35, sky=(100, 100, 106)), als, x, y + 6 * u, sc)     # the fleet over the plain, behind him
    c[:] = cv2.GaussianBlur(c, (0, 0), 5)
    x = 400
    cv2.fillPoly(c, [np.array([(x - 250, PH), (x - 190, 340), (x - 60, 296), (x + 70, 296), (x + 200, 344), (x + 250, PH)], np.int32)], (24, 23, 24), cv2.LINE_AA)   # his coat
    cv2.rectangle(c, (x - 34, 250), (x + 40, 304), (30, 24, 20), -1); cv2.ellipse(c, (x + 6, 192), (68, 86), 0, 0, 360, (34, 27, 22), -1, cv2.LINE_AA)
    cv2.ellipse(c, (x + 6, 192), (68, 86), 0, 120, 250, RIM, 2, cv2.LINE_AA)                   # the dusk on the back of his head
    cv2.rectangle(c, (760, PH - 70), (800, PH), IRON, -1); cv2.ellipse(c, (770, PH - 78), (34, 20), -10, 0, 360, (40, 30, 24), -1, cv2.LINE_AA)   # the pin, his hand on it
    cv2.line(c, (x + 180, 400), (742, PH - 76), (24, 23, 24), 34, cv2.LINE_AA)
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
            d.text((24, 18), 'Q15 · THE WEIR · animatic (sketches in flat shapes)', fill=DIM, font=f3); d.text((24, 44), name, fill=GOLD, font=f0)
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
    SR = 48000; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P('audio/score/THEME_demo1.mp3'), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    th = tape(np.frombuffer(raw, np.float32).reshape(-1, 2), -1.0); a0 = int(118.0 * SR); L = int(total * SR); m = th[a0:a0 + L] * 10 ** (-16 / 20)
    k = int(1.5 * SR); m[:k] *= np.linspace(0, 1, k)[:, None]; m[-k:] *= np.linspace(1, 0, k)[:, None]
    sf.write(wav, m, SR, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    os.remove(vid); os.remove(wav)
    print('wrote', os.path.relpath(out, HERE), f'{total:.1f} s, {i} frames')


if __name__ == '__main__':
    main()
