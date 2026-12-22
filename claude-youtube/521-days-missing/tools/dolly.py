"""A real camera move through a finished Blender picture: every sample of the picture is put back at its true place in the
set (scenes/depth.py gives the depth), and a second camera films that. The picture is the middle of the move, so either end
is only half the way from it.

No rubber: the picture is cut wherever one thing stands before another. Along each cut the two are taken apart the way a
matte is pulled: how much of each a sample shows follows from the set's own geometry (and from the lens blur of the nearer
thing), so hair, cloth and out-of-focus shoulders keep their own soft edge in front of whatever comes to lie behind them.
What an object hid is filled with the surface behind it: from a second render without the object ("back") where there is one,
else continued under the object as a mirror image.

    frames = Dolly(rgb, depth, meta, move).frame(u)          u = 0..1 along the move -> uint8 HxWx3

move (all through the held point, so the subject stays where it is in the frame):
    "arc": degrees the camera circles the held point from first to last frame (+ : to the right)
    "rise": the same, upward           "dolly": % closer to it (+ : in)          "zoom": % of lens (+ : in)
    "truck": metres sideways without turning          "hold": [x, y] of the frame (0..1), default the centre
    "mid": where in the move the picture itself stands, 0..1 (default .5; 0: the camera starts there and only goes on from it)
    "near": second renders only behind things nearer than this (metres)
    "melt": outlines that are far out of focus are bent, not cut, while the two sides shift apart less than this many times
            their blur (default 3; 0: always cut)
    "wires": things before the sky that are thinner than this (pixels) stay with it: power lines, twigs, tips of grass
    "slats": the view through gaps lower than this (pixels) moves with what stands around the gap: blinds, a fence
    "wall": nothing counts as further away than this (metres): a plain dark backdrop then moves with the last thing before it
    "mirror": what lies nearer than this (metres) moves with what stands there: on a polished floor the reflections of the
            things on it stay under them
    "plain": true where the things stand before nothing but soft light on a wall and a floor (camera level): what they hide is
            then joined across, row by row, from the light on either side
    "calm": beyond this distance (metres) everything is one soft surface without cuts: an out-of-focus background full of small
            things (spindles, leaves) that need not shift against each other
    "frame": a base zoom in % that hides the picture's borders (default: just enough)
"""
import math

import cv2
import numpy as np
from numba import njit, prange

SS = 2                                                       # samples per pixel and axis
REACH = 120                                                   # how far (pixels) the hidden background is continued under an object
CUT = 1.0                                                    # from how many pixels of shift two surfaces are taken apart
SOFT = 1.3                                                   # the picture's own softness at an outline (sigma, samples)


# ---------------------------------------------------------------- the picture taken apart
def cuts(w, px):
    """Where neighbouring samples lie on different surfaces. px = how far (pixels) the picture shifts per unit of 1/depth.
    A cut needs a jump that neither side's own slope explains; a crease or a steep floor is no cut."""
    def one(w):
        d = np.diff(w, axis=1)
        gl, gr = np.zeros_like(d), np.zeros_like(d)
        gl[:, 1:], gr[:, :-1] = d[:, :-1], d[:, 1:]
        return (np.minimum(np.abs(d - gl), np.abs(d - gr)) * px > CUT) & (np.abs(d) * px > CUT)
    return one(w), one(w.T).T                                # between (y,x)-(y,x+1) and between (y,x)-(y+1,x)


@njit(parallel=True, cache=True)
def sides(w, ch, cv):
    """near: this sample stands in front of a neighbour across a cut; far: how much nearer (in 1/depth) the thing in front of it is."""
    h, k = w.shape
    near, far = np.zeros((h, k), np.uint8), np.zeros((h, k), np.float32)
    for y in prange(h):
        for x in range(k):
            for dy, dx, c in ((0, 1, x < k - 1 and ch[y, x]), (0, -1, x > 0 and ch[y, x - 1]), (1, 0, y < h - 1 and cv[y, x]), (-1, 0, y > 0 and cv[y - 1, x])):
                if c:
                    if w[y + dy, x + dx] < w[y, x]: near[y, x] = 1
                    else: far[y, x] = max(far[y, x], w[y + dy, x + dx] - w[y, x])
    return near, far


@njit(parallel=True, cache=True)
def slopes(w, ch, cv, at):
    """The slope of 1/depth at the marked samples, measured over a few samples on that same surface."""
    h, k = w.shape
    gx, gy = np.zeros((h, k), np.float32), np.zeros((h, k), np.float32)
    N = 10
    for y in prange(h):
        for x in range(k):
            if not at[y, x]: continue
            l = r = t = b = 0
            while l < N and x - l > 0 and not ch[y, x - l - 1]: l += 1
            while r < N and x + r < k - 1 and not ch[y, x + r]: r += 1
            while t < N and y - t > 0 and not cv[y - t - 1, x]: t += 1
            while b < N and y + b < h - 1 and not cv[y + b, x]: b += 1
            if l + r >= 3: gx[y, x] = (w[y, x + r] - w[y, x - l]) / (l + r)
            if t + b >= 3: gy[y, x] = (w[y + b, x] - w[y - t, x]) / (t + b)
    return gx, gy


