#!/usr/bin/env python3
"""TWELVE: keep MAGI-2's sharper picture where it is right, and our own take where it went wrong. Free, made here.

    python tools/magi_splice.py <ours.mp4> <magi.mp4> <out.mp4> <dissolve_from_s> <dissolve_to_s> [audio.wav]

MAGI-2 made take 1 again from our take (25 fps, 2206 x 946, its own grade); it keeps time with ours (within 0.02 s)
but from about 22 s puts a pale patch on his coat. So: MAGI's frames up to dissolve_from; a dissolve over
dissolve_from..dissolve_to; our frames after it. The out file is 24 fps, as long as ours, at MAGI's size:
  - each out frame i takes MAGI's frame nearest to i/24 s;
  - our frames are scaled up to MAGI's size (Lanczos, a light unsharp mask), then moved onto MAGI's framing with an
    affine warp measured frame by frame (ECC) through the dissolve and held from its last frame on (MAGI reframes a
    little: it squashes ours about 1.5 % vertically and drifts a few pixels);
  - and given MAGI's grade: each colour channel of ours is mapped to MAGI's by matching their histograms over the
    four seconds before the dissolve, where both are the same picture.
"""
import os, subprocess, sys, tempfile
import cv2
import numpy as np


def read_all(p):
    c = cv2.VideoCapture(p); fps = c.get(cv2.CAP_PROP_FPS); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(f)
    return fps, fr


def up(f, W, H):
    u = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
    b = cv2.GaussianBlur(u, (0, 0), 1.6)
    return cv2.addWeighted(u, 1.45, b, -0.45, 0)


def ecc(magi, ours_up, W0):
    g = lambda im: cv2.GaussianBlur(cv2.cvtColor(cv2.resize(im, (im.shape[1] // 2, im.shape[0] // 2),
                                                             interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2)
    a, b = g(magi), g(ours_up)
    a = (a - a.mean()) / (a.std() + 1e-6); b = (b - b.mean()) / (b.std() + 1e-6)
    Wh = W0.copy(); Wh[:, 2] /= 2
    try:
        cc, Wh = cv2.findTransformECC(a, b, Wh, cv2.MOTION_AFFINE,
                                      (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    except cv2.error:
        return W0, -1.0
    Wh[:, 2] *= 2
    return Wh, cc


def lut_match(src, ref):
    """per-channel 256-entry maps taking src's distribution to ref's"""
    luts = []
    for c in range(3):
        hs = np.bincount(src[..., c].ravel(), minlength=256).astype(np.float64); hr = np.bincount(ref[..., c].ravel(), minlength=256).astype(np.float64)
        cs = np.cumsum(hs) / hs.sum(); cr = np.cumsum(hr) / hr.sum()
        luts.append(np.clip(np.interp(cs, cr, np.arange(256)), 0, 255).astype(np.uint8))
    return luts


def main():
    ours_p, magi_p, out_p, d0, d1 = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
    audio = sys.argv[6] if len(sys.argv) > 6 else None
    fo, ours = read_all(ours_p); fm, magi = read_all(magi_p)
    H, W = magi[0].shape[:2]
    n = len(ours)
    M = lambda i: magi[min(len(magi) - 1, int(round(i / 24.0 * fm)))]
    i0, i1 = int(round(d0 * 24)), int(round(d1 * 24))
    # the warp: start from a plain stretch, then ECC through the dissolve (each frame seeded by the one before)
    Wt = np.array([[1, 0, 0], [0, 1, 0]], np.float32)
    warps = {}
    for i in range(i0 - 6, i1 + 1):
        Wt, cc = ecc(M(i), up(ours[i], W, H), Wt)
        warps[i] = Wt.copy()
        print('warp %d (%.2f s) cc %.3f  %s' % (i, i / 24, cc, np.round(Wt, 4).tolist()))
    hold = warps[i1]
    # the grade: histograms of our warped frames and MAGI's over the four seconds before the dissolve
    S_o, S_m = [], []
    for i in range(i0 - 96, i0, 4):
        o = cv2.warpAffine(up(ours[i], W, H), warps.get(i, warps[i0 - 6]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        S_o.append(o[::4, ::4]); S_m.append(M(i)[::4, ::4])
    luts = lut_match(np.array(S_o), np.array(S_m))
    with tempfile.TemporaryDirectory() as td:
        for i in range(n):
            if i < i0:
                f = M(i)
            else:
                o = up(ours[i], W, H)
                o = cv2.warpAffine(o, warps.get(i, hold), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
                o = np.dstack([cv2.LUT(o[..., c], luts[c]) for c in range(3)])
                if i <= i1:
                    a = (i - i0) / max(1, i1 - i0); a = a * a * (3 - 2 * a)
                    f = cv2.addWeighted(M(i), 1 - a, o, a, 0)
                else:
                    f = o
            cv2.imwrite('%s/f_%05d.png' % (td, i), f)
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', '%s/f_%%05d.png' % td]
        if audio: cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-shortest']
        cmd += ['-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', out_p]
        subprocess.run(cmd, check=True)
    print('wrote %s: %d frames, MAGI to %.2f s, dissolve to %.2f s, ours after' % (out_p, n, d0, d1))


if __name__ == '__main__':
    main()
