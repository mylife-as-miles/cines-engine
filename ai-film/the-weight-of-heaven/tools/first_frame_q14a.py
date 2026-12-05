#!/usr/bin/env python3
"""Q14A, the ports: the take's first and last frames, from the two stills. Editing only; nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/first_frame_q14a.py
        ->  refs/frames/Q14A_last_open.jpg    the still as it came back (ports open): the take's last frame
            refs/frames/Q14A_first_shut.jpg   the take's first frame: the same picture with the ports shut
            design/boards/Q14A_frames.jpg     the two, and their ports enlarged

The image model's edit shut the ports and kept the frame in place (no shift), but it came back a little cooler and
darker all over (red 105 to 100 of 255). A take run between two frames that differ in tone would drift in tone. So the
first frame is the still itself everywhere except the band the ports are in; inside that band it is the edit, its tones
first matched to the still's (per channel, from everything outside the band), joined through a soft edge. The two
frames are then the same picture but for the ports.
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
OPEN, SHUT = 'out/refs/Q14A_plate_t1.png', 'out/refs/Q14A_plate_t1_shut.png'
BAND = (1560, 640, 3120, 1000)                                               # where the ports are (x0, y0, x1, y1)
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def main():
    A = np.asarray(Image.open(P(OPEN)).convert('RGB')).astype(np.float32); B = np.asarray(Image.open(P(SHUT)).convert('RGB')).astype(np.float32)
    assert A.shape == B.shape, (A.shape, B.shape); H, W = A.shape[:2]; x0, y0, x1, y1 = BAND
    keep = np.ones((H, W), bool); keep[y0 - 20:y1 + 10, x0 - 20:] = False
    M = B.copy()
    for c in range(3):                                                       # the edit's tones onto the still's
        b = B[..., c][keep]; a = A[..., c][keep]; edges = np.quantile(b, np.linspace(0, 1, 33)); xs, ys = [], []
        for i in range(32):
            m = (b >= edges[i]) & (b <= edges[i + 1])
            if m.sum() > 500:
                xs.append(float(b[m].mean())); ys.append(float(a[m].mean()))
        M[..., c] = np.interp(B[..., c], [0] + xs + [255], [max(0.0, ys[0] - xs[0])] + ys + [255])
    mask = np.zeros((H, W), np.float32); mask[y0:y1, x0:] = 1; mask = cv2.GaussianBlur(mask, (0, 0), 9)[..., None]
    first = np.clip(A * (1 - mask) + M * mask, 0, 255).astype(np.uint8); last = A.astype(np.uint8)
    g = lambda v: cv2.GaussianBlur(v, (0, 0), 4)
    seam = np.abs(g(A) - g(M)).mean(2); ring = (cv2.GaussianBlur(np.pad(np.ones((y1 - y0, W - x0), np.float32), ((y0, H - y1), (x0, 0))), (0, 0), 9) > 0.05) & (mask[..., 0] < 0.95)
    print('tone difference along the join (of 255):', round(float(seam[ring].mean()), 2), '| largest', round(float(seam[ring].max()), 2))
    print('first and last frame differ outside the band by', float(np.abs(first.astype(np.float32) - last)[keep & (mask[..., 0] < 0.001)].max()))
    os.makedirs(P('refs/frames'), exist_ok=True)
    Image.fromarray(first).save(P('refs/frames/Q14A_first_shut.jpg'), quality=96, subsampling=0); Image.fromarray(last).save(P('refs/frames/Q14A_last_open.jpg'), quality=96, subsampling=0)
    f1 = ImageFont.truetype(BOLD, 20); Wd = 1500; Hd = int(Wd * H / W); pad = 14; zh = int(Wd * (y1 - y0) / (W - x0))
    S = Image.new('RGB', (pad * 2 + Wd, pad + 2 * (Hd + 40 + zh + 14) + pad), (16, 17, 20)); d = ImageDraw.Draw(S); y = pad
    for im, title in ((first, '@Image 1 · FIRST FRAME · every port shut'), (last, '@Image 2 · LAST FRAME · every port open (the still as it came back)')):
        S.paste(Image.fromarray(im).resize((Wd, Hd), Image.LANCZOS), (pad, y)); d.text((pad, y + Hd + 8), title, fill=(214, 170, 96), font=f1)
        S.paste(Image.fromarray(im[y0:y1, x0:]).resize((Wd, zh), Image.LANCZOS), (pad, y + Hd + 40)); y += Hd + 40 + zh + 14
    S.save(P('design/boards/Q14A_frames.jpg'), quality=90); print('wrote design/boards/Q14A_frames.jpg', S.size)


if __name__ == '__main__':
    main()
