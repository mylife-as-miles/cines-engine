#!/usr/bin/env python3
"""TWELVE: the Prisoners / Get Out night look, and a slow creeping push-in, on a take. Free, made here.

    python tools/look_grade.py <in.mp4> <out.mp4> [--push t0,t1,scale,cx,cy] [--hold_until t2,cx2,cy2]
                               [--from S --to S] [--strength 1.0]

The look (design/BIBLE.md, "The look", point 5): muted and desaturated, colour only where a real lamp puts it; night
nearly black and read by its lights; one source at a time. Per frame:
  1. colour: keep about half the saturation, a little more in warm lights (lamps, windows, candles);
  2. the blue night pulled toward cold grey where it is blue and not bright;
  3. mids and shadows brought down on a curve while the lights keep their level, so the dark between lamps goes
     nearly black and a face keeps only the side its source reaches;
  4. a soft shoulder on anything near white (blown TV lamps, lit snow);
  5. a gentle darkening toward the frame's edges.
The push-in (Get Out's creeping camera on a man on the phone): from t0 to t1 the frame scales from 1 to `scale`
about a centre that moves from the frame's centre to (cx, cy) (fractions of the width and height), eased; after t1 it
holds, and with --hold_until the centre drifts to (cx2, cy2) by t2. Lanczos, on the original pixels. Times are the
take's own seconds. The take's sound is copied unchanged. --strength scales the grade (0 = none, 1 = as above).
"""
import subprocess, sys, tempfile
import cv2
import numpy as np


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def grade(bgr, k=1.0):
    x = bgr.astype(np.float32) / 255.0
    y = (0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2])[..., None]
    warm = np.clip((x[..., 2] - x[..., 0]) * 4, 0, 1)[..., None]
    s = 1 - k * (1 - (0.50 + 0.25 * warm))
    x = y + (x - y) * s
    blue = np.clip((x[..., 0] - x[..., 2]) * 3, 0, 1) * (1 - np.clip(y[..., 0] * 1.6, 0, 1))
    x[..., 0] -= 0.06 * k * blue; x[..., 1] -= 0.01 * k * blue
    y2 = 0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2]
    t = np.clip(y2, 1e-4, 1)
    curve = np.where(t < 0.75, (t / 0.75) ** 1.45 * 0.75 * 0.92, 0.69 + (t - 0.75) * 1.24)
    curve = t + k * (curve - t)
    x *= (curve / t)[..., None]
    sh = 0.85 + (1 - np.exp(-(x - 0.85) * 4)) * 0.15 / (1 - np.exp(-0.6))
    x = np.where(x > 0.85, x + k * (sh - x), x)
    H, W = x.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    x *= (1 - k * 0.22 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    return np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    k = float(opt('--strength', 1.0))
    push = [float(v) for v in opt('--push').split(',')] if opt('--push') else None
    hold = [float(v) for v in opt('--hold_until').split(',')] if opt('--hold_until') else None
    t_from, t_to = float(opt('--from', 0)), float(opt('--to', 1e9))
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
    with tempfile.TemporaryDirectory() as td:
        i = n = 0
        while True:
            ok, f = cap.read()
            if not ok: break
            t = i / fps; i += 1
            if t < t_from - 1e-6 or t > t_to + 1e-6: continue
            H, W = f.shape[:2]
            if push:
                t0, t1, sc, cx, cy = push
                u = ease((t - t0) / max(t1 - t0, 1e-6))
                s = 1 + (sc - 1) * u
                ccx, ccy = 0.5 + (cx - 0.5) * u, 0.5 + (cy - 0.5) * u
                if hold and t > t1:
                    t2, cx2, cy2 = hold
                    v = ease((t - t1) / max(t2 - t1, 1e-6))
                    ccx, ccy = cx + (cx2 - cx) * v, cy + (cy2 - cy) * v
                w, h = W / s, H / s
                x0 = min(max(ccx * W - w / 2, 0), W - w); y0 = min(max(ccy * H - h / 2, 0), H - h)
                M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], np.float32)
                f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
            f = grade(f, k)
            cv2.imwrite('%s/f_%05d.png' % (td, n), f); n += 1
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '%g' % fps, '-i', '%s/f_%%05d.png' % td]
        cmd += ['-ss', '%.4f' % t_from, '-t', '%.4f' % (n / fps), '-i', src, '-map', '0:v', '-map', '1:a?', '-c:a', 'aac', '-b:a', '256k']
        cmd += ['-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', dst]
        subprocess.run(cmd, check=True)
    print('wrote %s: %d frames from %.2f s, grade %.2f, push %s' % (dst, n, t_from, k, push))


if __name__ == '__main__':
    main()