@njit(parallel=True, cache=True)
def shares(w, band, sig, gx, gy, tol):
    """Around every sample of the band, weighted as the picture's softness weighs them: how much belongs to things in front of
    this sample's surface (and how near those are), and how much to things behind it."""
    h, k = w.shape
    fo, fi, wf = np.zeros((h, k), np.float32), np.zeros((h, k), np.float32), np.zeros((h, k), np.float32)
    for y in prange(h):
        for x in range(k):
            if not band[y, x]: continue
            s = sig[y, x]
            R = int(math.ceil(2.6 * s)); st = max(1, R // 6); R = (R // st) * st
            a = b = o = i = 0.0
            for dy in range(-R, R + 1, st):
                yy = min(max(y + dy, 0), h - 1)
                for dx in range(-R, R + 1, st):
                    xx = min(max(x + dx, 0), k - 1)
                    g = math.exp(-(dy * dy + dx * dx) / (2 * s * s))
                    d = w[yy, xx] - w[y, x] - gx[y, x] * dx - gy[y, x] * dy
                    a += g
                    if d > tol and w[yy, xx] > w[y, x]:
                        o += g
                        b += g * w[yy, xx]
                    elif d < -tol and w[yy, xx] < w[y, x]:
                        i += g
            fo[y, x] = o / a
            fi[y, x] = i / a
            if o > 0: wf[y, x] = b / o
    return fo, fi, wf


@njit(parallel=True, cache=True)
def clean(col, w, ok, tol, rounds):
    """Colours along a cut, taken from the same surface a little further in."""
    h, k = w.shape
    col, ok = col.copy(), ok.copy()
    for r in range(rounds):
        o0 = ok.copy()
        got = 0
        for y in prange(h):
            for x in range(k):
                if o0[y, x]: continue
                s0 = s1 = s2 = n = 0.0
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < k and o0[yy, xx] and abs(w[yy, xx] - w[y, x]) < tol:
                            g = 1.0 if dy == 0 or dx == 0 else 0.6
                            s0 += g * col[yy, xx, 0]
                            s1 += g * col[yy, xx, 1]
                            s2 += g * col[yy, xx, 2]
                            n += g
                if n > 0:
                    col[y, x, 0] = s0 / n
                    col[y, x, 1] = s1 / n
                    col[y, x, 2] = s2 / n
                    ok[y, x] = 1
                    got += 1
        if got == 0: break
    return col, ok


@njit(parallel=True, cache=True)
def hidden(w, col, dist, lab, fy, fx, fr, gx, gy, more, each, tol):
    """Behind each object, near its outline: the surface that goes on there, as wide as this outline can uncover it (each * gap
    + more samples). Depth from its slope at the outline, colour as the mirror image of what is seen on the other side of it."""
    h, k = w.shape
    wh, ch, ok = np.zeros((h, k), np.float32), np.zeros((h, k, 3), np.float32), np.zeros((h, k), np.uint8)
    wide = np.zeros((h, k), np.float32)
    for y in prange(h):
        for x in range(k):
            if dist[y, x] == 0 or dist[y, x] > REACH * SS: continue
            j = lab[y, x]
            sy, sx = fy[j], fx[j]
            b = w[sy, sx]
            gap = w[y, x] - b
            if gap < tol or dist[y, x] > each * fr[sy, sx] + more: continue       # not in front of that surface, or never uncovered
            e = gx[sy, sx] * (x - sx) + gy[sy, sx] * (y - sy)
            lim = 0.3 * gap
            v = b + min(max(e, -lim), lim)
            wh[y, x] = max(1e-5, min(v, w[y, x] - 0.25 * gap))
            my, mx = 2 * sy - y, 2 * sx - x
            f = 1.0
            for q in range(6):                                # the mirror point must lie on that surface; else nearer to the outline
                ty, tx = int(sy + (my - sy) * f), int(sx + (mx - sx) * f)
                if 0 <= ty < h and 0 <= tx < k and abs(w[ty, tx] - b) < max(tol, 0.35 * gap): break
                f *= 0.6
            else:
                ty, tx = sy, sx
            ch[y, x, 0] = col[ty, tx, 0]
            ch[y, x, 1] = col[ty, tx, 1]
            ch[y, x, 2] = col[ty, tx, 2]
            ok[y, x] = 1
            wide[y, x] = each * fr[sy, sx]
    return wh, ch, ok, wide


@njit(parallel=True, cache=True)
def across(w, col, lim, ok, pure, R, px):
    """Behind a thin thing (a blade of grass, a cable, a spindle) one can look across: in the direction in which both sides agree
    best, their colour and depth are joined. So a straight edge behind it stays straight. ok: where that is asked for; the other
    side: the first pure sample whose 1/depth is under lim."""
    h, k = w.shape
    c, v, got = np.zeros((h, k, 3), np.float32), np.zeros((h, k), np.float32), np.zeros((h, k), np.uint8)
    for y in prange(h):
        for x in range(k):
            if not ok[y, x]: continue
            top, best = lim[y, x], 1e9
            for dy, dx, step in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 1.41), (1, -1, 1.41), (1, 2, 2.24), (1, -2, 2.24), (2, 1, 2.24), (2, -1, 2.24), (1, 4, 4.12), (1, -4, 4.12)):
                n, a, b = int(R / step), 0, 0
                for r in range(1, n + 1):
                    yy, xx = y - r * dy, x - r * dx
                    if yy < 0 or yy >= h or xx < 0 or xx >= k: break
                    if w[yy, xx] < top and pure[yy, xx]:
                        a = r
                        break
                if a == 0: continue
                for r in range(1, n + 1 - a):
                    yy, xx = y + r * dy, x + r * dx
                    if yy < 0 or yy >= h or xx < 0 or xx >= k: break
                    if w[yy, xx] < top and pure[yy, xx]:
                        b = r
                        break
                if b == 0: continue
                p, q, e, f = y - a * dy, x - a * dx, y + b * dy, x + b * dx
                if px * abs(w[p, q] - w[e, f]) > 3 + 0.08 * (a + b) * step + 0.25 * px * max(0.0, w[y, x] - max(w[p, q], w[e, f])): continue      # a rim and the wall far behind it do not belong together
                s = 1.2 * (a + b) * step + (0.0 if dy == 0 or dx == 0 else 18.0) + 6 * px * abs(w[p, q] - w[e, f])
                for i in range(3): s += abs(col[p, q, i] - col[e, f, i])
                if s < best:
                    best = s; g = a / (a + b)
                    for i in range(3): c[y, x, i] = col[p, q, i] * (1 - g) + col[e, f, i] * g
                    v[y, x] = w[p, q] * (1 - g) + w[e, f] * g; got[y, x] = 1
    return c, v, got > 0


