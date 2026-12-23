"""v2-07-11 after its render: the string goes through the glass without a dot of light, and each sheet has one fine edge.   glass.py IN.mp4 OUT.mp4 [--still f,f OUT.jpg]
Both are the shader's own terms (lines_rooms.glsl, pane()): with camera and glass known for every frame they are taken out again in linear light, under the inverse of gl.finish."""
import subprocess, sys
import cv2, numpy as np
import layers as Y, shots_lines as SL
from gl import FPS
W, H, RW = 1920, 1080, float(__import__("re").search(r"RW +([.\d]+)", (SL.HERE / "shaders/lines_rooms.glsl").read_text()).group(1))
SIG = np.array([1., .27, .018], np.float32); xx, yy = np.meshgrid(np.arange(W, dtype=np.float32) + .5, np.arange(H, dtype=np.float32) + .5)
# gl.finish as curves: T maps light to its shoulder, S the last contrast
_L = np.concatenate([[0], np.geomspace(1e-5, 40, 4000)]); _T = _L * (1 + _L / 9) / (1 + _L * .82); _r = np.linspace(0, 1, 4001); _s = _r + .22 * (_r * _r * (3 - 2 * _r) - _r); LUM, L2 = np.array([.2126, .7152, .0722], np.float32), np.array([.299, .587, .114], np.float32); TINT = np.array([.022, 0, -.026], np.float32)


def undo(im, vig):
    r = im.astype(np.float32) / 255 / vig[..., None]; l = r @ L2; r = np.interp(np.clip(r - (l[..., None] - .5) * TINT, 0, 1), _s, _r).astype(np.float32) ** 2.2; t = r @ LUM; return r * (np.interp(t, _T, _L) / np.maximum(t, 1e-7))[..., None].astype(np.float32)


def redo(a, vig):
    L = a @ LUM + 1e-6; T = L * (1 + L / 9) / (1 + L * .82); r = np.clip(a * (T / L)[..., None], 0, 1) ** (1 / 2.2); r = r + .22 * (r * r * (3 - 2 * r) - r); return (r + ((r @ L2)[..., None] - .5) * TINT) * vig[..., None] * 255


