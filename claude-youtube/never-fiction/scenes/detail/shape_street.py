"""The outlines of drive_night: paving that rocks a little and has lost a corner here and there, kerbs knocked by tyres, garden
walls with open ends closed, flaked bricks and a wavering coping, hedges between two clippings, the dish's cable."""
import math

import numpy as np

from detail import shape_tools as t
from detail.shape_tools import N3, Eyes, bite, block, flake, objects, onto_box, onto_quad, points, put, rng, world


def paving(eyes):
    """Flags lie flat but not in one plane. Near the camera their arrises are worn and a corner is missing now and then: what
    shows there is the bed of the joints, 4 or 5 mm down."""
    from drive_night_street import lane
    for ob in objects("flags"):
        e, rs = t.Edit(ob), rng("drive_night", ob.name)
        k = e.of(12)
        P, ids = e.stack(k, 12)
        mid = P.mean(1)
        rock = rs.normal(0, 0.0010, (len(k), 2))
        odd = rs.uniform(size=len(k)) < 0.11
        rock[odd] = rs.choice((-1, 1), (odd.sum(), 2)) * rs.uniform(0.0012, 0.0024, (odd.sum(), 2))
        half = np.abs(P[:, :4] - mid[:, None]).max(1)[:, :2]
        q = P - mid[:, None]
        dz = (q[..., 0] / half[:, None, 0] * rock[:, None, 0] + q[..., 1] / half[:, None, 1] * rock[:, None, 1])
        P[..., 2] += dz + np.clip(rs.normal(0, 0.0006, len(k)), -0.0012, 0.0012)[:, None]
        s = eyes.scale(mid)
        # seen from the title's camera, and the same in every other: one flag by the garden has gone down, three corners are off
        first = Eyes("drive_night", "title")
        xy, near1 = first.screen(mid), first.scale(mid)
        whole = (half.min(1) > 0.25) & (xy[:, 1] < 0.97)
        row = np.abs(lane(*mid[:, :2].T)[1])
        g = whole & (row > np.median(row)) & (near1 > 0.2) & (xy[:, 0] > 0.22) & (xy[:, 0] < 0.42)
        low, chips = [], {}
        for i in np.where(g)[0][np.argsort(np.abs(xy[g, 0] - 0.33))][:1]:
            tip = np.array((0.0006, -0.0009))                                              # the low lamp and the low camera make three times as much of it
            P[i, :, 2] -= 0.0036 + q[i, :, 0] / half[i, 0] * tip[0] + q[i, :, 1] / half[i, 1] * tip[1]
            low.append((i, 0.0048))
        for want in ((0.44, 0.90), (0.58, 0.84), (0.68, 0.93)):
            at = first.screen(P[:, :4].reshape(-1, 3)).reshape(-1, 4, 2)
            d = np.linalg.norm((at - want) * (1.0, 0.56), axis=2)
            d[~whole | np.isin(np.arange(len(k)), list(chips) + [i for i, _ in low])] = 9
            i, j = np.unravel_index(np.nanargmin(d), d.shape)
            chips[int(i)] = (int(j), rs.uniform(0.055, 0.085))
        bed([(P[i, :4, :2], d) for i, d in low], eyes)
        e.V[ids] = P
        near = np.where(s > 0.20)[0]
        tops, _ = t.slabs_back(P[near])
        for n, (i, top) in enumerate(zip(near, tops)):
            H = np.array((np.linalg.norm(top[1] - top[0]), np.linalg.norm(top[3] - top[0]), 0.05)) / 2
            fine = np.clip(3.0 / s[i] / 1000, 0.005, 0.014)
            cuts = []
            for sx in (-1, 1):
                for sy in (-1, 1):
                    a, d = rs.uniform(), rs.uniform(0.010, 0.024)
                    gone = chips.get(int(i), (None, 0))
                    if gone[0] is not None and (sx, sy) == ((-1, -1), (1, -1), (1, 1), (-1, 1))[gone[0]]:
                        a, d = 0.0, gone[1]
                    if a < 0.10:
                        w = np.array((sx * rs.uniform(0.6, 1.5), sy, 0.35))
                        w /= np.linalg.norm(w)
                        cuts.append(flake(np.array((sx * H[0], sy * H[1], H[2])) - w * d * 0.72, w, 0.0035, n * 5 + sx, 45.0))
            for ax in (0, 1):
                for sg in (-1, 1):
                    if rs.uniform() < 0.20:                                                # a shell off the arris, where a trolley or a spade has caught it
                        c = np.array((0.0, 0.0, H[2] + 0.003))
                        c[ax], c[1 - ax] = sg * (H[ax] + 0.004), rs.uniform(-0.8, 0.8) * H[1 - ax]
                        rad = np.full(3, rs.uniform(0.012, 0.024))
                        rad[1 - ax] *= rs.uniform(1.3, 2.4)
                        rad[2] = 0.012
                        cuts.append(bite(c, rad, 0.14, n * 7 + ax))
            V, Q = block(H, 0.0022, fine, 0.075, 0.075, cuts, 0.0009, n)
            e.gone[i] = True
            e.add(onto_quad(V, H, top), Q, e.mat[i], like=i)
        e.done()


