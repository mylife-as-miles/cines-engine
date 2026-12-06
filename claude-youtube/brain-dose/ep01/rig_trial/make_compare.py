#!/usr/bin/env python3
"""Rig trial: the side-by-side comparison and the contact strip, from the three rendered frame sequences.

    python3 make_compare.py        ->  out/reach_compare.mp4   out/reach_contact.png

Inputs (run_trial.sh renders them first):
    out/frames_rigv2/fNN.png       rig v2 (POPP reach_v2), canvas_render.js stills
    out/frames_stepped/f.00NN.png  Synfig, sam_reach_stepped.sif
    out/frames_smooth/f.00NN.png   Synfig, sam_reach_smooth.sif

reach_compare.mp4: 2880x600, 24 fps. Three panels side by side (rig v2 | Synfig stepped | Synfig smooth), each the
action area (x 330-1770, y 200-1010 of the 1920x1080 frame) at 2/3 size, with a label band carrying the frame and
the drawing on screen. The 3 s plays once at speed, then again at half speed.
reach_contact.png: the same three rows at chosen frames, the drawing starts marked.
"""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
J = json.load(open(os.path.join(OUT, 'reach_v2_joints.json')))
N = 72
STARTS, t = [], 0
for e in J['exposure']:
    STARTS.append(t); t += e['frames']

def drawing_at(f):
    d = 0
    for i, s in enumerate(STARTS):
        if f >= s: d = i
    return d

NAMES = ['settle', 'sink back', 'shoulder leads', 'stretch', 'extreme reach', 'hold', 'hold (palm)']
ROWS = [('rig v2  (POPP reach_v2, canvas)', lambda f: os.path.join(OUT, 'frames_rigv2', 'f%02d.png' % f)),
        ('Synfig bones, stepped  (constant keys, the same 2s exposure)', lambda f: os.path.join(OUT, 'frames_stepped', 'f.%04d.png' % f)),
        ('Synfig bones, smooth  (clamped keys, in-betweens on 1s)', lambda f: os.path.join(OUT, 'frames_smooth', 'f.%04d.png' % f))]

FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONT_R = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
def font(sz, bold=True):
    try: return ImageFont.truetype(FONT if bold else FONT_R, sz)
    except OSError: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', sz)

BAND, INKC, PAPER, MUTE, KEY = (24, 22, 28), (240, 238, 232), (24, 22, 28), (150, 148, 156), (242, 180, 64)

def panel(path, box, size):
    im = Image.open(path).convert('RGB').crop(box)
    return im.resize(size, Image.LANCZOS)

# ------------------------------------------------------------------ the video
def video():
    box, pw, ph, bh = (330, 200, 1770, 1010), 960, 540, 60
    W, H = pw * 3, ph + bh
    f_lab, f_sm = font(24), font(20, False)
    frames = []
    for f in range(N):
        cv = Image.new('RGB', (W, H), BAND)
        d = ImageDraw.Draw(cv)
        dr = drawing_at(f)
        for k, (lab, src) in enumerate(ROWS):
            cv.paste(panel(src(f), box, (pw, ph)), (k * pw, bh))
            x0 = k * pw
            d.text((x0 + 18, 16), lab.split('  ')[0], font=f_lab, fill=INKC)
            d.text((x0 + 18 + d.textlength(lab.split('  ')[0], font=f_lab) + 12, 19), lab.split('  ')[1], font=f_sm, fill=MUTE)
            if k:
                d.line([(x0, 0), (x0, H)], fill=BAND, width=4)
        frames.append((cv, f, dr))
    tmp = os.path.join(OUT, 'reach_compare.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-r', '24', '-i', '-',
                           '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp],
                          stdin=subprocess.PIPE)
    import io
    for speed, rep in [('1x', 1), ('1/2 speed', 2)]:
        for cv0, f, dr in frames:
            cv = cv0.copy(); d = ImageDraw.Draw(cv)
            tag = 'f %02d   d%d %s%s   %s' % (f, dr, NAMES[dr], '   NEW DRAWING' if f in STARTS else '', speed)
            tw = d.textlength(tag, font=f_sm)
            d.text((W - tw - 18, 19), tag, font=f_sm, fill=KEY if f in STARTS else MUTE)
            buf = io.BytesIO(); cv.save(buf, 'PNG', compress_level=1)
            for _ in range(rep): ff.stdin.write(buf.getvalue())
    ff.stdin.close(); ff.wait()
    print('reach_compare.mp4: %dx%d, %d frames at 24 fps (72 at speed + 144 at half speed)' % (W, H, N * 3))

# ------------------------------------------------------------------ the contact strip
COLS = [0, 8, 11, 14, 16, 18, 20, 22, 23, 24, 30, 36, 47, 71]
def contact():
    box, cw, ch, lab_h, hdr = (330, 160, 1530, 1010), 300, 212, 34, 66
    W, H = 260 + cw * len(COLS), hdr + len(ROWS) * (ch + lab_h) + 10
    cv = Image.new('RGB', (W, H), (250, 249, 246))
    d = ImageDraw.Draw(cv)
    fb, fs, fx = font(22), font(18, False), font(16, False)
    for j, f in enumerate(COLS):
        x = 260 + j * cw
        dr = drawing_at(f)
        d.text((x + 10, 8), 'f %d' % f, font=fb, fill=(30, 28, 34))
        d.text((x + 10, 38), ('d%d %s' % (dr, NAMES[dr])) + (' *' if f in STARTS else ''), font=fx, fill=(196, 120, 20) if f in STARTS else (110, 108, 116))
    for i, (lab, src) in enumerate(ROWS):
        y = hdr + i * (ch + lab_h)
        d.rectangle([0, y, W, y + lab_h - 4], fill=(236, 234, 228))
        d.text((12, y + 6), lab.split('  ')[0], font=fb, fill=(30, 28, 34))
        for j, f in enumerate(COLS):
            cv.paste(panel(src(f), box, (cw - 6, ch)), (260 + j * cw, y + lab_h))
    d.text((12, H - 0 - 10 - 2), '', font=fs)
    leg = '* = a drawing starts on this frame (reach_v2 exposure: 8 6 4 4 2 12 12 frames, all on 2s). f11 f16 f20 f23: between keys, where stepped holds and smooth in-betweens.'
    cv2 = Image.new('RGB', (W, H + 40), (250, 249, 246)); cv2.paste(cv, (0, 0))
    ImageDraw.Draw(cv2).text((12, H + 6), leg, font=fs, fill=(80, 78, 86))
    out = os.path.join(OUT, 'reach_contact.png')
    cv2.save(out)
    print('reach_contact.png: %dx%d, frames %s' % (cv2.width, cv2.height, COLS))

if __name__ == '__main__':
    video()
    contact()
