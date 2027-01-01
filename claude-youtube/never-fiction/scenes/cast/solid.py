"""Everything somebody wears, and their body, as one closed solid: a distance field for hair to lie on and a smooth
surface for a scarf to be wound round. Runs in the editor's solver environment (no Blender). Nothing is saved."""
import numpy as np
from scipy import ndimage

CELL = 0.005


def points_on(P, T, step):
    """Points spread over triangles, none further than about a step from the next."""
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    m = np.maximum(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)), np.linalg.norm(c - b, axis=1))
    k = np.clip(np.ceil(m / step).astype(int), 1, 40)
    out = []
    for q in np.unique(k):
        s = k == q
        for i in range(q + 1):
            for j in range(q + 1 - i):
                out.append(a[s] + (b[s] - a[s]) * (i / q) + (c[s] - a[s]) * (j / q))
    return np.vstack(out)


class Field:
    """Signed distance to a closed solid, on a grid: outside positive."""

    def __init__(self, sheets, solid, lo, hi, bridge=0.022):
        self.lo = np.asarray(lo, float)
        n = np.ceil((np.asarray(hi) - self.lo) / CELL).astype(int) + 1
        full = np.zeros(n, bool)
        for P, T in [*sheets, *solid]:
            on = ((P > self.lo - 0.05) & (P < np.asarray(hi) + 0.05)).all(1)
            T = T[on[T].all(1)]
            if not len(T):
                continue
            q = np.round((points_on(P, T, CELL * 0.8) - self.lo) / CELL).astype(int)
            q = q[((q >= 0) & (q < n)).all(1)]
            full[tuple(q.T)] = True
        # closed by a ball: gaps narrower than twice `bridge` are spanned; then everything the open air cannot reach is solid
        near = ndimage.distance_transform_edt(~full) * CELL <= bridge
        tag, _ = ndimage.label(~near)
        air = np.zeros_like(full)
        for i in np.unique(np.concatenate([tag[:, :, -1].ravel(), tag[0].ravel(), tag[-1].ravel(), tag[:, 0].ravel(), tag[:, -1].ravel()])):
            if i:
                air |= tag == i
        solid_ = ndimage.distance_transform_edt(~air) * CELL > bridge
        solid_ |= full
        d = ndimage.distance_transform_edt(~solid_) - ndimage.distance_transform_edt(solid_)
        self.d = ndimage.gaussian_filter(d.astype(np.float32) * CELL, 0.9)
        self.g = np.stack(np.gradient(self.d, CELL), -1).astype(np.float32)

    def at(self, X):
        q = ((X - self.lo) / CELL).reshape(-1, 3).T
        d = ndimage.map_coordinates(self.d, q, order=1, mode="nearest").reshape(X.shape[:-1])
        g = np.stack([ndimage.map_coordinates(self.g[..., k], q, order=1, mode="nearest") for k in range(3)], -1).reshape(X.shape)
        return d, g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-6)

    def surface(self, out=0.0):
        """The solid's skin as triangles, `out` metres further out. Normals point away from it."""
        import warnings

        import warp as wp
        warnings.simplefilter("ignore")
        d = self.d - out
        m = wp.MarchingCubes(*d.shape, max_verts=900000, max_tris=1800000)
        m.surface(wp.array(d.astype(np.float32), dtype=float), 0.0)
        P, T = m.verts.numpy().astype(float) * CELL + self.lo, m.indices.numpy().reshape(-1, 3)
        _, i, inv = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True)
        P, T = P[i], inv.ravel()[T]
        T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
        c = P[T].mean(1)
        n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        if (n * self.at(c)[1]).sum() < 0:
            T = T[:, ::-1]
        return P, T