def bed(low, eyes):
    """The earth in the joints: washed out in one place, grown up with moss to the brim in the next, and down where a flag has sunk."""
    for ob in objects("joint_bed"):
        V = points(ob)
        G = V.reshape(-1, 3, 3)
        if eyes.scale(G[:, 1]).max() < 0.05 or len(G) != 420:
            continue
        a, b = np.linspace(0, 419, 419 * 5 + 1), np.concatenate([np.linspace(0, 1, 9), np.linspace(1, 2, 9)[1:]])
        i, j = np.minimum(a.astype(int), 418), np.minimum(b.astype(int), 1)
        f, g = (a - i)[:, None, None], (b - j)[None, :, None]
        W = ((G[i][:, j] * (1 - f) + G[i + 1][:, j] * f) * (1 - g) + (G[i][:, j + 1] * (1 - f) + G[i + 1][:, j + 1] * f) * g).reshape(-1, 3)
        flat = W * (1, 1, 0)
        W[:, 2] += np.clip(N3.sum(flat, 2.3, 3) * 0.0075 - 0.0012, -0.0070, 0.0032)
        for q, d in low:
            u, v = q[1] - q[0], q[3] - q[0]
            lu, lv = np.linalg.norm(u), np.linalg.norm(v)
            x, y = np.abs((W[:, :2] - q.mean(0)) @ u / lu) - lu / 2, np.abs((W[:, :2] - q.mean(0)) @ v / lv) - lv / 2
            W[:, 2] -= d * (1 - t.smooth(0.0, 0.10, np.maximum(x, y)))
        F = t.grid(len(a), len(b))
        me = ob.data
        want = me.polygons[0].normal.z
        if np.cross(W[F[0, 1]] - W[F[0, 0]], W[F[0, 3]] - W[F[0, 0]])[2] * want < 0:
            F = F[:, ::-1]
        ob.data = t.build(me.name, W, F.ravel(), np.arange(len(F)) * 4, np.zeros(len(F), int), list(me.materials), None, None, None)


