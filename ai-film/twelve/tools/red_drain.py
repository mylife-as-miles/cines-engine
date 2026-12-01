#!/usr/bin/env python3
"""TWELVE: take strong red out of a take, except on faces. Free, made here.

    python tools/red_drain.py <in.mp4> <out.mp4> [--white_head ours.mp4,N] [--fps 24]

Red belongs to the boxes only (design/BIBLE.md). In each frame, saturated red (hue within 9 degrees of red, saturation
over 0.45, not near black) is turned to the film's cold grey-blue: its saturation is taken down to a fifth and its hue
moved to blue, softly at the edges of the mask. Only red set in dark surroundings goes (the mean
brightness within about 15 px under 0.16, saturation over 0.5): a spot on a dark coat, a scarf or by a black glove.
Faces, lips, an open mouth and hands are mid-bright round their red and are left alone (a first version that tried to
find skin instead put blue blotches on ears and lips).
--fps resamples to that rate by the nearest frame (MAGI-2 gives 25 fps).
--white_head ours.mp4,N: the first N frames come from ours.mp4 (scaled to this take's size), dissolving into this
take over them: MAGI-2 does not start out of the white flash that the join from take 1 cuts on.
The take's sound is copied unchanged.
"""
import subprocess, sys, tempfile
import cv2
import numpy as np


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def faces(gray, cascades):
    out = []
    for c in cascades:
        for (x, y, w, h) in c.detectMultiScale(gray, 1.15, 4, minSize=(24, 24)):
            out.append((x, y, w, h))
        for (x, y, w, h) in c.detectMultiScale(cv2.flip(gray, 1), 1.15, 4, minSize=(24, 24)):
            out.append((gray.shape[1] - x - w, y, w, h))
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    fps_out = float(opt('--fps', 24))
    head = opt('--white_head')
    cap = cv2.VideoCapture(src); fps_in = cap.get(cv2.CAP_PROP_FPS); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    n_out = int(len(fr) / fps_in * fps_out)
    H, W = fr[0].shape[:2]
    ours = []
    if head:
        hp, hn = head.split(','); hn = int(hn)
        c2 = cv2.VideoCapture(hp)
        for _ in range(hn):
            ok, f = c2.read(); ours.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4))
    keep = []; drained = 0
    with tempfile.TemporaryDirectory() as td:
        for i in range(n_out):
            f = fr[min(len(fr) - 1, int(round(i / fps_out * fps_in)))].copy()
            hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32)
            h, s, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
            red = ((h < 5) | (h > 175)) & (s > 0.45) & (v > 0.08)
            m = red.astype(np.float32)
            # only red set in dark surroundings (a coat, a scarf, a glove): faces, lips and hands are mid-bright round
            # their red and are left alone
            m[cv2.blur(v.astype(np.float32), (31, 31)) > 0.16] = 0
            m[s < 0.5] = 0
            m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.5)
            if m.max() > 0.05:
                drained += 1
                hsv2 = hsv.copy(); hsv2[..., 1] *= 0.2; hsv2[..., 0] = 108
                g = cv2.cvtColor(np.clip(hsv2, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
                f = (f.astype(np.float32) * (1 - m[..., None]) + g * m[..., None]).astype(np.uint8)
            if i < len(ours):
                a = i / max(1, len(ours) - 1); a = a * a * (3 - 2 * a)
                f = cv2.addWeighted(ours[i], 1 - a, f, a, 0)
            cv2.imwrite('%s/f_%05d.png' % (td, i), f)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '%g' % fps_out, '-i', '%s/f_%%05d.png' % td, '-i', src,
                        '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '256k', '-shortest', dst], check=True)
    print('wrote %s: %d frames at %g fps; red drained in %d frames' % (dst, n_out, fps_out, drained))


if __name__ == '__main__':
    main()
