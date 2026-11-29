#!/usr/bin/env python3
"""Q14 shot 3, in clear: the flagship's lamp, laid into the take. Free; nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/lamp_q14e.py
        ->  out/edits/Q14E_t1_lamp.mp4      (copy for the author: out/review/Q14E_t1_lamp.mp4)
            the take as it came stays beside it, untouched: out/takes/Q14E_t1.mp4

The take was asked only for the chalk: the sailor makes two strokes on the slate, each after a stillness. The lamp
that he is reading was kept out of the still and out of the take on purpose (an image model returns a far lamp as a
glow, and a video model cannot be trusted to time a flash to a stroke). It is put in here, on the take's own frames:
one round clipped point of white on the far ship's foredeck, in front of its glass house, lit for most of a second
before each stroke the take gives and dark while the chalk moves; dark from the second stroke to the end.

  FLASHES   are set from the take as measured: the hand is still until frame 26 and marks the first stroke from
            frame 34; it has drawn back by frame 57 and rises again from about frame 77 to mark the second at 97.
  the place is the lamp's place in the first frame that was sent (tools/first_frame_q14e.py), and it follows the far
            ship frame by frame (the ship is found by its edges; in this take it stays within a pixel).

Only the pixels round the lamp change, and only in the frames where it is lit. The sound is the take's own.
"""
import os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import first_frame_q14e as ff

TAKE, OUT = P('out/takes/Q14E_t1.mp4'), P('out/edits/Q14E_t1_lamp.mp4')
SCALE = 0.7                                         # the first frame sent was the version with the ship at 70 %
FLASHES = ((2, 18), (57, 71))                       # frames in which the lamp is lit, first to last
SHIP_BOX = (2240, 480, 2760, 640)                   # the far ship in the first frame as sent (3120 x 1328), to follow it by


def edges(g):
    g = cv2.GaussianBlur(g, (0, 0), 1.2)
    return cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))


def main():
    cap = cv2.VideoCapture(TAKE); F = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        F.append(f)
    n = len(F); H, W = F[0].shape[:2]; k = W / 3120.0; fps = 25
    # where the far ship is in each frame, against the first
    x0, y0, x1, y1 = [int(round(v * k)) for v in SHIP_BOX]; pad = 12
    t = edges(cv2.cvtColor(F[0], cv2.COLOR_BGR2GRAY).astype(np.float32))[y0:y1, x0:x1]; off = []
    for f in F:
        s = edges(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32))[y0 - pad:y1 + pad, x0 - pad:x1 + pad]
        r = cv2.matchTemplate(s, t, cv2.TM_CCOEFF_NORMED); _, _, _, loc = cv2.minMaxLoc(r)
        # to a fraction of a pixel, from the three values round the peak each way
        px, py = loc; dx = dy = 0.0
        if 0 < px < r.shape[1] - 1:
            a, b, c = r[py, px - 1], r[py, px], r[py, px + 1]; dx = 0.5 * (a - c) / (a - 2 * b + c + 1e-9)
        if 0 < py < r.shape[0] - 1:
            a, b, c = r[py - 1, px], r[py, px], r[py + 1, px]; dy = 0.5 * (a - c) / (a - 2 * b + c + 1e-9)
        off.append((px + dx - pad, py + dy - pad))
    off = np.array(off, np.float32); off = cv2.GaussianBlur(off, (1, 0), sigmaX=0.1, sigmaY=2.0, borderType=cv2.BORDER_REPLICATE)   # the ship is as steady as a building: its path is smooth
    print('the far ship against frame 0: dx %+.2f..%+.2f, dy %+.2f..%+.2f px' % (off[:, 0].min(), off[:, 0].max(), off[:, 1].min(), off[:, 1].max()))
    at = np.array(ff.place(ff.LAMP, SCALE)) * k
    ga, gb = np.array(ff.place(ff.GLASS[:2], SCALE)) * k, np.array(ff.place(ff.GLASS[2:], SCALE)) * k
    print('the lamp stands at (%.1f, %.1f) of %d x %d' % (at[0], at[1], W, H))
    level = np.zeros(n, np.float32)
    for a, b in FLASHES:
        level[a:b + 1] = 1.0; level[a] = 0.6; level[b] = 0.5                 # a shutter: open and shut within a frame
    os.makedirs(P('out/edits'), exist_ok=True); tmp = P('out/edits/_q14e_lamp_v.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i, f in enumerate(F):
        if level[i] > 0:
            p = (at[0] + off[i, 0], at[1] + off[i, 1])
            g = (ga[0] + off[i, 0], ga[1] + off[i, 1], gb[0] + off[i, 0], gb[1] + off[i, 1])
            lit = ff.lamp(cv2.cvtColor(f, cv2.COLOR_BGR2RGB), p, 0.45, g).astype(np.float32)             # 0.45: the size it had on the still, in the take's smaller pixels, and a little more so that it reads in the film
            f = np.clip(f.astype(np.float32) * (1 - level[i]) + cv2.cvtColor(lit.astype(np.uint8), cv2.COLOR_RGB2BGR).astype(np.float32) * level[i] + 0.5, 0, 255).astype(np.uint8)
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', TAKE, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-movflags', '+faststart', OUT], check=True)
    os.remove(tmp)
    subprocess.run(['cp', OUT, P('out/review/Q14E_t1_lamp.mp4')], check=True)
    print('lit in frames', ', '.join('%d-%d (%.2f-%.2f s)' % (a, b, a / fps, (b + 1) / fps) for a, b in FLASHES))
    print('wrote', os.path.relpath(OUT, HERE), 'and out/review/Q14E_t1_lamp.mp4')


if __name__ == '__main__':
    main()