def kerbs(eyes):
    """Kerbstones near the camera: the arris towards the road is rounded by a century of tyres, with a shell or two knocked out."""
    from drive_night_street import lane
    for ob in objects("kerbs"):
        e, rs = t.Edit(ob), rng("drive_night", ob.name)
        k = e.of(12)
        P, ids = e.stack(k, 12)
        sink = np.where(rs.uniform(size=len(k)) < 0.14, -rs.uniform(0.002, 0.006, len(k)), np.clip(rs.normal(0, 0.0010, len(k)), -0.002, 0.002))
        P[..., 2] += sink[:, None]
        e.V[ids] = P
        s = eyes.scale(P.mean(1))
        near = np.where(s > 0.14)[0]
        tops, _ = t.slabs_back(P[near])
        for n, (i, top) in enumerate(zip(near, tops)):
            H = np.array((np.linalg.norm(top[1] - top[0]), np.linalg.norm(top[3] - top[0]), 0.22)) / 2
            lat = np.abs(lane(*top[:, :2].T)[1])
            front = -1.0 if lat[0] + lat[1] < lat[2] + lat[3] else 1.0
            cuts = []
            for _ in range(rs.choice((0, 1, 1, 2, 3))):
                a = rs.uniform(0.014, 0.036)
                cuts.append(bite((rs.uniform(-0.92, 0.92) * H[0], front * (H[1] + 0.003), H[2] + 0.002), (a * rs.uniform(1.0, 2.2), a * 0.62, a * 0.55), 0.16, n * 3 + len(cuts)))
            for sx in (-1, 1):
                if rs.uniform() < 0.16:
                    w = np.array((sx * rs.uniform(0.7, 1.3), front, rs.uniform(0.5, 1.1)))
                    w /= np.linalg.norm(w)
                    cuts.append(flake(np.array((sx * H[0], front * H[1], H[2])) - w * rs.uniform(0.016, 0.040), w, 0.004, n + sx, 40.0))
            fine = np.clip(3.0 / s[i] / 1000, 0.006, 0.016)
            V, Q = block(H, 0.012 + 0.006 * rs.uniform(), fine, 0.045, min(0.022, fine * 1.8), cuts, 0.0016, n)
            e.gone[i] = True
            e.add(onto_quad(V, H, top), Q, e.mat[i], like=i)
        e.done()