class Glass:
    def __init__(s, frames):
        s.C = SL.Call(frames / FPS); s.pS = np.array([(q["w"] / 2, q["w"] * 9 / 32) for q in s.C.g])

    def plane(s, cam, i, t):
        """Every pixel's place on sheet i, and how many pixels a metre has there."""
        c, X, N = s.C.axes(i, t); m = cam.eye - c; qx, qy = (xx / W * 2 - 1) * (W / H), 1 - yy / H * 2; d = [cam.f[k] * cam.lens + cam.r[k] * qx + cam.u[k] * qy for k in range(3)]; dn = d[0] * N[0] + d[1] * N[1] + d[2] * N[2]; k = -(m @ N) / np.where(np.abs(dn) < 1e-6, 1e-6, dn)
        px = m @ X + k * (d[0] * X[0] + d[1] * X[1] + d[2] * X[2]); pz = m[2] + k * d[2]; z = k * cam.lens; ok = (k > 0) & (dn > 0); return np.where(ok, px, 1e3).astype(np.float32), np.where(ok, pz, 1e3).astype(np.float32), z

    def frame(s, im, n):
        t = n / FPS; C = s.C; cam = C.view(t); d = ((xx / W - .5) ** 2 * 1.1 + (yy / H - .5) ** 2) * 2; vig = 1 - .20 * SL.ss(.0, .5, t) * d ** 1.2; a = undo(im, vig); b = a.copy(); D = np.zeros((H, W), np.float32); ax = [C.axes(k, t) for k in range(3)]; S1, k1 = SL.thread(C.line1(t), 260); h1 = C.light(t, S1[-1, 3], 9., SL.thread(C.line2(t), 420)[1])[0]; focus, ap = C.focus(t, cam)
        # the string itself stays as it is: only the light around it goes
        P = np.c_[S1[:, :3], np.ones(len(S1))] @ cam.mat(W / H).T; q = np.c_[(P[:, 0] / P[:, 3] * .5 + .5) * W, (.5 - P[:, 1] / P[:, 3] * .5) * H]; m = np.full((H, W), 255, np.uint8); cv2.polylines(m, [np.round(q * 16).astype(np.int32)], False, 0, 1, cv2.LINE_8, 4); far = cv2.distanceTransform(m, cv2.DIST_L2, 5); free = s.free(cam, t)
        for i, last in ((1, False), (0, True)):
            c, X, N = ax[i]
            if (cam.eye - c) @ N > -.03: continue
            v = (S1[:, :3] - c) @ N; ks = np.nonzero((v[:-1] <= 0) != (v[1:] <= 0))[0]
            for j in (ks[::-1] if last else ks):
                u = v[j] / (v[j] - v[j + 1]); w = (S1[j, :3] - c) * (1 - u) + (S1[j + 1, :3] - c) * u; p = float(w @ X)
                if abs(p) >= s.pS[i, 0] or abs(w[2]) >= s.pS[i, 1]: continue
                arc = S1[j, 3] * (1 - u) + S1[j + 1, 3] * u; amp = float(SL.ss(arc - .05, arc + .10, h1)); u1, v1, z = s.plane(cam, i, t); z0 = float((c + X * p + np.array([0, 0, 1.]) * w[2] - cam.eye) @ cam.f); r = (u1 - p) ** 2 + (v1 - w[2]) ** 2; on = np.clip((s.pS[i, 0] - np.abs(u1)) * 200, 0, 1) * np.clip((s.pS[i, 1] - np.abs(v1)) * 200, 0, 1)
                rad = C.RAD * cam.lens * H / 2 / z0; keep = 1 - np.exp(-(np.maximum(far - rad * .6, 0) / (rad * 2.6)) ** 2); D += amp * on * free * (np.exp(-r / .0024) * .50 + .11 * np.exp(-r / .016) + .015 * np.exp(-r / .10)) * (.18 + .82 * keep); break
        if D.max() > .002:
            y0, y1 = np.nonzero((D > .0008).any(1))[0][[0, -1]]; x0, x1 = np.nonzero((D > .0008).any(0))[0][[0, -1]]; c = np.s_[y0:y1 + 1, x0:x1 + 1]; calm = undo(cv2.GaussianBlur(im[c], (0, 0), 1.7), vig[c]); w = (np.clip(D[c] / .02, 0, 1) * np.clip((far[c] - 5) / 5, 0, 1))[..., None]; q = b[c] * (1 - w) + calm * w
            less = np.maximum(q - D[c][..., None] * SIG, q * .20) / np.maximum(q, 1e-6); b[c] = b[c] * less
        # one fine edge in place of two
        g = SL.ss(3.08, 3.50, t); front = np.ones((H, W), np.float32)
        for i in (0, 1, 2):
            c, X, N = ax[i]
            if (cam.eye - c) @ N > -.03: continue
            u1, v1, z = s.plane(cam, i, t); hx, hz = s.pS[i] + RW; qx, qz = np.abs(u1) - hx + .075, np.abs(v1) - hz + .075; e = -(np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - .075) / RW; near = np.abs(e - .5) < 6; mine = front.copy()
            if i < 2: front *= (e < -.35).astype(np.float32) if t < 2.2 else 1 - np.clip((e + .8) * 2, 0, 1).astype(np.float32)
            if i < 2 or g <= 0 or not near.any(): continue
            zc = np.clip(z, .3, 60); pxw = np.clip(RW * cam.lens * H / 2 / zc, .5, 400); so = np.hypot(ap * np.abs(1 / focus - 1 / zc) * H * .5, .55) / pxw; so = np.minimum(so, 3)          # the lens's blur in widths of the edge
            soft = lambda m0, w0, h0: h0 * w0 / np.sqrt(w0 * w0 + 2 * so * so) * np.exp(-(e - m0) ** 2 / (w0 * w0 + 2 * so * so)); step = lambda x0: .5 * (1 + np.tanh((e - x0) / (.05 + 1.2 * so))); flat = .60 * (step(0.) - step(1.)); old = flat + soft(.18, .12, 3.0) + soft(.86, .09, 1.9); new = .34 * (step(0.) - step(1.)) + soft(.18, .12, .55) + soft(.86, .09, 1.9)
            gain = (new + .30) / (old + .30); b *= (1 + (np.where(near, gain, 1) - 1) * g * free * (mine if i == 2 else 1))[..., None]
        return im, a, b, vig

    def free(s, cam, t):
        """1 where nothing hangs before the glass: not on the prints, not on the string that carries them."""
        m = np.full((H, W), 255, np.uint8); M = cam.mat(W / H).T
        for q in (s.C.print_(k, t) for k in range(3)):
            if not q[5]: continue
            w, h = q[1] + q[3], q[1] * s.C.asp + q[3]; P = np.array([[*(q[0] + q[2][:, 0] * a * w + q[2][:, 1] * b * h), 1.] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) @ M
            if (P[:, 3] > .05).all(): cv2.fillConvexPoly(m, np.round(np.c_[(P[:, 0] / P[:, 3] * .5 + .5) * W, (.5 - P[:, 1] / P[:, 3] * .5) * H] * 16).astype(np.int32), 0, cv2.LINE_AA, 4)
        if t > s.C.FL[0]:
            S2, k2 = SL.thread(s.C.line2(t), 420); P = np.c_[S2[:, :3], np.ones(len(S2))] @ M; j = np.nonzero(P[:, 3] < .3)[0]; P = P[j[-1] + 1:] if len(j) else P; q = np.c_[(P[:, 0] / P[:, 3] * .5 + .5) * W, (.5 - P[:, 1] / P[:, 3] * .5) * H]; z = float(np.median(P[:, 3])) if len(P) else 5.
            if len(q) > 1: cv2.polylines(m, [np.round(np.clip(q, -4000, 6000) * 16).astype(np.int32)], False, 0, max(3, int(3.2 * s.C.RAD * cam.lens * H / z)), cv2.LINE_AA, 4)
        return cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255


def out(s, im, n):
    im, a, b, vig = s.frame(im, n); x, y = redo(a, vig), redo(b, vig); r = im.astype(np.float32) + (y - x); return np.clip(r + .5, 0, 255).astype(np.uint8)      # only the difference is laid on: the rest of the picture stays bit for bit


if __name__ == "__main__":
    s = Glass(128)
    if "--still" in sys.argv:
        i = sys.argv.index("--still"); want = [int(v) for v in sys.argv[i + 1].split(",")]; o = []
        for n, im in Y.frames(sys.argv[1]):
            if n in want: q = out(s, im, n); o.append(np.hstack([im, q])); print(n, "changed by more than 2:", round(100 * float((np.abs(q.astype(int) - im).max(2) > 2).mean()), 2), "%", flush=True)
            if n == want[-1]: break
        np.save(sys.argv[i + 2], np.stack(o)); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "11", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sys.argv[2]], stdin=subprocess.PIPE)
    for n, im in Y.frames(sys.argv[1]): ff.stdin.write(out(s, im, n).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
