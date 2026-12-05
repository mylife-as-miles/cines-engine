#!/usr/bin/env python3
"""Q13, the truce: an animated storyboard for the author's approval. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/animatic_q13.py
        ->  out/review/Q13_animatic.mp4 (39 s, 1280x720), out/review/Q13_animatic_sheet.jpg

The seven shots in the order of the film, each at the length its prompt asks, with each line shown under the picture
for the seconds it would be spoken. The pictures are stand-ins made from what the film already has:

  Karst, Serath   a second or two of their set-ups from Q12's take B, with the mouth closed, run forward and back so
                  that the frame breathes. Nobody's lips move to the lines: the lines are read, not heard.
  the new sheet   the reference itself (one view of the approved prop sheet), toned to the hall, its light wavering.
  the gloved hand a moving sketch cut from the bare-hand take: the hand comes down as it did there, then hand and rock go
                  back the way the hand came, as one piece. The hand is bare here; the take's is
                  gloved. It shows the action and its timing, not how the take will look.

Shot names are in the band above the picture and lines in the band below, never on the picture. The music is the
string theme, low, as a stand-in: the author has not chosen the scene's music.
"""
import os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
from stretch import tape

FPS, CW, CH, PH = 24, 1280, 720, 544                                        # the canvas, and the picture's height on it (2.35:1)
TOP = (CH - PH) // 2
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; OBL = REG
GOLD, PAPER, DIM = (214, 170, 96), (236, 236, 236), (130, 134, 142)
SW, SH = 992, 432


def frames(path, a=None, b=None):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(path), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3); return f[a:b]


def fit(a):
    """a 992x432 frame on the animatic's picture area: scaled to the width, the film's matte taken off top and bottom"""
    im = cv2.resize(a, (CW, int(round(CW * SH / SW))), interpolation=cv2.INTER_AREA if a.shape[1] > CW else cv2.INTER_CUBIC)
    y = (im.shape[0] - PH) // 2; return im[y:y + PH]


def breathe(clip, n):
    """n frames from a short clip run forward and back"""
    idx = list(range(len(clip))) + list(range(len(clip) - 2, 0, -1)); return [fit(clip[idx[k % len(idx)]]) for k in range(n)]


def new_sheet(n):
    """the insert: the cropped reference, toned to the hall (cool daylight from the left, the lamp's warmth at the right), its light wavering"""
    im = np.asarray(Image.open(P('refs/crops/Q13_truce_seals.jpg')).convert('RGB').resize((CW, int(CW * 361 / 908)), Image.LANCZOS)).astype(np.float32)
    y = (im.shape[0] - PH) // 2; im = im[max(0, y):max(0, y) + PH]
    if im.shape[0] < PH:
        im = cv2.resize(im, (CW, PH))
    lum = im.mean(2, keepdims=True); backdrop = (np.abs(im - im[4, 4]).max(2, keepdims=True) < 9) & (lum < 150)     # the sheet's grey backdrop becomes the hall's dark paving
    im = np.where(backdrop, im * 0.30, im)
    x = np.linspace(0, 1, CW, dtype=np.float32)[None, :, None]
    cool = im * np.array([0.58, 0.62, 0.68], np.float32); warm = im * np.array([0.86, 0.66, 0.44], np.float32)
    base = cool * (1 - x ** 2.2 * 0.85) + warm * (x ** 2.2 * 0.85)
    out = []
    for k in range(n):
        w = 1 + 0.035 * np.sin(k * 0.9) * np.sin(k * 0.31)                    # the lamp
        out.append(np.clip(cool * (1 - x ** 2.2 * 0.85) + warm * (x ** 2.2 * 0.85) * w, 0, 255).astype(np.uint8))
    return out