def garden_walls(eyes):
    """Low walls: their open ends, bare mortar before, are closed with brick; the coping wavers, one brick of it has come loose;
    some bricks have lost a corner, a few have burst in an old frost; the cast caps are chipped."""
    for ob in objects("low_wall"):
        e, rs = t.Edit(ob), rng("drive_night", ob.name)
        k = e.of(24)
        P, ids = e.stack(k, 24)
        c, H, R = t.boxes_back(P)
        m = e.mat[k]
        s = eyes.scale(c)
        if not (s > 0.05).any():
            continue
        mid = c.mean(0)
        # ends
        for i in np.where((m == 1) & (H[:, 0] < 0.006))[0]:                                 # the sheet of mortar across an end
            out = np.sign((mid - c[i]) @ R[i][:, 0]) * -1.0
            tt = R[i][:, 0] * out
            butt = abs(c[i][0] - 3.10) < 0.03 and c[i][1] < -5                              # here the wall meets the one along the drive: closed right up to it
            hx, shift = (0.034, 0.030) if butt else (0.010, 0.003)
            for j in range(int(round(2 * H[i][2] / 0.075))):
                V, Q = block((hx - 0.0, 0.0487, 0.0327), rs.uniform(0.002, 0.004), 0.012, None, 0.03, (), 0.0012, j)
                V, Q = onto_box(V, Q, c[i] + tt * (shift + rs.normal(0, 0.0012)) + np.array((0, 0, -H[i][2] + (j + 0.5) * 0.075)), R[i])
                e.add(V, Q, 0, rnd=rs.uniform(0, 1, 4))
        for i in np.where((m == 1) & (np.abs(H[:, 1] - 0.10) < 0.002) & (np.abs(H[:, 2] - 0.046) < 0.002))[0]:    # the coping's bed
            for sg in (-1, 1):
                V, Q = block((0.010, 0.1075, 0.052), 0.004, 0.012, None, 0.03, t.worn((0.010, 0.1075, 0.052), rs, 0.7)[0], 0.0014, sg + 2)
                V, Q = onto_box(V, Q, c[i] + R[i][:, 0] * sg * (H[i][0] + 0.003) + np.array((0, 0, 0.009)), R[i])
                e.add(V, Q, 0, rnd=rs.uniform(0, 1, 4))
        # the coping, brick by brick, then the broken ones
        brick = np.where(m == 0)[0]
        cope = brick[(np.abs(H[brick, 1] - 0.108) < 0.002) & (np.abs(H[brick, 2] - 0.052) < 0.002)]
        loose = set(rs.choice(cope, max(1, len(cope) // 45), replace=False)) if len(cope) else set()
        for i in cope:
            a = rs.normal(0, 0.012) if i not in loose else rs.choice((-1, 1)) * rs.uniform(0.05, 0.08)
            b = rs.normal(0, 0.006)
            r = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))) @ np.array(((1, 0, 0), (0, math.cos(b), -math.sin(b)), (0, math.sin(b), math.cos(b))))
            q = (P[i] - c[i]) @ R[i]
            R[i] = R[i] @ r
            c[i] = c[i] + np.array((0, 0, rs.normal(0, 0.0022) + (0.004 if i in loose else 0)))
            P[i] = q @ R[i].T + c[i]
        e.V[ids] = P
        for n, i in enumerate(brick):
            u = rs.uniform()
            top = i in set(cope)
            if s[i] < 0.10 or u > (0.20 if top else 0.11):
                continue
            cuts, more = t.worn(H[i], rs, 1.25 if top else 1.0)
            if not top and u < 0.03:                                                       # its face burst: a shallow shell gone
                x = rs.uniform(-0.4, 0.4) * H[i][0]
                cuts.append(bite((x, H[i][1] + 0.004, rs.uniform(-0.3, 0.3) * H[i][2]), (rs.uniform(0.05, 0.085), rs.uniform(0.013, 0.019), 0.030), 0.22, n, 45.0))
                more = [(0, x, 0.09)]
            V, Q = block(H[i], 0.0035, np.clip(2.0 / s[i] / 1000, 0.005, 0.009), 0.036, 0.022, cuts, 0.0014, n, more)
            e.gone[k[i]] = True
            e.add(*onto_box(V, Q, c[i], R[i]), e.mat[k[i]], like=k[i])
        for n, i in enumerate(np.where((m == 2) & (s > 0.08))[0]):                          # cast caps and slabs
            cuts, more = t.worn(H[i], rs, 1.5)
            V, Q = block(H[i], 0.008 + 0.005 * rs.uniform(), np.clip(2.5 / s[i] / 1000, 0.006, 0.012), 0.05, 0.03, cuts, 0.0022, n + 3, more)
            e.gone[k[i]] = True
            e.add(*onto_box(V, Q, c[i], R[i]), 2, like=k[i])
        e.done()
        V = points(ob)                                                                     # the whole wall has settled: a few millimetres in height and out of line
        lo, hi = V.min(0), V.max(0)
        d = (hi - lo)[:2]
        n = np.array((d[1], -d[0])) / np.hypot(*d) if d.min() > 0.3 else (np.array((0.0, 1.0)) if d[0] > d[1] else np.array((1.0, 0.0)))
        f = np.clip((V[:, 2] - lo[2]) / (hi[2] - lo[2]), 0, 1)
        q = np.stack([V[:, 0], V[:, 1], np.zeros(len(V))], 1)
        V[:, :2] += n * (N3.at(q + 11, 0.9) * 0.008 * f)[:, None]
        V[:, 2] += N3.at(q + 31, 0.8) * 0.007 * f
        put(ob, V)


