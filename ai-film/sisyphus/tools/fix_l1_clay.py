#!/usr/bin/env python3
"""Free fix for L1 t1, shot 01: the clay ball turning into the stone.

The take faded a much larger stone in over the small clay ball (frames about
24 to 88), so for two seconds the frame showed a see-through ghost of one
object around the other. This replaces those frames with a transformation
whose geometry matches:

* frames 0-20 are the take's own clean clay frames;
* from frame 20 a virtual push-in on the clay (the take already creeps in at
  about 0.15 % a frame) carries the ball from its size to the stone's size and
  place, on a log-eased curve, ending at frame 92;
* over the second half of that push the stone frames take over through a
  wide, soft wipe that starts at the upper left (its edge bent by a slow
  seeded wobble), so the surface "hardens from the upper left" as the prompt asked, rather than a flat dissolve;
* while the stone layer is still smaller than the frame, its borders are
  filled with its own edges, blurred (they are haze and grit, and are only
  seen at low opacity);
* from frame 100 the take's clean stone frames play untouched.

Everything after frame 119 and the whole soundtrack are copied unchanged.

Measured on the take (1920x1080): clay at frame 20 centre (946, 528), radius
192; stone from frame 88 centre (958, 560), radius 500.

Usage: python3 tools/fix_l1_clay.py IN.mp4 OUT.mp4 [--strip STRIP.jpg]
"""
import argparse
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 1920, 1080, 24
CLAY_C, CLAY_R = np.array([946.0, 528.0]), 192.0
STONE_C, STONE_R = np.array([958.0, 560.0]), 500.0
S = STONE_R / CLAY_R              # total scale of the push
CLAY_SRC = 20                     # last clean clay frame
STONE_SRC = 88                    # first clean stone frame
PUSH = (20, 92)                   # push-in, output frames
WIPE = (56, 100)                  # soft wipe from clay to stone, output frames
SHOT_END = 120                    # first frame of shot 02
PAD = 420                         # border fill for the shrunken stone layer
SEED = 1974


def smootherstep(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * u * (u * (u * 6 - 15) + 10)


def scale_at(n):
    u = (n - PUSH[0]) / (PUSH[1] - PUSH[0])
    return float(S ** smootherstep(u))


def frames(path, count=None):
    cmd = ['ffmpeg', '-v', 'quiet', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = 0
    while count is None or n < count:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        n += 1
    p.stdout.close()
    p.wait()


def padded(frame):
    """The frame with PAD pixels of blurred edge around it."""
    big = np.pad(frame, ((PAD, PAD), (PAD, PAD), (0, 0)), mode='edge')
    im = Image.fromarray(big)
    small = im.resize((im.width // 8, im.height // 8), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(6))
    blur = np.asarray(small.resize(im.size, Image.BILINEAR)).copy()
    blur[PAD:PAD + H, PAD:PAD + W] = frame
    return Image.fromarray(blur)


def place(img, scale, offset, origin=(0.0, 0.0)):
    """Draw img so that its point q lands at offset + scale * (q - origin)."""
    a = 1.0 / scale
    c = origin[0] - offset[0] / scale
    f = origin[1] - offset[1] / scale
    return np.asarray(img.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f),
                                    resample=Image.BICUBIC)).astype(np.float32)


def wipe_field():
    """0 at the upper left, 1 at the lower right, bent by a very slow seeded
    wobble so the edge is not a ruler line."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = (xx / W * 0.55 + yy / H * 0.45)
    rng = np.random.default_rng(SEED)
    noise = Image.fromarray((rng.random((3, 4)) * 255).astype(np.uint8))
    noise = np.asarray(noise.resize((W, H), Image.BICUBIC)).astype(np.float32) / 255.0
    return d + 0.08 * (noise - 0.5)


def render(inp, out, strip=None):
    clay_frames, stone_frames = {}, {}
    for i, fr in enumerate(frames(inp, SHOT_END)):
        if i <= CLAY_SRC:
            clay_frames[i] = fr.copy()
        if i >= STONE_SRC:
            stone_frames[i] = fr.copy()
    clay = Image.fromarray(clay_frames[CLAY_SRC])
    field = wipe_field()
    lo, hi = float(field.min()), float(field.max())
    field = (field - lo) / (hi - lo)
    feather = 0.9

    # the fixed point of the final map x' = STONE_C + S (x - CLAY_C)
    fixed = (STONE_C - S * CLAY_C) / (1 - S)

    enc = subprocess.Popen([
        'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', inp,
        '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'medium',
        '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out],
        stdin=subprocess.PIPE)
    keep = {}
    pad_cache = {}
    for n in range(SHOT_END):
        if n <= PUSH[0]:
            frame = clay_frames[n]
        else:
            s = scale_at(n)
            # clay layer: zoom by s about the fixed point
            off = fixed * (1 - s)
            c = place(clay, s, off)
            # wipe progress
            t = smootherstep((n - WIPE[0]) / (WIPE[1] - WIPE[0]))
            if t <= 0:
                frame = c
            else:
                src = max(STONE_SRC, n)
                ss = s / S
                if ss < 0.9999:
                    if src not in pad_cache:
                        pad_cache[src] = padded(stone_frames[src])
                    # stone point q (in frame coords) sits at clay point
                    # CLAY_C + (q - STONE_C) / S, then the clay map applies
                    origin = STONE_C + PAD
                    o = off + s * (CLAY_C)
                    st = place(pad_cache[src], ss, o, origin=tuple(origin))
                else:
                    st = stone_frames[src].astype(np.float32)
                edge = t * (1 + feather)
                a = smootherstep((edge - field) / feather)[..., None]
                frame = c * (1 - a) + st * a
            frame = np.clip(frame + 0.5, 0, 255).astype(np.uint8)
        if strip and n in (0, 30, 50, 60, 68, 76, 84, 92, 100, 119):
            keep[n] = frame.copy()
        enc.stdin.write(np.ascontiguousarray(frame).tobytes())
    for i, fr in enumerate(frames(inp)):
        if i >= SHOT_END:
            enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    enc.wait()
    if strip:
        tiles = [Image.fromarray(keep[k]).resize((640, 360)) for k in sorted(keep)]
        sheet = Image.new('RGB', (1280, 360 * ((len(tiles) + 1) // 2)))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % 2) * 640, (i // 2) * 360))
        sheet.save(strip, quality=88)
    return enc.returncode


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('inp')
    ap.add_argument('out')
    ap.add_argument('--strip')
    a = ap.parse_args()
    sys.exit(render(a.inp, a.out, a.strip))