def gloved_hand(n):
    """the hand shot, sketched from the bare-hand take: down onto the shard, then away with it. The hand stays bare
    here (the take's is gloved): whitening it by hand looked like a wound. The rock is cut from the first frame and
    carried up under the fingers; the paper where it lay is filled in"""
    f = frames('out/edits/Q11H_t1_mended.mp4').astype(np.float32); base = f[0]
    g = lambda a: cv2.GaussianBlur(a, (0, 0), 1.5)
    def hand_alpha(k):                                                       # what the hand, its sleeve and their shadows cover in frame k
        d = np.abs(g(f[k]) - g(base)).max(2); m = (d > 12).astype(np.float32); m[:, 700:] = 0
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); return cv2.GaussianBlur(m, (0, 0), 2.0)[..., None]
    # the rock: the one large dark thing on the pale sheet
    lum = base.mean(2); box = np.zeros((SH, SW), bool); box[150:350, 300:570] = True
    thr, _ = cv2.threshold(lum[150:350, 300:570].astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    dark = ((lum < thr) & box).astype(np.uint8)
    ell = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    core = cv2.morphologyEx(cv2.morphologyEx(dark, cv2.MORPH_CLOSE, ell(7)), cv2.MORPH_OPEN, ell(23))      # the rock itself: its skirt of dust and its shadow are thin and fall away
    nlab, lab, stats, _ = cv2.connectedComponentsWithStats(core, 8)
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA])); rock = cv2.dilate((lab == big).astype(np.uint8), ell(5))
    hole = cv2.dilate(rock, ell(9))
    no_rock = cv2.inpaint(base.astype(np.uint8), hole * 255, 9, cv2.INPAINT_TELEA).astype(np.float32)
    no_rock = no_rock + (np.random.default_rng(13).standard_normal((SH, SW, 1)).astype(np.float32) * 2.2) * cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)[..., None]
    ra = cv2.GaussianBlur(rock.astype(np.float32), (0, 0), 1.2)[..., None]
    ys = np.where(rock.any(1))[0]; print('   rock found: rows', int(ys.min()), 'to', int(ys.max()), '| columns', int(np.where(rock.any(0))[0].min()), 'to', int(np.where(rock.any(0))[0].max()))
    TOUCH, IN = 58, 9
    # the hand at rest (its skin by colour, its sleeve by place) and the rock under it, as one layer: they leave together.
    # Its shadow is not in the layer: taken by difference alone, the layer dragged blocks of shadowed floor along
    tch = f[TOUCH]; changed = np.abs(g(tch) - g(base)).max(2) > 12
    chroma = (tch[..., 0] - tch[..., 2]) / (tch.sum(2) + 1)                  # measured: the back of the hand 0.15, lit paper 0.07, shadowed paper 0.03, the slab 0.01
    xx, yy = np.meshgrid(np.arange(SW), np.arange(SH))
    hm = ((changed & (chroma > 0.115) & (tch.mean(2) < 150)) | (changed & (xx < 190) & (yy < 240))).astype(np.uint8); hm[:, 700:] = 0
    hm = cv2.morphologyEx(cv2.morphologyEx(hm, cv2.MORPH_CLOSE, ell(21)), cv2.MORPH_OPEN, ell(7))
    nl, lb, stt, _ = cv2.connectedComponentsWithStats(hm, 8); hm = (lb == 1 + int(np.argmax(stt[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    la = np.maximum(cv2.GaussianBlur(hm.astype(np.float32), (0, 0), 1.6)[..., None], ra)
    out = []
    for i in range(n):
        t = i / FPS; lampf = f[min(i, len(f) - 1)]
        if t < 0.5:
            fr = f[min(i, IN)].copy()
        elif t < 2.4:
            fr = f[int(round(IN + (TOUCH - IN) * min(1.0, (t - 0.5) / 1.7)))].copy()
        elif t < 4.2:
            u = (t - 2.4) / 1.8; e = u * u * (3 - 2 * u) * (0.35 + 0.65 * u)   # slowly at first, with its weight
            M = np.float32([[1, 0, -210 * e], [0, 1, -400 * e]])              # back the way the hand came: up and to the left
            lay = cv2.warpAffine(f[TOUCH], M, (SW, SH)); a_ = cv2.warpAffine(la, M, (SW, SH))[..., None]
            fr = no_rock * (1 - a_) + lay * a_
            w = min(1.0, (t - 2.4) / 0.35); fr = f[TOUCH] * (1 - w) + fr * w      # the hand's shadow lets go over a third of a second, not in one frame
        else:
            fr = no_rock.copy()
        fr[:, 700:] = lampf[:, 700:]                                          # the flame keeps its own time
        out.append(fit(np.clip(fr, 0, 255).astype(np.uint8)))
    return out


def main():
    b = frames('out/takes/Q12B_t1.mp4')
    karst = b[256:284]; serath = b[380:452]                                  # his mouth closed before "No."; her silent last shot
    T = lambda s: int(round(s * FPS))
    shots = [('TAKE A · SHOT 1 · Karst, on the left third', 9.2, lambda n: breathe(karst, n)),
             ('TAKE A · SHOT 2 · the new sheet: its last seals, and the empty place', 3.2, new_sheet),
             ('TAKE A · SHOT 3 · Karst', 7.6, lambda n: breathe(karst, n)),
             ('TAKE B · SHOT 1 · Serath', 6.0, lambda n: breathe(serath, n)),
             ('TAKE B · SHOT 2 · Karst', 5.4, lambda n: breathe(karst, n)),
             ('TAKE B · SHOT 3 · Serath', 2.6, lambda n: breathe(serath, n)),
             ('TAKE C · she takes the shard  (a sketch from the bare-hand take: in the take her hand is gloved)', 5.0, gloved_hand)]
    said = [(1.3, 2.1, 'KARST', 'A truce.'), (3.5, 8.3, 'KARST', 'No hand raised against anyone who comes down unarmed, until the harvest is in.'),
            (9.3, 12.3, None, 'she is counting the seals'), (13.3, 13.7, 'KARST', 'Ten.'), (15.1, 18.2, 'KARST', 'The eleventh is in the courtyard, handing out spears.'),
            (21.4, 22.2, 'SERATH', 'Give me time.'), (23.9, 25.5, 'SERATH', 'I will put it to the Council.'), (26.9, 28.0, 'KARST', 'We gave you time once.'),
            (29.7, 30.9, 'KARST', 'You are still spending it.'), (31.6, 33.8, None, 'she says nothing'), (34.6, 38.8, None, 'no words')]
    f0, f1, f2, f3 = ImageFont.truetype(BOLD, 19), ImageFont.truetype(REG, 30), ImageFont.truetype(OBL, 24), ImageFont.truetype(REG, 17)
    total = sum(s[1] for s in shots); N = T(total)
    wav = P('out/edits/_q13_animatic.wav'); out = P('out/review/Q13_animatic.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-', '-an',
                            '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', P('out/edits/_q13_animatic_v.mp4')], stdin=subprocess.PIPE)
    i = 0; keep = []
    for name, secs, make in shots:
        n = T(secs)
        for k, pic in enumerate(make(n)):
            t = i / FPS
            c = Image.new('RGB', (CW, CH), (0, 0, 0)); c.paste(Image.fromarray(pic), (0, TOP)); d = ImageDraw.Draw(c)
            d.text((24, 18), 'Q13 · THE TRUCE · animatic', fill=DIM, font=f3); d.text((24, 44), name, fill=GOLD, font=f0)
            clock = f'{int(t // 60)}:{t % 60:04.1f} / 0:{total:.0f}'; d.text((CW - 24 - d.textlength(clock, font=f3), 18), clock, fill=DIM, font=f3)
            for a, e, who, text in said:
                if a <= t < e:
                    if who:
                        words = f'"{text}"'.split(); rows, row = [], who + ':  '
                        for wd in words:                                    # wrapped to the frame, two rows at most
                            if d.textlength(row + wd, font=f1) > CW - 120 and row.strip() != who + ':':
                                rows.append(row.rstrip()); row = wd + ' '
                            else:
                                row += wd + ' '
                        rows.append(row.rstrip()); y0 = TOP + PH + (24 if len(rows) == 1 else 8)
                        for r, txt in enumerate(rows):
                            x = (CW - d.textlength(txt, font=f1)) / 2; d.text((x, y0 + r * 36), txt, fill=PAPER, font=f1)
                            if r == 0: d.text((x, y0), who + ':', fill=GOLD, font=f1)
                    else:
                        w = d.textlength(text, font=f2); d.text(((CW - w) / 2, TOP + PH + 28), text, fill=DIM, font=f2)
            fr = np.asarray(c); enc.stdin.write(fr.tobytes())
            if k == n // 2: keep.append(fr)
            i += 1
    enc.stdin.close(); assert enc.wait() == 0
    # the stand-in music: the string theme a semitone down, from where cut v30's version A leaves it, low
    SR = 48000; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P('audio/score/THEME_demo1.mp3'), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    th = tape(np.frombuffer(raw, np.float32).reshape(-1, 2), -1.0); a0 = int(48.0 * SR); L = int(total * SR); m = th[a0:a0 + L] * 10 ** (-13 / 20)
    k = int(1.5 * SR); m[:k] *= np.linspace(0, 1, k)[:, None]; m[-k:] *= np.linspace(1, 0, k)[:, None]
    import soundfile as sf
    sf.write(wav, m, SR, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('out/edits/_q13_animatic_v.mp4'), '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True)
    os.remove(P('out/edits/_q13_animatic_v.mp4')); os.remove(wav)
    sh = Image.new('RGB', (CW // 2 * 4, CH // 2 * 2), (16, 17, 20))
    for j, fr in enumerate(keep):
        sh.paste(Image.fromarray(fr).resize((CW // 2, CH // 2), Image.LANCZOS), ((j % 4) * CW // 2, (j // 4) * CH // 2))
    sh.save(P('out/review/Q13_animatic_sheet.jpg'), quality=88)
    print('wrote', os.path.relpath(out, HERE), f'{total:.1f} s, {N} frames')


if __name__ == '__main__':
    main()