def hedges(eyes):
    """Hedges clipped in autumn and left since: shoulders rounded, the top going up and down, young shoots standing out of it."""
    from drive_night_mats import leaf, twig
    for ob in objects("hedge_twin", "hedge_n1", "hedge_w1", "hedge_e1"):
        V, rs = points(ob), rng("drive_night", ob.name)
        if eyes.scale(V[:: max(1, len(V) // 400)]).max() < 0.05:
            continue
        xy = V[:, :2] - V[:, :2].mean(0)
        w, E = np.linalg.eigh(xy.T @ xy)
        a, b = E[:, 1], E[:, 0]
        o = V[:, :2].mean(0)
        H = np.array((np.percentile(np.abs(xy @ a), 99.5), np.percentile(np.abs(xy @ b), 99), 0.0))
        z0, z1 = np.percentile(V[:, 2], (0.5, 99))
        H[2] = (z1 - z0) / 2

        def reshape(P, skin=True):
            q = np.stack([(P[:, :2] - o) @ a, (P[:, :2] - o) @ b, P[:, 2] - (z0 + z1) / 2], 1)
            r = 0.13
            d = np.maximum(np.abs(q) - (H - r), 0)
            d[:, 2] = np.where(q[:, 2] > 0, d[:, 2], 0)
            l = np.linalg.norm(d, axis=1)
            foot = np.where(q[:, 2] < 0, q[:, 2], np.nan)
            q = np.sign(q) * (np.minimum(np.abs(q), H - r) + d * np.where(l > r, r / np.maximum(l, 1e-6), 1.0)[:, None]) if skin else q
            q[:, 2] = np.where(np.isnan(foot), q[:, 2], foot)                               # down to the ground as it was
            f = np.clip((q[:, 2] + H[2]) / (2 * H[2]), 0, 1)
            lng = np.stack([q[:, 0], np.zeros(len(q)), np.zeros(len(q))], 1)
            q[:, 2] += f * (N3.at(lng + 3.3, 0.75) * 0.085 + N3.at(lng + 5.1, 2.1) * 0.040 - 0.020 + N3.at(q + 2.2, 4.5) * 0.018)
            q[:, 1] += N3.at(np.stack([q[:, 0], q[:, 2], 0 * q[:, 0]], 1) + 9.4, 1.5) * 0.040 * np.sign(q[:, 1]) * (0.4 + 0.6 * f) + N3.at(lng + 8, 0.6) * 0.03 * f
            out = np.empty_like(P)
            out[:, :2] = o + q[:, :1] * a + q[:, 1:2] * b
            out[:, 2] = q[:, 2] + (z0 + z1) / 2
            return out

        root = V.reshape(-1, 7, 3)[:, 0]                                                    # leaves move whole: seven points each
        move = reshape(root) - root
        put(ob, V + np.repeat(move, 7, 0))
        heart = objects(ob.name + "_heart")
        for h in heart:
            P = points(h)
            Hh = np.array((np.abs((P[:, :2] - o) @ a).max(), np.abs((P[:, :2] - o) @ b).max(), (P[:, 2].max() - P[:, 2].min()) / 2))
            B, Q = block(Hh - (0.02, 0.02, 0.02), 0.12, 0.10, None, 0.10)
            W = np.empty_like(B)
            W[:, :2] = o + B[:, :1] * a + B[:, 1:2] * b
            W[:, 2] = B[:, 2] + (P[:, 2].max() + P[:, 2].min()) / 2 - 0.01
            W[:, 2] -= np.where(B[:, 2] < 0, 0.12 * B[:, 2] / B[:, 2].min(), 0)             # its rounded underside stays in the earth
            old = h.data
            n = len(Q)
            h.data = t.build(old.name, reshape(W, False), Q.ravel() if np.linalg.det(np.array(((a[0], b[0], 0), (a[1], b[1], 0), (0, 0, 1)))) > 0 else Q[:, ::-1].ravel(), np.arange(n) * 4, np.zeros(n, int), list(old.materials), {"rnd": ("FLOAT_COLOR", np.full((len(W), 4), 0.5))})
        # what has grown since: here and there two or three young shoots from one old stump, none as long as the next, some of them sideways
        x, out, ln, lean, y = [], [], [], [], []
        for _ in range(max(3, int(2 * H[0] * 2.1))):
            at, face, size = rs.uniform(-0.97, 0.97), rs.choice((0, 0, -1, 1)), rs.choice((0.10, 0.14, 0.20), p=(0.5, 0.33, 0.17))
            for j in range(rs.choice((1, 2, 3), p=(0.25, 0.45, 0.30))):
                x.append(at + rs.normal(0, 0.030) / H[0])
                y.append(rs.uniform(-0.75, 0.75) if face == 0 else face)
                out.append(face)
                ln.append(size * (1.0, 0.62, 0.36)[j] * rs.uniform(0.8, 1.2) + 0.03)
                lean.append(rs.choice((-1, 1)) * rs.uniform(0.6, 1.7) if rs.uniform() < 0.34 else rs.normal(0, 0.28))
        x, y, out, ln, lean = np.clip(x, -1, 1), np.array(y), np.array(out), np.array(ln), np.array(lean)
        n, side = len(x), out != 0
        q = np.stack([x * (H[0] - 0.06), y * (H[1] - 0.03), np.where(side, rs.uniform(-0.2, 0.9, n) * H[2], H[2] - 0.03)], 1)
        P0 = np.empty((n, 3))
        P0[:, :2] = o + q[:, :1] * a + q[:, 1:2] * b
        P0[:, 2] = q[:, 2] + (z0 + z1) / 2
        P0 = reshape(P0)
        up = np.stack([rs.normal(0, 0.12, n), rs.normal(0, 0.12, n), np.ones(n)], 1)
        up[:, :2] += lean[:, None] * a
        up[side, :2] += np.sign(q[side, 1])[:, None] * b * rs.uniform(0.6, 1.6, (side.sum(), 1))
        up /= np.linalg.norm(up, axis=1, keepdims=True)
        lines, rad, LP, LT, LN = [], [], [], [], []
        for i in range(n):
            g = np.linspace(0, 1, 6)
            bend = rs.normal(0, 0.10, 3) * (1, 1, 0)
            C = P0[i] + up[i] * (g * ln[i])[:, None] + bend * (g ** 2 * ln[i])[:, None]
            lines.append(C)
            rad.append(np.linspace(0.0016, 0.0007, 6))
            pairs = max(1, int(ln[i] / 0.020))
            turn = rs.uniform(0, math.pi)
            for j in range(pairs + 1):
                g1 = (j + 0.6) / (pairs + 0.6)
                p = np.array([np.interp(g1, g, C[:, x]) for x in range(3)])
                for sg in (1, -1):
                    ang = turn + j * math.pi / 2
                    d = np.array((math.cos(ang) * sg, math.sin(ang) * sg, rs.uniform(0.5, 1.5) + (1.0 if j == pairs else 0)))
                    LP.append(p)
                    LT.append(d)
                    LN.append(np.array((-d[0], -d[1], 1.2)))
        V1, F1, edge, r4 = t.leaves(np.array(LP), np.array(LT, float), np.array(LN), rs.uniform(0.018, 0.031, len(LP)), rs)
        r4[:, 0] = 0.45 + 0.5 * r4[:, 0]                                                    # young leaves are paler
        V2, Q2 = t.tubes("", lines, rad, None, sides=4)
        V = np.concatenate([V2, V1])
        at = {"edge": ("FLOAT", np.concatenate([np.full(len(V2), 0.3), edge])), "rnd": ("FLOAT_COLOR", np.concatenate([np.full((len(V2), 4), 0.5), r4])), "tone": ("FLOAT", np.full(len(V), 0.35))}
        t.new_object(ob.name + "_shoots", V, Q2, [leaf("privet"), twig()], np.concatenate([np.ones(len(Q2), int), np.zeros(len(F1), int)]), at, None, ob, tris=F1 + len(V2))


def dish_cable():
    """The dish had no cable: one runs from its head back along the arm, down the pier between the windows, clipped every half
    metre (one clip has let go) and in through the wall at the foot, after a loop for the drip."""
    from drive_night_mats import plastic
    dish = objects("dish")
    if not dish:
        return
    rs = rng("drive_night", "dish_cable")
    d = np.array(dish[0].location)
    z = np.linspace(4.36, 0.52, 90)
    x = 5.445 + 0.0035 * np.sin(z * 11) + 0.003 * N3.at(np.stack([z, 0 * z, 0 * z], 1), 2.3)
    x = x + 0.030 * t.smooth(2.9, 2.5, z) * t.smooth(1.75, 2.35, z)                                                       # where the clip is gone it hangs away
    y = -0.0045 - 0.013 * t.smooth(2.9, 2.5, z) * t.smooth(1.75, 2.35, z)
    down = np.stack([x, y, z], 1)
    head = np.array([d + (-0.15, -0.32, -0.065), d + (-0.10, -0.20, -0.15), d + (-0.03, -0.05, -0.215), (5.45, -0.25, 4.475), (5.452, -0.12, 4.455), (5.449, -0.03, 4.44), (5.446, -0.007, 4.40)])
    loop = np.array([(5.447, -0.012, 0.46), (5.455, -0.024, 0.415), (5.472, -0.026, 0.405), (5.486, -0.018, 0.425), (5.490, 0.004, 0.445)])
    P = np.concatenate([head, down, loop])
    for _ in range(2):                                                                     # soften its turns
        P[1:-1] = P[1:-1] * 0.5 + (P[:-2] + P[2:]) * 0.25
    V, Q = t.tubes("", [P], 0.0034, None, sides=8)
    VV, QQ, mi, n = [V], [Q], [np.zeros(len(Q), int)], len(V)
    for zc in np.arange(4.25, 0.5, -0.47):
        if 1.75 < zc < 2.9 and abs(zc - 2.37) < 0.3:
            continue
        i = np.argmin(np.abs(P[:, 2] - zc))
        v, q = block((0.0062, 0.0050, 0.0040), 0.0015, 0.004)
        VV.append(v + P[i] + (0, 0.0005, 0))
        QQ.append(q + n)
        mi.append(np.ones(len(q), int))
        n += len(v)
    V = np.concatenate(VV)
    ob = t.new_object("dish_cable", V, np.concatenate(QQ), [plastic("#1B1B1D", 0.55, 0.3), plastic("#2A2A2C", 0.5, 0.3)], np.concatenate(mi), {"rnd": ("FLOAT_COLOR", np.full((len(V), 4), 0.5))}, 40, dish[0])
    ob.parent = dish[0].parent


def house_bricks(eyes):
    """The house's own bricks: one in thirty near the camera has lost a corner or an arris."""
    for ob in objects("ours_walls"):
        e, rs = t.Edit(ob), rng("drive_night", ob.name)
        k = e.of(24, [0])
        P, _ = e.stack(k, 24)
        c, H, R = t.boxes_back(P)
        M = world(ob)
        s = eyes.scale(c @ M[:3, :3].T + M[:3, 3])
        face = np.abs(c[:, 1] + 0.0) < 0.06                                                # the front
        u = rs.uniform(size=len(k))
        for n, i in enumerate(np.where(face & (s > 0.17) & (u < 0.034) & (H[:, 0] > 0.04))[0]):
            cuts, more = t.worn(H[i], rs, 0.9)
            V, Q = block(H[i], 0.003, np.clip(2.0 / s[i] / 1000, 0.004, 0.009), 0.032, 0.025, cuts, 0.0012, n, more)
            e.gone[k[i]] = True
            e.add(*onto_box(V, Q, c[i], R[i]), 0, like=k[i])
        e.done()


def dress(cam=None):
    eyes = Eyes("drive_night", cam, ("title", "step", "grey", "officers"))
    paving(eyes)
    kerbs(eyes)
    garden_walls(eyes)
    hedges(eyes)
    dish_cable()
    house_bricks(eyes)