def calmed(c, known, m, n=11):
    """The middle value of the known samples around each one of m (what is not known is given the nearest known colour first)."""
    _, lab = cv2.distanceTransformWithLabels((~known).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    y, x = np.nonzero(known); at = np.zeros(int(lab.max()) + 1, np.int64); at[lab[y, x]] = y * c.shape[1] + x
    full = c.reshape(-1, 3)[at[lab]]
    return cv2.medianBlur(np.clip(full + .5, 0, 255).astype(np.uint8), n)[m]


def nearest(m, lean=(1, 1)):
    """For every sample: how far the next marked one is, and which (its number in the two lists of places).
    lean (3, 1): a camera that goes sideways uncovers sideways, so a step up or down counts three times as far."""
    a, b = lean; h, k = m.shape
    M = np.ones((h * a, k * b), np.uint8); M[a // 2::a, b // 2::b] = ~m
    d, lab = cv2.distanceTransformWithLabels(M, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    d, lab = d[a // 2::a, b // 2::b].copy(), lab[a // 2::a, b // 2::b].copy()
    y, x = np.nonzero(m)
    fy, fx = np.zeros(int(lab.max()) + 1, np.int32), np.zeros(int(lab.max()) + 1, np.int32)
    fy[lab[y, x]], fx[lab[y, x]] = y, x
    return d, lab, fy, fx


def haze(a, sig):
    """A Gaussian blur; a wide one is made on a smaller copy (the same to the eye, many times faster)."""
    k = max(1, int(sig / 2.4)); h, w = a.shape[:2]
    if k == 1: return cv2.GaussianBlur(a, (0, 0), sig)
    q = cv2.GaussianBlur(cv2.resize(a, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA), (0, 0), sig / k)
    return cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR)


def glue(W, px, slim=60):
    """A narrow slot with nothing behind it (the dark gap between a wall and a ceiling) stays with the surfaces around it; a real
    sky stays far away. W: 1/depth; slim: how wide a slot may be, in pixels."""
    void = W * px < 1.5
    if not void.any() or void.all(): return W
    n = int(slim * SS) | 1; k = 8                             # is it wide? asked on a small copy
    small = cv2.resize(void.astype(np.float32), None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
    broad = cv2.morphologyEx((small > .6).astype(np.uint8), cv2.MORPH_OPEN, np.ones((n // k + 1,) * 2, np.uint8))
    broad = cv2.resize(cv2.dilate(broad, np.ones((3, 3), np.uint8)), W.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0
    slot = void & ~broad
    if not slot.any(): return W
    V = np.where(void, 1e3, W).astype(np.float32)
    far = cv2.resize(cv2.erode(cv2.resize(cv2.erode(V, np.ones((k, k), np.uint8)), None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_NEAREST), np.ones((n // k * 2 + 1,) * 2, np.uint8)), W.shape[::-1], interpolation=cv2.INTER_NEAREST)
    ground = ~void & (W * px < far * px + 10)                 # the surfaces the slot lies between, not something that stands before it
    if not ground.any(): return W
    _, lab, fy, fx = nearest(ground)
    return np.where(slot, W[fy[lab], fx[lab]], W).astype(np.float32)


def wires(W, px, slim):
    """What stands before the sky and is thinner than `slim` pixels goes with the sky: a power line is narrower than a sample
    can show, so taken apart it breaks into beads, and nobody sees that it does not shift."""
    void = W * px < 1.5
    if not void.any() or void.all(): return W
    n = max(3, int(slim * SS) | 1); solid = (~void).astype(np.uint8)
    thick = cv2.morphologyEx(solid, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))
    thin = (solid > 0) & (cv2.dilate(thick, np.ones((3, 3), np.uint8)) == 0)
    return np.where(thin, np.float32(np.median(W[void])), W)


def slats(W, px):
    """Blinds, a fence: whatever shows in gaps lower than px pixels moves with what stands above and below the gap. Otherwise
    every slat is an outline of its own, and what the camera uncovers behind a head is a comb of tiny pieces."""
    return cv2.morphologyEx(W, cv2.MORPH_CLOSE, np.ones((2 * int(round(px * SS / 2)) + 1, 1), np.uint8))


def mane(W, cov):
    """The loose strands at the edge of hair: a ray hits one of them here and there and the wall between them. Wherever hair shows
    at all, the place belongs to the head. cov: how much of each sample is hair (scenes/hair_layer.py). Returns the new 1/depth
    and where the wall is seen between strands."""
    solid = cov > .5
    if not solid.any(): return W, np.zeros_like(solid)
    _, lab, fy, fx = nearest(solid); top = cv2.dilate(W, np.ones((7, 7), np.uint8))[fy, fx][lab]
    past = (cov > .04) & (W * 1.05 < top)                     # the ray went past the strands to something clearly further away
    if not past.any(): return W, past
    return np.where(past, top, W).astype(np.float32), (cv2.dilate(past.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & (cov > .04)


def settle(c, ok, d):
    """The continued background grows a little softer the further it lies behind the object: no specks where mirror images meet."""
    o, m = c.copy(), ok.astype(np.float32)
    for sig, at in ((1.2, 0.0), (3.0, 10.0), (6.0, 28.0)):
        n = haze(m, sig); b = haze(c * m[..., None], sig) / np.maximum(n, 1e-3)[..., None]
        k = np.clip((d - at) / 10 + (1.0 if at == 0 else 0.0), 0, 1).astype(np.float32)[..., None]
        o = o * (1 - k) + b * k
        if sig == 3.0: out = b
    return np.where((ok > 0)[..., None], o, out)             # beyond its border the colours run on: a tile's edge never mixes with black


def spread(v, m, sig):
    """v known where m, made smooth and carried outward from there."""
    m = m.astype(np.float32)
    n = haze(m, sig)
    a = haze(v * (m if v.ndim == 2 else m[..., None]), sig)
    return a / np.maximum(n if v.ndim == 2 else n[..., None], 1e-4), n


def cells(w, ok, ch, cv, px, top=32):
    """The surfaces as flat tiles, large where the surface is flat, one sample small along a cut. Rows: x, y, size, four 1/depths."""
    h, k = w.shape
    H, K = -(-h // top) * top, -(-k // top) * top
    W = np.pad(w, ((0, H - h), (0, K - k)), mode="edge"); O = np.pad(ok.astype(bool), ((0, H - h), (0, K - k)))
    Ch = np.zeros((H, K), bool); Ch[:h, :k - 1] = ch
    Cv = np.zeros((H, K), bool); Cv[:h - 1, :k] = cv
    done, out, s = np.zeros((H, K), bool), [], top
    while s >= 1:
        by, bx = H // s, K // s
        B = lambda a: a.reshape(by, s, bx, s).transpose(0, 2, 1, 3)
        b, free = B(W), ~B(done)[:, :, 0, 0]
        if s > 1:
            full = B(O).all((2, 3))
            inner = ~(B(Ch)[:, :, :, :-1].any((2, 3)) | B(Cv)[:, :, :-1, :].any((2, 3)))
            u = np.linspace(0, 1, s, dtype=np.float32)
            a00, a01, a10, a11 = b[:, :, 0, 0], b[:, :, 0, -1], b[:, :, -1, 0], b[:, :, -1, -1]
            top_, bot = a00[..., None] + (a01 - a00)[..., None] * u, a10[..., None] + (a11 - a10)[..., None] * u
            flat = top_[:, :, None, :] * (1 - u)[None, None, :, None] + bot[:, :, None, :] * u[None, None, :, None]
            take = free & full & inner & (np.abs(b - flat).max((2, 3)) * px < 0.12)
            i = np.nonzero(take)
            q = [v[i] for v in (a00, a01, a10, a11)]
            r = 0.5 / (s - 1)                                 # out to the tile's own borders, half a sample further
            ex = lambda p0, p1: (p0 - (p1 - p0) * r, p1 + (p1 - p0) * r)
            l0, r0 = ex(q[0], q[1]); l1, r1 = ex(q[2], q[3])
            c00, c10 = ex(l0, l1); c01, c11 = ex(r0, r1)
            out.append(np.stack([i[1] * s, i[0] * s, np.full(len(i[0]), s), c00, c01, c10, c11], 1).astype(np.float32))
            m = np.zeros_like(done); B(m)[:] = take[:, :, None, None]; done |= m
        else:
            out.append(singles(W, free & O, O, Ch, Cv))
        s //= 2
    return np.concatenate(out)


def singles(W, take, O, Ch, Cv):
    """One tile per marked sample, tilted like its own surface."""
    H, K = W.shape
    y, x = np.nonzero(take)
    x1, y1 = np.minimum(x + 1, K - 1), np.minimum(y + 1, H - 1)
    l = np.where((x > 0) & ~Ch[y, x - 1] & O[y, x - 1], W[y, x] - W[y, x - 1], np.nan)
    r = np.where((x < K - 1) & ~Ch[y, x] & O[y, x1], W[y, x1] - W[y, x], np.nan)
    t = np.where((y > 0) & ~Cv[y - 1, x] & O[y - 1, x], W[y, x] - W[y - 1, x], np.nan)
    b = np.where((y < H - 1) & ~Cv[y, x] & O[y1, x], W[y1, x] - W[y, x], np.nan)
    def pick(p, q):
        p, q = np.where(np.isnan(p), q, p), np.where(np.isnan(q), p, q)
        return np.nan_to_num(np.where(np.abs(p) < np.abs(q), p, q)) * 0.5
    gx, gy, c = pick(l, r), pick(t, b), W[y, x]
    return np.stack([x, y, np.ones(len(x)), c - gx - gy, c + gx - gy, c - gx + gy, c + gx + gy], 1).astype(np.float32)


# ---------------------------------------------------------------- the second camera
VERT = """#version 450
layout(location=0) in vec3 cell; layout(location=1) in vec4 w4;
uniform vec2 size; uniform float f, f1; uniform vec3 T; uniform mat3 R; uniform float far;
out vec3 P; flat out vec4 box; out float near_;
void main(){
  vec2 at, k=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);
  float w=k.y<.5?(k.x<.5?w4.x:w4.y):(k.x<.5?w4.z:w4.w);
  vec2 e=(k-.5)*(.10/cell.z); float gx=mix(w4.y-w4.x,w4.w-w4.z,k.y), gy=mix(w4.z-w4.x,w4.w-w4.y,k.x);
  w=max(1e-6,w+gx*e.x+gy*e.y);                                                       // tiles overlap by a hair: no pin holes
  at=cell.xy+(k+e)*cell.z; box=vec4(cell.xy,cell.xy+cell.z);
  if(cell.x<=0.&&k.x<.5) at.x-=EDGE; if(cell.y<=0.&&k.y<.5) at.y-=EDGE;            // the picture's borders are stretched out
  if(cell.x+cell.z>=size.x&&k.x>.5) at.x+=EDGE; if(cell.y+cell.z>=size.y&&k.y>.5) at.y+=EDGE;
  P=vec3((at-size*.5)/f,1.)/w;                                                      // right, down, forward from the first camera
  vec3 Q=R*(P-T);
  near_=1./Q.z;
  gl_Position=vec4(Q.x*2.*f1/size.x,-Q.y*2.*f1/size.y,Q.z*(1.-2.*NEAR/(far+NEAR))-NEAR,Q.z);
}"""
FRAG = """#version 450
in vec3 P; flat in vec4 box; in float near_; uniform sampler2D pic; uniform vec2 size; uniform float f; uniform int kind;
layout(location=0) out vec4 o; layout(location=1) out float w;
void main(){
  w=near_; vec2 at=P.xy/P.z*f+size*.5;                                                // the sample of the picture that shows this place
  if(kind==2){o=vec4(texture(pic,clamp(at,vec2(.5),size-.5)/size).rgb,1.);return;}    // a map laid over the picture
  bool one=box.z-box.x<1.5;                                                           // a tile carries only the colours of its own samples: next
  vec2 p=clamp(clamp(at,box.xy+.5,box.zw-.5),vec2(.5),size-.5);                       // to it may lie another surface
  o=one?texelFetch(pic,ivec2(p),0):texture(pic,p/size);
  if(kind==0) o.a=1.; else o.rgb*=o.a;
}"""
FULL = """#version 450
void main(){vec2 k=vec2(gl_VertexID&1,(gl_VertexID>>1)&1); gl_Position=vec4(k*4.-1.,0.,1.);}"""
JOIN = """#version 450
uniform sampler2D front, back; out vec4 o;                                            // soft front over what lies behind; 2x2 samples to a pixel
void main(){
  ivec2 p=ivec2(gl_FragCoord.xy)*2; vec4 s=vec4(0.);
  for(int i=0;i<4;i++){ivec2 q=p+ivec2(i&1,i>>1); vec4 f=texelFetch(front,q,0), b=texelFetch(back,q,0); s+=f+(1.-f.a)*b;}
  o=s.a>.01?vec4(s.rgb/s.a,1.):vec4(0.);
}"""


def inv(z): return np.where(np.isfinite(z) & (z < 1e6) & (z > 0), 1 / np.maximum(z, 1e-4), 1e-6).astype(np.float32)


DOT_V = """#version 450
layout(location=0) in vec2 p; layout(location=1) in vec4 c; uniform vec2 size; out vec4 col;
void main(){col=c; gl_Position=vec4((p+.5)/size*2.-1.,0.,1.); gl_PointSize=1.;}"""
DOT_F = """#version 450
in vec4 col; layout(location=0) out vec4 o; void main(){o=col;}"""


@njit(cache=True)
def slits(w, a, y, x, R, tol, out):
    """For each suspected sample: the two nearer surfaces on either side of it (four directions), and the mean of their colours."""
    h, k = w.shape
    n = 0
    for i in range(len(y)):
        yy, xx, best = y[i], x[i], w[y[i], x[i]] + tol
        hit = False
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            p = q = 0
            for r in range(1, R + 1):
                if p == 0 and 0 <= yy - r * dy < h and 0 <= xx - r * dx < k and w[yy - r * dy, xx - r * dx] > best: p = r
                if q == 0 and 0 <= yy + r * dy < h and 0 <= xx + r * dx < k and w[yy + r * dy, xx + r * dx] > best: q = r
            if p and q and p + q <= R + 1:
                best = min(w[yy - p * dy, xx - p * dx], w[yy + q * dy, xx + q * dx])
                for c in range(4): out[n, 2 + c] = (float(a[yy - p * dy, xx - p * dx, c]) * q + float(a[yy + q * dy, xx + q * dx, c]) * p) / (p + q) / 255
                hit = True
        if hit:
            out[n, 0], out[n, 1] = xx, yy
            n += 1
    return n


class Dolly:
    KEEP = False

    def __init__(s, rgb, z, meta, move, gl=None, first=None, back=None, soft=SOFT):
        """first: another Dolly whose camera this one shares (the same place with a word or a lamp added).
        back: from back(): a second render that starts behind the nearest things, its depth, and where it holds."""
        import moderngl
        h, w = rgb.shape[:2]
        size = (w * SS, h * SS)
        W = s.place(z, meta, move, first); px = s.px
        assert (s.h, s.w) == (h, w), (z.shape, rgb.shape)
        if back is None and move.get("plain"): back = plain(rgb, z, move)
        big = cv2.resize(rgb, size, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)

        # how soft each outline is: the picture's own softness and the lens blur of the thing in front
        blur = lambda W: s.lens(W, meta)
        for again in (True, False):
            ch, cv = cuts(W, px)
            near, fr = sides(W, ch, cv)
            if not near.any(): near[0, 0] = 1                  # one plain surface: nothing to take apart
            _, lab, fy, fx = nearest(near > 0)
            sig = np.sqrt(soft ** 2 + np.minimum(blur(W[fy, fx]), 60) ** 2)[lab].astype(np.float32)
            away = cv2.distanceTransform(((near > 0) | (fr > 0) == 0).astype(np.uint8), cv2.DIST_L2, 5)
            band = away < 2.6 * sig + 1
            most = float(sig[band].max())
            gx, gy = slopes(W, ch, cv, band.astype(np.uint8))
            fo, fi, wf = shares(W, band.astype(np.uint8), sig, gx, gy, 1.0 / px)
            if again:                                          # pin holes seen through hair and weave belong to what surrounds them
                m = band & (fo > .7)
                W = np.where(m, wf, W)
        rim = s.rim is not None and s.rim.any()
        if rim:                                                # loose strands fade out as they thin out: they need no outline of their own
            fi = np.where(s.rim, 1 - np.clip(1.6 * s.cov, 0, 1), fi); fo = np.where(s.rim[fy, fx][lab], 0, fo); band = band | s.rim

        # clean colours on either side, then what lies hidden: one layer for narrow gaps, one for wider, one for the widest
        tol = 0.9 / px                                         # nearer than this in 1/depth: the same surface
        pure = away > 2.6 * sig + 5                            # past the faint ring that sharpening leaves along an outline
        ridge = (away >= cv2.dilate(away, np.ones((3, 3), np.uint8)) - 1e-3) & (away > 1.2 * sig)      # the middle line of a narrow strip is as pure as that strip gets
        col, done = clean(big, W, (pure | ridge).astype(np.uint8), tol, int(min(90, 3.2 * most + 16)))
        farside = cv2.distanceTransform((fr == 0).astype(np.uint8), cv2.DIST_L2, 5) < cv2.distanceTransform((near == 0).astype(np.uint8), cv2.DIST_L2, 5)
        m = band & farside & ~pure                                 # beside a blurred outline: joined across the blur and the thing
        c2, _, thin = across(W, big, W + 1.5 / px, m, pure, 96, px); col[thin] = c2[thin]; done[thin] = 1
        if thin.any(): col[thin] = calmed(col, thin | (done > 0) | pure, thin)                      # single samples that took another direction
        layers, full = [], np.ones_like(W, bool)
        gap = fr * px; Y, X = np.arange(W.shape[0], dtype=np.int32)[:, None], np.arange(W.shape[1], dtype=np.int32)[None]
        sky = W * px < 1.5                                     # nothing there, or so far away that it stands still: a layer of its own
        for lo, hi, far in ((.45, 4, False), (4, 16, False), (16, 1e9, False), (.45, 1e9, True)):
            m = (gap >= lo) & (gap < hi) & (sky == far)
            if not m.any(): continue
            d, lab, fy, fx = nearest(m, s.lean)
            wh, chid, ok, wide = hidden(W, col, d, lab, fy, fx, fr, gx, gy, 3 * most + 3, 1.3 * SS * px, 0.45 / px)
            c2, w2, thin = across(W, col, .5 * (W + wh), ok, full, 60, px)
            if thin.any(): c2[thin] = calmed(c2, thin, thin)
            chid[thin], wh[thin] = c2[thin], np.minimum(w2, W - .25 * (W - wh))[thin]
            dy, dx = np.abs(fy[lab] - Y), np.abs(fx[lab] - X)
            beside = dy <= 1 + dx // 4 if s.lean[0] > 1 else dx <= 1 + dy // 4 if s.lean[1] > 1 else True
            for l in layers: l[2][(ok > 0) & ((d <= l[3]) | (d <= l[4] + 2) & beside)] = 0      # beside the outline of something further back, that is what appears
            wh = np.where(ok > 0, spread(wh, ok, 2.5)[0], 0).astype(np.float32)
            layers.append([wh, settle(chid, ok, d), ok, d, wide])
        if rim:                                                # through loose strands one sees the wall, not more hair
            for l in layers: l[2][s.rim & (l[0] * 1.05 > W)] = 0
        behind = same = None
        if back is not None:
            bp, bz, bs = back
            wb = inv(bz)
            if move.get("wall"): wb = np.maximum(wb, np.float32(1 / move["wall"]))
            wb = np.where(bz > 0, glue(wb, px), 1e-6).astype(np.float32); bp = cv2.resize(bp, size, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
            m = (bs > 0) & (W * bs > 1) & (wb < W - 0.45 / px)  # what stands here is nearer than the place that render starts from
            both = (bz > 0) & ~m & (np.abs(wb - W) < tol) & (cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) > 2.6 * most + 6)
            if both.sum() > 500 and not move.get("plain"):
                off, n1 = spread(big - bp, both, 24.0); far_, _ = spread(big - bp, both, 90.0)
                bp += np.clip(np.where((n1 > .01)[..., None], off, far_), -24, 24)
            same = (bz > 0) & ~m & (np.abs(wb - W) < tol)      # where the picture shows what the second render shows
            wb = np.where(m, wb, 0).astype(np.float32)
            for l in layers:                                   # the mirrored ground stays well below it (tiles are not exact), for its own outlines;
                k = m & (l[2] > 0) & (l[0] * bs < 1.03)        # what stands between the two (a chair behind a man) keeps its place before it
                l[0][k] = np.maximum(np.minimum(l[0][k], wb[k] - 1.5 / px), 1e-6)
            d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
            layers.append([wb, np.where(m[..., None], bp, 0).astype(np.float32), m.astype(np.uint8), d, None]); behind = len(layers) - 1

        # the matte along every outline: inside it the front grows thin, outside it the front reaches over what lies behind
        base, alpha = big.copy(), np.ones_like(W)
        under, some = np.zeros_like(col), np.zeros(W.shape, bool)
        for wh, chid, ok, d, _ in layers:                       # the nearest layer that holds is what shows through
            m = (ok > 0) & ~some; under[m] = chid[m]; some |= m
        inn = band & (fi > .02) & (some | s.rim if rim else some)
        a = 1 - fi[inn]
        F = (big[inn] - (1 - a)[:, None] * under[inn]) / np.maximum(a, .35)[:, None]
        lim = 26 + 60 * a[:, None]
        base[inn] = col[inn] + np.clip(F - col[inn], -lim, lim); alpha[inn] = a
        if rim: base[inn & s.rim] = big[inn & s.rim]
        out = band & (fo > .02)
        Ff, n1 = spread(col, (near > 0) | (inn & (done > 0)), 2.0)
        far_, _ = spread(col, near > 0, max(6.0, 1.2 * most))
        Ff = np.where((n1 > .02)[..., None], Ff, far_)
        m = ~pure & farside & ~inn & (done > 0)                    # the far side of an outline: clean, without the front's soft edge
        base[m] = col[m]
        if same is not None: m = same & ~inn if move.get("plain") else m & same; base[m] = bp[m]      # better: from the render in which nothing stands before it
        wo = np.zeros_like(W); wo[out] = wf[out]
        wo = np.where(out, spread(wo, out, 1.5)[0], 0).astype(np.float32)

        s.seen = dict(W=W, ch=ch, cv=cv, col=col, base=base, done=done, layers=layers, sig=sig, fo=fo, fi=fi, wf=wf, wo=wo, Ff=Ff, alpha=alpha, away=away) if s.KEEP else None      # for looking into a flaw
        Ch, Cv = np.pad(ch, ((0, 0), (0, 1))), np.pad(cv, ((0, 1), (0, 0)))
        sets = []
        for i, (wh, chid, ok, d, _) in enumerate(layers):
            lap = (d <= 3) & (ok == 0) & (d > 0) | (d == 0) & (ok == 0) & (gap > 0)
            if i == behind: lap = (cv2.dilate(ok, np.ones((7, 7), np.uint8)) > 0) & (ok == 0)
            if rim: lap &= ~s.rim                              # behind loose strands it would be seen
            wh[lap] = W[lap] * 0.9995; chid[lap] = base[lap]; ok[lap] = 1     # it starts a little before the outline, a hair behind what is seen
            c = cuts(np.where(ok > 0, wh, 0), px)
            sets.append((f"back{i}", cells(wh, ok > 0, *c, px)))
        sets += [("base", cells(W, ~inn, ch, cv, px)), ("edge", singles(W, inn, full, Ch, Cv)), ("over", singles(wo, out, out, ~full, ~full))]
        reach = max([float(l[3][l[2] > 0].max()) for l in layers if (l[2] > 0).any()] or [0])
        s.info = dict(tiles={n: len(a) for n, a in sets}, reach=reach / SS, px=round(px, 1), pivot=round(s.zp, 3), soft=round(most, 1))
        s.c = gl or moderngl.create_standalone_context(backend="egl")
        far_m = 4.0 / max(1e-6, float(np.percentile(W[W > 2e-6], 0.1))) if (W > 2e-6).any() else 1000.0
        s.p = s.c.program(vertex_shader=VERT.replace("EDGE", "640.").replace("NEAR", "0.02"), fragment_shader=FRAG)
        s.p["size"] = size; s.p["f"] = s.f; s.p["far"] = far_m
        tex = lambda rgb, a: s.c.texture(size, 4, np.dstack([np.clip(rgb + .5, 0, 255).astype(np.uint8), np.clip(a * 255 + .5, 0, 255).astype(np.uint8)]).tobytes())
        t0, t2 = tex(base, alpha), tex(Ff, np.where(out, fo, 0))
        s.t = dict(base=t0, edge=t0, over=t2, **{f"back{i}": tex(l[1], alpha * 0 + 1) for i, l in enumerate(layers)})
        for t in s.t.values(): t.repeat_x = t.repeat_y = False
        s.v = {n: (s.c.vertex_array(s.p, [(s.c.buffer(a.tobytes()), "3f 4f /i", 0, 1)]), len(a)) for n, a in sets if len(a)}
        buf = lambda: s.c.framebuffer([s.c.texture(size, 4), s.c.texture(size, 1, dtype="f4")], s.c.depth_renderbuffer(size))
        s.dot = s.c.program(vertex_shader=DOT_V, fragment_shader=DOT_F); s.dot["size"] = size
        s.dots = s.c.buffer(reserve=24 * 400000, dynamic=True); s.dv = s.c.vertex_array(s.dot, [(s.dots, "2f 4f", 0, 1)])
        s.behind, s.front, s.out = buf(), buf(), s.c.framebuffer([s.c.texture((w, h), 4)])
        s.j = s.c.program(vertex_shader=FULL, fragment_shader=JOIN); s.jv = s.c.vertex_array(s.j, [])
        s.j["front"] = 0; s.j["back"] = 1
        s.zoom = first.zoom if first else s.cover(W) if move.get("frame") is None else 1 + move["frame"] / 100

    def place(s, z, meta, move, first=None):
        """Lens, held point and how far things shift; returns 1/depth with pin holes (seen through hair and weave) closed."""
        s.h, s.w = z.shape[0] // SS, z.shape[1] // SS
        s.f = meta["lens_mm"] / meta["sensor_mm"] * s.w * SS   # focal length in samples
        s.move = move
        W = inv(z)
        if move.get("wall"): W = np.maximum(W, np.float32(1 / move["wall"]))
        if move.get("mirror"): W = np.minimum(W, np.float32(1 / move["mirror"]))
        if move.get("slats"): W = slats(W, move["slats"])
        hx, hy = move.get("hold", [0.5, 0.5])
        yy, xx = int(np.clip(hy, 0, 1) * (s.h * SS - 1)), int(np.clip(hx, 0, 1) * (s.w * SS - 1))
        s.zp = float(move.get("depth") or 1 / np.median(W[max(0, yy - 8):yy + 9, max(0, xx - 8):xx + 9]))
        s.pivot = np.array([(xx + .5 - s.w * SS / 2) / s.f, (yy + .5 - s.h * SS / 2) / s.f, 1.0]) * s.zp
        if first: s.zp, s.pivot = first.zp, first.pivot
        s.px = float(s.f / SS * max(max(np.linalg.norm(s.pose(u)[1]) for u in (0.0, 1.0)), 1e-6))     # pixels a point at 1 m shifts, at most
        s.rim = s.cov = None
        if meta.get("hair"):
            cov = cv2.imread(meta["hair"], cv2.IMREAD_UNCHANGED)[:, :, 2].astype(np.float32); s.cov = np.clip(cv2.resize(cov / 62000, W.shape[::-1], interpolation=cv2.INTER_LINEAR), 0, 1)
            W, s.rim = mane(W, s.cov)
        if move.get("wires"): W = wires(W, s.px, move["wires"])
        if move.get("calm"):
            m = (W < 1 / move["calm"]) & (W * s.px > 1.5)
            if m.any(): W = np.where(m, np.minimum(spread(W, m, 50.0)[0], 1 / move["calm"]), W).astype(np.float32)
        t = np.abs(s.pose(1.0)[1]); t = t + t[2] * np.array([.12, .07, 0])                  # which way things shift: sideways, up and down, or both
        s.lean = (3, 1) if t[0] > 2 * t[1] and t[0] > .35 * t[2] else (1, 3) if t[1] > 2 * t[0] and t[1] > .35 * t[2] else (1, 1)
        shut = cv2.morphologyEx(W, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        n, lab, st, _ = cv2.connectedComponentsWithStats(((shut - W) * s.px > 0.45).astype(np.uint8), connectivity=8)
        small = st[:, cv2.CC_STAT_AREA] < 90; small[0] = False
        for a, b, d in ((lab[:, :-1], lab[:, 1:], np.diff(W, axis=1)), (lab[:-1], lab[1:], np.diff(W, axis=0))):
            goes_on = (a != b) & (np.abs(d) * s.px < 0.45)     # the same surface goes on beside the spot: an open notch, no pin hole
            small[a[goes_on]] = False; small[b[goes_on]] = False
        W = glue(np.where(small[lab], shut, W).astype(np.float32), s.px)
        ground = cv2.morphologyEx(W, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))); tip = (W - ground) * s.px
        W = np.where((tip > .2) & (tip < 2.5), ground, W).astype(np.float32)      # lashes, a pen on the table: thin, and hardly shifting against their ground
        for _ in range(2):                                     # hair and weave: many small steps close together become one soft surface
            ch, cv = cuts(W, s.px); c = np.zeros(W.shape, bool); c[:, :-1] |= ch; c[:-1] |= cv
            fuzz = cv2.dilate((cv2.GaussianBlur(c.astype(np.float32), (0, 0), 5) > .24).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0     # one outline alone gives .08 to .12
            y, x = np.nonzero(fuzz)
            if not len(y): break
            y0, y1, x0, x1 = max(0, y.min() - 20), y.max() + 20, max(0, x.min() - 20), x.max() + 20
            soft = cv2.bilateralFilter(W[y0:y1, x0:x1] * s.px, 15, 5.0, 5.0) / s.px
            W[y0:y1, x0:x1] = np.where(fuzz[y0:y1, x0:x1], soft, W[y0:y1, x0:x1])
        return s.melt(W, meta, much=float(move.get("melt", 3))).astype(np.float32)

    def lens(s, W, meta):
        """How far the lens spreads a point at this distance (sigma, samples)."""
        if not (meta.get("blur") and meta.get("focus_m") and meta.get("fstop")): return np.zeros_like(W)
        fl, zf = meta["lens_mm"] / 1000, meta["focus_m"]
        return fl * fl / meta["fstop"] / max(zf - fl, 1e-3) / (meta["sensor_mm"] / 1000) * s.w * SS / 4 * np.abs(1 - zf * W)

    def melt(s, W, meta, least=6.0, much=3.0):
        """Far out of focus an outline is wider than what the camera uncovers behind it: there the picture is bent, not cut,
        and no torn corner can show. least: the lens blur (sigma, samples) from which this holds; much: how many times that
        blur the two surfaces may shift apart."""
        blur = np.minimum(s.lens(W, meta), 60).astype(np.float32)
        if not (blur > least).any(): return W
        disk = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)
        for _ in range(3):                                       # small steps that are left where several outlines meet go in the next round
            ch, cv = cuts(W, s.px); near, fr = sides(W, ch, cv)
            front = np.where(fr > 0, np.minimum(s.lens(W + fr, meta), 60), 0).astype(np.float32)      # the far sample learns how soft the thing in front of it is
            seam = (fr > 0) & (front > least) & (fr * s.px * SS < much * front)
            if not seam.any(): break
            d, lab, fy, fx = nearest(seam)
            q = haze(front[fy, fx][lab], 12)                     # how wide, and how far away: both run on smoothly from outline to outline
            top = np.where(seam, W + fr, 0).astype(np.float32); k = 8; h, w = W.shape
            small = cv2.dilate(top, np.ones((k, k), np.uint8))[::k, ::k]
            top = cv2.resize(cv2.dilate(small, disk(max(1, int(3 * front[seam].max() / k)))), (w, h), interpolation=cv2.INTER_LINEAR)
            own = np.clip((top * 1.25 + 0.45 / s.px - W) / np.maximum(top * .20, 1e-6), 0, 1)      # something that stands further forward keeps its outline
            t = np.clip(3 - d / np.maximum(q, 1), 0, 1); t = t * t * (3 - 2 * t) * own * own * (3 - 2 * own)
            y, x = np.nonzero(t)
            if not len(y): break
            g = 150; box = np.s_[max(0, y.min() - g):y.max() + g, max(0, x.min() - g):x.max() + g]
            Wb, ob, lq = W[box], own[box] > 0, np.log2(np.clip(q[box], 6, 48) / 6)
            soft = np.zeros_like(Wb)
            for i, r in enumerate((6, 12, 24, 48)):              # as wide a bend as the outline is soft: between two of these four
                f = np.clip(1 - np.abs(lq - i), 0, 1)
                if f.any(): soft += f * spread(np.where(ob, Wb, 0), ob, float(r))[0]
            W = W.copy(); W[box] = Wb + (soft - Wb) * t[box]
        return W

    def pose(s, u):
        """Rotation (first camera -> second), place of the second camera, lens factor at u."""
        m = s.move; k = u - m.get("mid", 0.5)
        a, b = math.radians(m.get("arc", 0) * k), math.radians(m.get("rise", 0) * k)
        d = s.zp * (1 - m.get("dolly", 0) / 100 * k)
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        # turn about the vertical (down) axis, then about the right axis, all around the held point
        Ry = np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]]); Rx = np.array([[1, 0, 0], [0, cb, sb], [0, -sb, cb]])
        R = Rx @ Ry
        q = s.pivot * (d / s.zp)                               # where the held point lies, seen from the second camera
        T = s.pivot - R.T @ q
        T = T + np.array([m.get("truck", 0) * k, 0, 0])
        return R, T, 1 + m.get("zoom", 0) / 100 * k

    def points(s, u, xy, z):
        """Where places of the picture (pixels from its top left corner) that lie z metres from the first camera are in the frame at u."""
        R, T, l = s.pose(u); mid, z = np.array([s.w, s.h]) / 2, np.asarray(z, np.float64)[:, None]
        P = np.concatenate([(np.asarray(xy, np.float64) - mid) * SS / s.f, np.ones((len(z), 1))], 1) * z
        Q = (P - T) @ R.T
        return Q[:, :2] / Q[:, 2:] * s.f * l * s.zoom / SS + mid

    def cover(s, W):
        """The base zoom that keeps the picture's own borders out of the frame, for all but their nearest 6 percent."""
        H, K = W.shape
        y, x = np.linspace(0, H - 1, 60).astype(int), np.linspace(0, K - 1, 100).astype(int)
        need = [1.0]
        for u in (0.0, 0.5, 1.0):
            R, T, l = s.pose(u)
            for yy, xx, ax in ((y, 0 * y, 0), (y, 0 * y + K - 1, 0), (0 * x, x, 1), (0 * x + H - 1, x, 1)):
                P = np.stack([(xx + .5 - K / 2) / s.f, (yy + .5 - H / 2) / s.f, np.ones(len(xx))], 1) / W[yy, xx][:, None]
                Q = (P - T) @ R.T
                X, Y = Q[:, 0] / Q[:, 2] * s.f * l / (K / 2), Q[:, 1] / Q[:, 2] * s.f * l / (H / 2)
                side, along = (X, Y) if ax == 0 else (Y, X)
                i = np.abs(along) < 1.05
                if i.any(): need.append(float(np.percentile(1 / np.maximum(np.abs(side[i]), .5), 94)))
        return min(max(need) * 1.002, 1.14)

    def close(s, fb, R=4):
        """Hairline cracks between depth steps (hair, folds, weave): a slit up to R samples wide with nearer surfaces on both sides."""
        import moderngl
        H, K = s.h * SS, s.w * SS
        w = np.frombuffer(fb.read(components=1, attachment=1, dtype="f4"), np.float32).reshape(H, K)
        y, x = np.nonzero(close_(w, R, 0.6 / s.px))
        s.cracks = len(y)
        if not len(y): return
        a = np.frombuffer(fb.read(components=4), np.uint8).reshape(H, K, 4)
        y, x = y[:400000], x[:400000]; o = np.zeros((len(y), 6), np.float32); n = slits(w, a, y, x, R, 0.6 / s.px, o)
        if n: s.dots.write(o[:n].tobytes()); fb.use(); s.dv.render(moderngl.POINTS, vertices=n)

    def map(s, u, k):
        """A map drawn on the picture (HxWx1, 0..2, any size), seen from the same moving camera: HxWx1 in the frame."""
        h, w = k.shape[:2]
        t = s.c.texture((w, h), 4, np.repeat(np.clip(k * 127.5 + .5, 0, 255).astype(np.uint8), 4, 2).tobytes())
        t.repeat_x = t.repeat_y = False
        a = s.frame(u, pic=t)
        t.release()
        return a[:, :, :1].astype(np.float32) / 127.5

    def frame(s, u, pic=None):
        import moderngl
        R, T, l = s.pose(u)
        s.c.enable(moderngl.DEPTH_TEST); s.c.disable(moderngl.CULL_FACE); s.c.disable(moderngl.BLEND)
        s.p["R"].write(R.T.astype("f4").tobytes()); s.p["T"] = tuple(float(v) for v in T); s.p["f1"] = s.f * l * s.zoom
        s.p["pic"] = 0
        for fb, soft in ((s.behind, False), (s.front, True)):
            fb.use(); s.c.clear(0, 0, 0, 0)
            for n, (v, many) in s.v.items():
                if n in ("edge", "over") and not soft: continue
                s.p["kind"] = 2 if pic else 1 if n in ("edge", "over") else 0
                (pic or s.t[n]).use(0); v.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=many)
        s.c.disable(moderngl.DEPTH_TEST)
        if not pic:
            for fb in (s.behind, s.front): s.close(fb)
        s.out.use()
        s.front.color_attachments[0].use(0); s.behind.color_attachments[0].use(1); s.jv.render(moderngl.TRIANGLE_STRIP, vertices=4)
        a = np.frombuffer(s.out.read(components=4), np.uint8).reshape(s.h, s.w, 4)[::-1]
        hole = a[:, :, 3] == 0
        s.holes = int(hole.sum())
        return plug(a[:, :, :3].copy(), hole) if s.holes else a[:, :, :3].copy()


def close_(w, R, tol):
    k = np.ones((2 * (R // 2) + 1,) * 2, np.uint8)
    return cv2.erode(cv2.dilate(w, k), k) - w > tol


def plug(rgb, hole):
    """Pin holes between tiles: the mean of their neighbours."""
    ok = (~hole).astype(np.float32)
    for _ in range(12):
        if ok.all(): break
        n = cv2.blur(ok, (3, 3)); c = cv2.blur(rgb.astype(np.float32) * ok[..., None], (3, 3))
        m = (ok == 0) & (n > 0)
        rgb[m] = (c[m] / n[m][:, None] + .5).astype(np.uint8); ok[m] = 1
    return rgb


def strips(z, meta, move, least=20, margin=40):
    """Where near things uncover more than `least` pixels of what lies behind them. For each second render: its box in the
    picture (0..1) and the distance (metres along the camera's axis) from which it has to start, so that it begins behind the
    near thing and before everything that shows beside it."""
    s = Dolly.__new__(Dolly); W = s.place(z, meta, move); px = s.px
    ch, cv = cuts(W, px); near, fr = sides(W, ch, cv); m = (fr * px >= least) & (W > 2e-6)      # behind some things there is nothing at all
    if not m.any(): return []
    d, lab, fy, fx = nearest(m, s.lean); gx, gy = slopes(W, ch, cv, m.astype(np.uint8))
    wh, _, ok, _ = hidden(W, np.zeros(W.shape + (3,), np.float32), d, lab, fy, fx, fr, gx, gy, 12, 1.3 * SS * px, 0.45 / px)
    y, x = np.nonzero(ok)
    zn, zf = 1 / W[y, x], 1 / wh[y, x]
    left, out = zn < move.get("near", 1e9), []                           # "near": only behind what stands nearer than this (metres)
    grid = np.exp(np.linspace(np.log(max(.05, zn.min())), np.log(zn.max() * 1.6), 160)) if len(y) else []
    while left.sum() > .003 * W.size and len(out) < 2:                     # the distance that lies between front and back for most of what is left
        n = [int((left & (zn * 1.03 < c) & (c < zf * .97)).sum()) for c in grid]
        i = int(np.argmax(n))
        if n[i] < .003 * W.size: break
        same = np.nonzero(np.array(n) > .97 * n[i])[0]; same = same[np.abs(same - i) < 12]; c = float(grid[same[len(same) // 2]])
        k = left & (zn * 1.03 < c) & (c < zf * .97)
        x0, x1 = np.percentile(x[k], (.2, 99.8)); y0, y1 = np.percentile(y[k], (.2, 99.8)); g = margin * SS; H, K = W.shape
        out.append(dict(start=round(c, 3), area=round(float(k.sum() / W.size), 4), box=[round(float(v), 4) for v in (max(0, x0 - g) / K, max(0, y0 - g) / H, min(K, x1 + g) / K, min(H, y1 + g) / H)]))
        left &= ~k
    return out


def bared(stage_dir, cam, move, margin=70):
    """"hide" in a move (a pattern for names): things like grass before a wall, too thin and too many to be looked behind one by
    one. The place is rendered once more without them (scenes/depth.py has made its depth already): the part that differs."""
    from pathlib import Path
    z, z0 = depth(Path(stage_dir), cam), depth(Path(stage_dir), f"{cam}.back0")
    y, x = np.nonzero(np.abs(inv(z) - inv(z0)) > .01 * inv(z0)); H, K = z.shape; g = margin * SS
    return [dict(start=0, hide=move["hide"], area=round(len(y) / z.size, 4), box=[round(float(v), 4) for v in (max(0, x.min() - g) / K, max(0, y.min() - g) / H, min(K, x.max() + g) / K, min(H, y.max() + g) / H)])] if len(y) else []


def back(stage_dir, cam, z, move={}):
    """The second renders of a camera (scenes/depth.py --moves), put together: picture (RGB), depth, and from where each was
    started. Starting just behind a near thing, such a render also cuts open whatever reaches through that distance: close to
    the camera one looks under the floor. So a surface in it counts only if the finished picture (z) shows the same surface
    beside the near thing."""
    import json
    from pathlib import Path
    d = Path(stage_dir); f = d / f"{cam}.back.json"
    if not f.exists(): return None
    bp = bz = bs = None
    for o in sorted(json.loads(f.read_text())["strips"], key=lambda o: o["start"]):
        pic = cv2.cvtColor(cv2.imread(str(d / f"{cam}.back{o['n']}.png")), cv2.COLOR_BGR2RGB); zz = depth(d, f"{cam}.back{o['n']}")
        if bp is None: bp, bz, bs = np.zeros_like(pic), np.zeros_like(zz), np.zeros_like(zz)
        H, K = zz.shape; x0, y0, x1, y1 = (int(round(v * n)) for v, n in zip(o["box"], (K, H, K, H)))
        e = 10; q = np.s_[y0 + e * (y0 > 0):y1 - e * (y1 < H), x0 + e * (x0 > 0):x1 - e * (x1 < K)]      # scaling and sharpening have touched the border of the part
        if o.get("hide"):                                                                      # the same place without some things: all of it holds
            w, w0 = inv(z), inv(zz); m = np.zeros(zz.shape, bool); m[q] = zz[q] > 0; m &= bs == 0
            bz[m], bs[m] = zz[m], (1 / np.sqrt(np.maximum(w, w0) * np.maximum(w0, 1e-6)))[m]
            half = cv2.resize(m.astype(np.uint8), (pic.shape[1], pic.shape[0]), interpolation=cv2.INTER_NEAREST) > 0; bp[half] = pic[half]
            continue
        w, W = inv(zz[q]), inv(z[q])
        if move.get("slats"):                                                                  # before the pieces are told apart: slats and gaps are one
            w, W = slats(w, move["slats"]), slats(W, move["slats"]); zz = zz.copy(); zz[q] = np.where(w > 2e-6, 1 / w, 0)
        ok = zz[q] > o["start"]; h, k = w.shape
        joined = lambda a, b: np.abs(a - b) <= .012 * np.maximum(a, b)
        g = np.zeros((2 * h - 1, 2 * k - 1), np.uint8); g[::2, ::2] = ok                      # samples, and between them the links that hold
        g[::2, 1::2] = ok[:, 1:] & ok[:, :-1] & joined(w[:, 1:], w[:, :-1]); g[1::2, ::2] = ok[1:] & ok[:-1] & joined(w[1:], w[:-1])
        n, lab = cv2.connectedComponents(g, connectivity=4); lab = lab[::2, ::2]
        same = ok & (np.abs(w - W) <= np.maximum(.015 * W, 2e-6)); keep = np.bincount(lab[same], minlength=n) >= 40; keep[0] = False
        m = np.zeros(zz.shape, bool); m[q] = keep[lab]; m &= (bs == 0) | (bs <= np.where(z > 0, z, 1e9))       # where two overlap: the first that starts behind what the picture shows
        bz[m], bs[m] = zz[m], o["start"]
        half = cv2.resize(m.astype(np.uint8), (pic.shape[1], pic.shape[0]), interpolation=cv2.INTER_NEAREST) > 0; bp[half] = pic[half]
    return bp, bz, bs


def beyond(z, bare, z0, back=None):
    """A picture with something added that stands in the set (letters on the road, a thread): what it hides is the same picture
    without it. bare, z0, back: that picture, its depth and its own second renders. Returned in the form of back()."""
    w, w0 = inv(z), inv(z0); m = w > np.maximum(w0 * 1.015, w0 + 2e-6)
    bp, bz, bs = [a.copy() for a in back] if back is not None else (np.zeros_like(bare), np.zeros_like(z0), np.zeros_like(z0))
    m &= bs == 0
    bz[m], bs[m] = z0[m], 1 / np.sqrt(w[m] * np.maximum(w0[m], 1e-6))
    half = cv2.resize(cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)), (bp.shape[1], bp.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    bp[half] = bare[half]
    return bp, bz, bs


def plain(rgb, z, move):
    """The empty place behind the things in a picture whose wall and floor carry nothing but soft light: along a row of a level
    camera the distance is the same everywhere, so whatever is nearer than its row stands before it. The light is carried
    across from both sides. Returned in the form of back()."""
    w = inv(z)
    if move.get("wall"): w = np.maximum(w, np.float32(1 / move["wall"]))
    if move.get("mirror"): w = np.minimum(w, np.float32(1 / move["mirror"]))
    row = np.minimum(cv2.medianBlur(np.percentile(w[:, ::4], 12, axis=1).astype(np.float32)[:, None], 5)[:, 0], w.max())[:, None]
    m = cv2.morphologyEx((w > row * 1.03).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); h, k = rgb.shape[:2]
    glow = 36                                                # the light around an edge goes with the thing (pixels)
    hole = cv2.resize(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * glow * SS + 1,) * 2)), (k, h), interpolation=cv2.INTER_NEAREST) > 0
    a = rgb.astype(np.float32); out = a.copy()
    near = np.where(hole[..., None], 0, a); g = (~hole).astype(np.float32)          # each side: the mean of the last pixels before the hole
    mean = lambda v: cv2.GaussianBlur(v, (0, 0), sigmaX=9, sigmaY=2.2, borderType=cv2.BORDER_REPLICATE)
    side = mean(near) / np.maximum(mean(g), 1e-3)[..., None]
    for y in np.nonzero(hole.any(1))[0]:
        e = np.diff(np.r_[0, hole[y].astype(np.int8), 0]); starts, ends = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]
        for i, j in zip(starts, ends):
            l, r = side[y, i - 1] if i > 0 else None, side[y, j] if j < k else None
            l, r = r if l is None else l, l if r is None else r
            if l is None: continue
            u = ((np.arange(i, j) - i + .5) / (j - i))[:, None]; u = u * u * (3 - 2 * u); out[y, i:j] = l * (1 - u) + r * u
    f = np.clip(cv2.distanceTransform(hole.astype(np.uint8), cv2.DIST_L2, 5) / 18, 0, 1)[..., None]
    soft = a + (cv2.GaussianBlur(out, (0, 0), sigmaX=5, sigmaY=3) - a) * f * f * (3 - 2 * f)
    return np.clip(soft + .5, 0, 255).astype(np.uint8), np.broadcast_to(1 / row, w.shape).astype(np.float32), 1 / np.sqrt(w * row)


def flat(z, quad):
    """Distances of the four corners of something flat (a screen, a page): its plane, from the depth inside the corners,
    so that a pen or an edge lying before it does not count. quad: pixels of the picture, in order around."""
    q = np.asarray(quad, np.float64) * SS; mid = q.mean(0); inner = mid + (q - mid) * .92
    a, b = [v.ravel() for v in np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 60))]
    xy = ((1 - a) * (1 - b))[:, None] * inner[0] + (a * (1 - b))[:, None] * inner[1] + (a * b)[:, None] * inner[2] + ((1 - a) * b)[:, None] * inner[3]
    x, y = np.clip(xy[:, 0].astype(int), 0, z.shape[1] - 1), np.clip(xy[:, 1].astype(int), 0, z.shape[0] - 1)
    A, w, ok = np.c_[xy, np.ones(len(xy))], inv(z)[y, x].astype(np.float64), np.ones(len(xy), bool)
    for _ in range(4):
        k = np.linalg.lstsq(A[ok], w[ok], rcond=None)[0]; r = np.abs(A @ k - w)
        ok = r <= max(3 * np.median(r[ok]), 1e-6)
    return 1 / (np.c_[q, np.ones(4)] @ k)


def depth(d, name):
    """A depth pass as metres; the big file from Blender is kept as 1/depth in half precision (a few MB, 0.04 pixels at most)."""
    npz, raw = d / f"{name}.depth.npz", d / f".{name}.depth.exr"
    if raw.exists():
        z = exr(raw)[0]; np.savez_compressed(npz, w=np.where(z > 0, inv(z), 0).astype(np.float16)); raw.unlink()
    a = np.load(npz)
    if "w" not in a: return a["z"]
    w = a["w"].astype(np.float32); return np.where(w > 0, 1 / np.maximum(w, 1e-6), 0)


def exr(path):
    import OpenEXR
    ch = {n: c for part in OpenEXR.File(str(path)).parts for n, c in part.channels.items()}
    return next(c.pixels for n, c in ch.items() if ".Depth" in n), next((c.pixels for n, c in ch.items() if "Object Index" in n or "IndexOB" in n), None)


def load(stage_dir, cam):
    import json
    from pathlib import Path
    d = Path(stage_dir)
    meta = json.load(open(d / f"{cam}.depth.json"))
    if (d / f"{cam}.hair.png").exists(): meta["hair"] = str(d / f"{cam}.hair.png")
    return depth(d, cam), meta


if __name__ == "__main__":                                   # python tools/dolly.py strips STAGE_DIR CAM 'JSON move' -> JSON
    import json, sys
    if sys.argv[1] == "strips":
        d, cam, move = sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
        print("STRIPS " + json.dumps(bared(d, cam, move) if move.get("hide") else strips(*load(d, cam), move)))
