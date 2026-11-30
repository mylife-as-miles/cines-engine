#!/usr/bin/env python3
"""Style test: one scene of the film pushed toward the author's reference style, here, free. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/style_edit_scene.py [first_frame last_frame name]
        default: 1443 2066 Q04     the council's first exchange, as it plays in cut v32 (60.1 to 86.1 s)
        ->  out/review/style_test/STYLE_<name>_scene.mp4            the scene restyled, with the film's own sound
            out/review/style_test/STYLE_<name>_scene_beside.mp4     the film's picture above, the restyle below

Every frame of the stretch is taken from the film as cut (out/review/film_v32a_full.mp4) and restyled by arithmetic on
its own pixels, the same way as the cathedral reference (tools/style_edit_env.py): tones cut into flat steps laid
over the smoothed picture, shadows turned lilac then violet-blue, an ink line at the picture's own edges, a dot
screen and hatching. The film is not touched; the sound is the film's.

What a moving picture adds:

  steadiness   a filter run on each frame alone makes its planes and lines boil with the grain. Each shot's smoothed
               picture is held from frame to frame wherever it has not really changed (a change under four levels of
               lightness is grain; over it, movement), so still walls stay still
  one curve    the spread of tones is set once per shot, from the whole shot, not frame by frame, or the light pumps
  size         the film is 992 x 432. It is drawn at twice that, so that the line and the dots are fine
  faces        where the film's picture is small and exact (eyes, mouths), its own drawing is kept, in the new colours

It cannot redraw a face. The people stay photographed people under a drawn surface.
"""
import os, subprocess, sys
from multiprocessing import Pool
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
FILM = P('out/review/film_v32a_full.mp4')
UP = 2                                                # drawn at twice the film's size
STEPS_AT = np.array([38, 54, 67, 77, 86, 93], np.float32)
FLAT, SHADE = 0.70, 0.80
VIOLET = np.array([-4.0, 15.0, -30.0], np.float32); WARM = np.array([0.0, 2.0, 8.0], np.float32); INK = np.array([9.0, 7.0, -12.0], np.float32)
TARGET = np.array([16, 34, 60, 80, 90, 96.5, 99], np.float32); SPREAD = 0.5          # how far a shot's tones are spread toward the drawn range


