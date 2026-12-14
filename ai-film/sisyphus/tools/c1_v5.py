#!/usr/bin/env python3
"""SISYPHUS v5. Repaint each distinct drawing once and expose it on twos.

Run python3 tools/c1_v5.py from ai-film/sisyphus (OpenCV, NumPy, ffmpeg).
Input is C1_2d, before the v4 hatching. The output is a 4:4:4 C1 plus a
screening cut that copies the approved live shots, title and AAC packets.
The two keyframes of v2 at 793 and 1418 let us splice without a generation
of loss. The x264 headers must match for the MP4 splice.
"""
import json
from pathlib import Path
import subprocess as sp

import cv2
import numpy as np
from c1_hatch import track

OUT = Path('out/v5')
BASE = 'media/cut/SISYPHUS_v2.mp4'
CEL = 'media/cel/C1_2d.mp4'
FPS = 24
cv2.setNumThreads(2)


def circles():
    cache = OUT / 'track.json'
    if not cache.exists():
        detected, _, _ = track(CEL, 234)
        cache.write_text(json.dumps({n: p.tolist() for n, p in detected.items()}))
    coords = {}
    for key, value in json.loads(cache.read_text()).items():
        n = int(key)
        # The ring stops, but the Hough estimate still varies by several
        # pixels. Hold a single plate through the straining pose.
        u = np.clip(min((n - 394) / 12, (522 - n) / 12), 0, 1)
        a = u * u * (3 - 2 * u)
        coords[n] = (1 - a) * np.array(value) + a * np.array([1426., 460., 307.])
    return coords


def brush(frame, n, circle):
    """Load the brush on broad contours while leaving thin pen lines alone."""
    cx, cy, radius = circle
    y = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # Keep the white ground clean and the ink black. A small feather at
    # raster edges keeps diagonal strokes smooth on the exposure changes.
    y = np.clip(y, 17, 255)
    y[y > 245] = 255
    # A broad nib taps the page only where a 4x4 core fits. Pull ink
    # down and right. Fine details of the fingers and face stay open.
    thick = cv2.dilate(y, np.ones((4, 4), np.uint8))
    tip = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (6, 6))
    result = cv2.min(y, cv2.erode(thick, tip, anchor=(3, 3)))
    # A second, heavier impression under the stone. Work in a small ROI
    # and let the actual brush contour, not the fitted circle, form the edge.
    r = int(radius)
    l, t = max(0, int(cx - r - 40)), max(0, int(cy - r - 40))
    b, d = min(1920, int(cx + r + 40)), min(1080, int(cy + r + 40))
    roi = result[t:d, l:b]
    yy, xx = np.ogrid[t:d, l:b]
    dx, dy = (xx - cx) / r, (yy - cy) / r
    load = (dx * .45 + dy * .89)
    band = np.abs(np.sqrt(dx*dx + dy*dy) - 1)
    force = np.clip((load - .18) * 1.6, 0, 1) * np.clip((.21 - band) * 9, 0, 1)
    core = cv2.dilate(y[t:d, l:b], np.ones((5, 5), np.uint8))
    belly = cv2.erode(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 15)), anchor=(7, 9))
    # Taper by changing the width, keeping the laydown solid black.
    for level, nib in [(0.05, 7), (.36, 5), (.68, 3), (.87, 1)]:
        wide = cv2.dilate(belly, np.ones((nib, nib), np.uint8))
        np.minimum(roi, wide, out=roi, where=force > level)
    # Lift only the flecks below the ground line as the push comes to a stop.
    if 400 <= n <= 512:
        section = result[760:1080, 740:1500]
        ys, xs = np.ogrid[760:1080, 740:1500]
        section[ys > 1164 - .272 * xs] = 255
    return cv2.cvtColor(cv2.GaussianBlur(result, (3, 3), .49), cv2.COLOR_GRAY2BGR)


def drawings():
    from v5_camera import follow
    from v5_cel import cel
    from v5_eye import Eye
    from v5_fall import fall
    from v5_hatch import hatch
    from v5_timing import source

    trk = circles()
    eye = Eye(BASE)
    cap = cv2.VideoCapture(CEL)
    previous = -1
    for n in range(625):
        k = source(n)
        if k != previous:
            if not previous < k <= 624:
                raise ValueError(f'Exposure sheet reversed at frame {n}')
            for _ in range(k - previous):
                if not cap.grab():
                    raise OSError(f'Missing drawing {k}')
            ok, frame = cap.retrieve()
            if not ok:
                raise OSError(f'Cannot retrieve drawing {k}')
            if k < 250:
                frame = cel(frame, k)
            if k >= 234:
                ring = trk[k]
                frame = fall(frame, k, ring)
                ink = brush(frame, k, ring)
                if k < 250:
                    w = ((k-234)/16)**2
                    ink = cv2.addWeighted(frame, 1-w, ink, w, 0)
                frame = follow(hatch(ink, k, ring), k)
            previous = k
        # The live-to-drawn brush reveal runs on ones for the first 20 frames.
        yield eye.draw(frame, n) if n < 20 else frame
    cap.release()


def encode():
    cmd = ['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-filter_threads', '2',
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS),
           '-i', '-', '-i', CEL, '-map', '0:v', '-map', '1:a', '-c:a', 'copy',
           '-c:v', 'libx264', '-threads', '3', '-preset', 'fast', '-crf', '13',
           '-pix_fmt', 'yuv444p', '-movflags', '+faststart', OUT/'C1_v5.mp4',
           '-map', '0:v', '-c:v', 'libx264', '-threads', '4', '-vf', 'format=yuv444p,format=yuv420p',
           '-preset', 'medium', '-b:v', '7500k', '-maxrate', '9000k',
           '-bufsize', '18000k', OUT/'insert.mp4']
    with sp.Popen(cmd, stdin=sp.PIPE) as enc:
        for n, frame in enumerate(drawings()):
            if n % 50 == 0:
                print(f'C1 frame {n}', flush=True)
            if n in (0, 4, 7, 9, 12, 16, 60, 140, 200, 240, 260, 320, 400, 430,
                     480, 550, 560, 572, 574, 576, 582, 590, 598, 608, 620, 622, 624):
                cv2.imwrite(str(OUT/f'check{n}.png'), frame)
            enc.stdin.write(np.ascontiguousarray(frame).data)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError('C1 encoding failed')


def header(path):
    return sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v',
                            '-show_entries', 'stream=extradata', '-show_data', path])


def assemble():
    if header(BASE) != header(OUT/'insert.mp4'):
        raise ValueError('Cannot splice unmatched H.264 headers')
    ff = ['ffmpeg', '-nostdin', '-v', 'error', '-y']
    sp.run(ff + ['-i', BASE, '-map', '0:v', '-c', 'copy', '-f', 'segment',
                 '-segment_frames', '793,1418', '-reset_timestamps', '1',
                 OUT/'part%d.mp4'], check=True)
    edit = OUT/'edit.txt'
    edit.write_text('file part0.mp4\nduration 33.041667\nfile insert.mp4\n'
                    'duration 26.041667\nfile part2.mp4\n')
    dest = OUT/'SISYPHUS_v5.mp4'
    sp.run(ff + ['-f', 'concat', '-auto_convert', '0', '-i', edit, '-i', BASE,
                 '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart',
                 dest], check=True)
    print(dest, dest.stat().st_size)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    encode()
    assemble()
