#!/usr/bin/env python3
"""Lay a region of a generated clip over a take's own frames: a transformation that happens in one corner of a shot,
while everything else (faces, lip sync, people walking behind) stays the take's own.

    /home/user/ocio/.venv/bin/python tools/region_insert.py edits/region_Q11x.json [--proof out.jpg]

Spec: {"take", "out", "frames": [a, b] (take frames replaced), "clip" (the generated clip, first frame = take frame a
with the change set up, last frame = take frame b+1 as it is), "rect": [x0, y0, x1, y1] (the region, take pixels),
"feather": px}
The clip's frames are sampled evenly onto the replaced frames, so the change plays faster than the clip if the slot is
shorter: only the region is retimed, never the people around it. The rest of the take and its sound pass through.
"""
import json, os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def frames(path):
    cap = cv2.VideoCapture(os.path.join(HERE, path))
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            return out
        out.append(f)


def main():
    C = json.load(open(os.path.join(HERE, sys.argv[1])))
    T, G = frames(C['take']), frames(C['clip'])
    h, w = T[0].shape[:2]
    a, b = C['frames']
    x0, y0, x1, y1 = C['rect']
    m = np.zeros((h, w), np.float32)
    m[y0:y1, x0:x1] = 1
    f = C.get('feather', 10)
    m = cv2.GaussianBlur(m, (0, 0), f)
    m[y1 - 1:, x0 + f:x1 - f] = 1                    # the region runs off the bottom of frame: no feather there
    m = m[..., None]
    idx = np.round(np.linspace(0, len(G) - 1, b - a + 1)).astype(int)
    for k, i in enumerate(range(a, b + 1)):
        g = cv2.resize(G[idx[k]], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
        T[i] = (T[i] * (1 - m) + g * m).astype(np.uint8)
    if '--proof' in sys.argv:
        pick = [a, a + (b - a) // 3, a + 2 * (b - a) // 3, b, b + 1]
        cv2.imwrite(os.path.join(HERE, sys.argv[sys.argv.index('--proof') + 1]),
                    np.hstack([cv2.resize(T[i][300:480, 0:340], (340, 180)) for i in pick]))
    out = os.path.join(HERE, C['out'])
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24',
                            '-i', '-', '-i', os.path.join(HERE, C['take']), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                            '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'copy',
                            '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for fr in T:
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close()
    enc.wait()
    print('wrote', C['out'], len(T), 'frames; replaced', a, '-', b)


if __name__ == '__main__':
    main()