def to_lab(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    return np.dstack([lab[..., 0] * 100.0 / 255.0, lab[..., 1] - 128.0, lab[..., 2] - 128.0])


def to_bgr(lab):
    x = np.dstack([lab[..., 0] * 255.0 / 100.0, lab[..., 1] + 128.0, lab[..., 2] + 128.0])
    return cv2.cvtColor(np.clip(x + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def hold(prev, new, thr=4.0, keep=0.22):
    """the smoothed picture, held where it has not really changed"""
    if prev is None:
        return new
    moved = (np.abs(new[..., 0] - prev[..., 0]) > thr).astype(np.float32)
    moved = cv2.GaussianBlur(cv2.dilate(moved, np.ones((5, 5), np.uint8)), (0, 0), 2.0)[..., None]
    a = keep + (1 - keep) * np.clip(moved, 0, 1)
    return prev + (new - prev) * a


def shot(args):
    frames, f0, path = args                            # the shot's frames (film size, BGR), where it starts, and the file it is written to (None: return the frames)
    H, W = frames[0].shape[0] * UP, frames[0].shape[1] * UP; s = W / 2720.0
    smp = np.concatenate([to_lab(cv2.resize(b, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))[..., 0].ravel() for b in frames[:: max(1, len(frames) // 12)]])
    q = np.percentile(smp, [1, 5, 25, 50, 75, 95, 99.5]); tgt = q * (1 - SPREAD) + TARGET * SPREAD; tgt = np.maximum.accumulate(tgt)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p = 9.0 * UP / 2; u = (xx + yy) * 0.7071 / p; v = (yy - xx) * 0.7071 / p; d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5)
    hatch = (((xx * 0.5 + yy * 0.866) / (6.0 * UP / 2)) % 1.0) < 0.26
    bars = np.repeat(np.median(np.array([cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).mean(axis=1) for x in frames[:: max(1, len(frames) // 6)]]), axis=0) < 6, UP)      # the film's own black bars, by row
    enc = None if path is None else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv444p', path], stdin=subprocess.PIPE)
    out, e_sm, e_g = [], None, None
    for f in frames:
        b = cv2.resize(f, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
        sm = to_lab(cv2.bilateralFilter(cv2.pyrMeanShiftFiltering(b, sp=max(4, int(18 * s)), sr=28, maxLevel=1), 7, 28, 7))
        e_sm = hold(e_sm, sm); sm = e_sm.copy()
        raw = to_lab(cv2.bilateralFilter(b, 5, 20, 5)); e_g = hold(e_g, raw, thr=5.0, keep=0.35); raw = e_g.copy()
        L0 = sm[..., 0].copy()
        # skin is found by its colour and treated as skin: it keeps its own tone (a face is darker than the white cloth
        # round it and must stay so), its colour is made fuller and warmer, and only its real shadow turns violet.
        # The first test spread a pale, greyish face up into the cream of the marble: a ghost with violet patches
        hue = np.degrees(np.arctan2(sm[..., 2], sm[..., 1])); C = np.hypot(sm[..., 1], sm[..., 2])
        skin0 = cv2.morphologyEx(((hue > 15) & (hue < 82) & (C > 7.0) & (sm[..., 1] > 2.5) & (L0 > 8) & (L0 < 84)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        # what skin encloses (eyes, brows, nostrils, the line of the mouth) belongs to the face: there the film's own picture
        # is kept. The first whole render hatched over every eye socket and the man's eyes were gone
        kc = int(89 * UP / 2) | 1; closed = cv2.morphologyEx(skin0, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kc, kc)))
        hole = cv2.GaussianBlur(((closed > 0) & (skin0 == 0)).astype(np.float32), (0, 0), 2.5)
        # the edge of what counts as a face is made wide and soft: a hard edge across a cheek in shadow showed as a patch
        skin = cv2.GaussianBlur(skin0.astype(np.float32), (0, 0), 6.0 * UP / 2)
        face = np.clip(cv2.GaussianBlur(cv2.dilate(closed, np.ones((int(11 * UP / 2) | 1, int(11 * UP / 2) | 1), np.uint8)).astype(np.float32), (0, 0), 12.0 * UP / 2), 0, 1)
        # on a face the smoothed picture is the film's own, softly blurred, and not the patch-making smoothing used for
        # walls and cloth: on a freckled cheek in close-up that smoothing left brown and pale blotches with wavy edges
        f3 = face[..., None]; sm = sm * (1 - f3) + cv2.GaussianBlur(raw, (0, 0), 2.2 * UP / 2) * f3; L0 = sm[..., 0].copy()
        Lsp = np.interp(L0, q, tgt).astype(np.float32); Lsk = np.clip((L0 - 50.0) * 1.22 + 55.0, 0, 100)
        L = Lsp * (1 - face) + Lsk * face; sm[..., 0] = L
        depth = np.clip((95.0 - L) / 62.0, 0, 1)
        Lq = L * (1 - face) + cv2.GaussianBlur(L, (0, 0), 7.0 * UP / 2) * face        # on a face the steps follow the broad light, not every freckle
        k = int(2 * round(8 * s) + 1); lev = cv2.medianBlur(cv2.medianBlur(np.searchsorted(STEPS_AT, Lq).astype(np.uint8), k), k)
        col = sm.copy(); col[..., 1:] *= (1.12 + 0.30 * face)[..., None]
        # on a face, only the dark side turns violet, and dark means darker than that face's own tone (the skin round it,
        # taken wide), not dark on the picture's scale. Judged on the picture's scale, a dark-skinned face in shade was
        # all 'shadow': Serath's face in the scene's last shot came out violet, and the Hierophant's dull
        sg = 28.0 * UP / 2; Lref = cv2.GaussianBlur(L * skin, (0, 0), sg) / (cv2.GaussianBlur(skin, (0, 0), sg) + 1e-3)
        sk3 = np.maximum(skin, face * 0.85)[..., None]; dsk = np.clip((Lref - 6.0 - L) / 26.0, 0, 1)
        col += ((depth ** 1.5 * SHADE)[..., None] * VIOLET) * (1 - sk3) + ((dsk ** 1.6 * 0.45)[..., None] * VIOLET) * sk3
        col += ((1 - depth) ** 1.5)[..., None] * WARM * (1 - sk3) + np.array([1.5, 3.0, 4.0], np.float32) * sk3
        flat = np.zeros_like(col)
        for i in range(len(STEPS_AT) + 1):
            sel = lev == i
            if sel.any():
                flat[sel] = col[sel].mean(0)
        fl = (FLAT - 0.56 * face)[..., None]; o = flat * fl + col * (1 - fl)      # a face keeps most of its modelling: flat steps on a cheek in close-up read as blotches on the skin
        # where the film's picture is small and exact, its own drawing is kept, in the new colours
        g = np.interp(raw[..., 0], q, tgt).astype(np.float32)
        det = np.abs(cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), 1.3), cv2.CV_32F, ksize=3)); det = cv2.GaussianBlur(det, (0, 0), 5.0)
        det = np.maximum(np.clip((det - 0.5) / 1.0, 0, 1) * 0.7, np.clip(hole * 1.6, 0, 0.92))[..., None]
        gk = g * (1 - face) + np.clip((raw[..., 0] - 50.0) * 1.22 + 55.0, 0, 100) * face
        keepd = raw.copy(); keepd[..., 0] = gk; dp = np.clip((95.0 - gk) / 62.0, 0, 1); keepd[..., 1:] *= (1.12 + 0.30 * face)[..., None]
        dk = np.clip((Lref - 6.0 - gk) / 26.0, 0, 1)
        keepd += ((dp ** 1.5 * SHADE)[..., None] * VIOLET) * (1 - sk3) + ((dk ** 1.6 * 0.25)[..., None] * VIOLET) * sk3
        keepd += ((1 - dp) ** 1.5)[..., None] * WARM * (1 - sk3) + np.array([1.5, 3.0, 4.0], np.float32) * sk3
        o = o * (1 - det) + keepd * det
        m = (lev == 2) & (d < 0.27) & (det[..., 0] < 0.15) & (face < 0.3); o[m, 0] -= 7.0; o[m, 1] += 2.0; o[m, 2] -= 5.0
        m = (lev == 0) & hatch & (face < 0.2); o[m, 0] += 7.0; o[m, 2] -= 4.0          # no dots and no hatching across a face
        gs = cv2.GaussianBlur(g, (0, 0), 1.2); g8 = np.clip(gs * 2.55, 0, 255).astype(np.uint8)
        fine = cv2.Canny(g8, 26, 60) > 0; strong = cv2.dilate((cv2.Canny(g8, 60, 130) > 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(bool)
        ink = np.maximum(fine.astype(np.float32) * 0.6, strong.astype(np.float32))
        ink = np.clip(cv2.GaussianBlur(ink, (0, 0), 0.7) * 1.25, 0, 1)[..., None]
        o = o * (1 - ink) + INK * ink
        res = cv2.GaussianBlur(to_bgr(o), (0, 0), 0.5); res[bars] = 0
        if enc is None:
            out.append(res)
        else:
            enc.stdin.write(res.tobytes())
    if enc is not None:
        enc.stdin.close(); assert enc.wait() == 0
        return f0, len(frames)
    return f0, out


def main():
    a, b, name = (int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else (1443, 2066, 'Q04')
    cap = cv2.VideoCapture(FILM); fps = cap.get(cv2.CAP_PROP_FPS); cap.set(cv2.CAP_PROP_POS_FRAMES, a); F = []
    for _ in range(b - a):
        ok, f = cap.read(); assert ok
        F.append(f)
    g = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (124, 54), interpolation=cv2.INTER_AREA).astype(np.float32) for f in F]
    cuts = [0] + [i for i in range(1, len(F)) if np.abs(g[i] - g[i - 1]).mean() > 12] + [len(F)]
    print('frames %d to %d of the film (%.2f to %.2f s); shots start at' % (a, b, a / fps, b / fps), cuts[:-1])
    os.makedirs(P('out/edits'), exist_ok=True); os.makedirs(P('out/review/style_test'), exist_ok=True)
    jobs = [(F[cuts[i]:cuts[i + 1]], cuts[i], P('out/edits/_style_%s_%05d.mp4' % (name, cuts[i]))) for i in range(len(cuts) - 1)]
    with Pool(min(len(jobs), os.cpu_count() or 2)) as pool:
        done = dict(pool.map(shot, jobs))
    assert sum(done.values()) == len(F), (done, len(F))
    H, W = F[0].shape[0] * UP, F[0].shape[1] * UP
    one, two = P('out/review/style_test/STYLE_%s_scene.mp4' % name), P('out/review/style_test/STYLE_%s_scene_beside.mp4' % name)
    snd = ['-ss', '%.4f' % (a / fps), '-t', '%.4f' % ((b - a) / fps), '-i', FILM]
    def writer(path, h):
        return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{h}', '-r', str(int(fps)), '-i', '-'] + snd +
                                ['-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    w1, w2 = writer(one, H), writer(two, 2 * H + 16); n = 0
    for f0, _, path in jobs:                                              # the shots back in order, one frame at a time
        cap2 = cv2.VideoCapture(path)
        while True:
            ok, r = cap2.read()
            if not ok:
                break
            w1.stdin.write(r.tobytes())
            w2.stdin.write(np.vstack([cv2.resize(F[n], (W, H), interpolation=cv2.INTER_CUBIC), np.zeros((16, W, 3), np.uint8), r]).tobytes()); n += 1
        cap2.release(); os.remove(path)
    for w in (w1, w2):
        w.stdin.close(); assert w.wait() == 0
    assert n == len(F), (n, len(F)); R = [None] * n
    print('wrote', os.path.relpath(one, HERE), 'and', os.path.relpath(two, HERE), '|', n, 'frames', W, 'x', H)


if __name__ == '__main__':
    main()
