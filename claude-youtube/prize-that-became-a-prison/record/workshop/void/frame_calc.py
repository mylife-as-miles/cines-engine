import math
import numpy as np
SLAB=0.12; CX, CY = 1.25, 1.8
def proj(loc, aim, lens, shift, P):
    loc, aim, P = map(np.array, (loc, aim, P))
    f = aim - loc; f /= np.linalg.norm(f)
    r = np.cross(f, [0,0,1]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = P - loc
    x, y, z = d @ r, d @ u, d @ f
    return (x/z*lens/36 - shift[0], y/z*lens/36 - shift[1])
pts = {
 "slot_top_l": (0.22-0.36, CY, SLAB+1.93+0.3), "slot_top_r": (0.58, CY, 2.35), "slot_sill_l": (-0.14, CY, 2.05),
 "wall_top_back_r": (CX, CY, SLAB+2.75), "back_r_floor": (CX, CY, SLAB), "back_l_floor": (-CX, CY, SLAB),
 "patch_near": (0.2, 0.15, SLAB), "patch_far": (0.2, 0.45, SLAB), "patch_l": (-0.25, 0.3, SLAB), "patch_r": (0.66, 0.3, SLAB),
 "bunk_foot_post_top": (-0.42, -0.18, SLAB+1.72), "bunk_foot_post_floor": (-0.42, -0.18, SLAB), "bunk_head_top": (-0.42, 1.77, SLAB+1.72),
 "books": (-0.62, -0.4, SLAB), "unit_top": (0.83, 1.65, SLAB+0.94), "towel": (-0.43, 0.3, SLAB+1.5),
 "rwall_y0.6_z1.37": (CX, 0.6, SLAB+1.25), "rwall_front_top": (CX, -1.8, 2.87),
}
for name, loc, aim, lens, shift in [
    ("A", (0.55, -1.9, 1.42), (-0.3, 1.6, 1.42), 20, (0.0, -0.14)),
    ("B", (0.55, -1.95, 1.42), (-0.2, 1.6, 1.42), 20, (0.0, -0.14)),
    ("C", (0.55, -2.0, 1.42), (-0.1, 1.6, 1.42), 20, (0.0, -0.13)),
    ("D", (0.5, -2.05, 1.45), (-0.15, 1.6, 1.45), 20, (0.03, -0.13)),
]:
    print("==", name, loc, aim, lens, shift)
    for k, P in pts.items():
        X, Y = proj(loc, aim, lens, shift, P)
        vis = abs(X) <= 0.5 and abs(Y) <= 0.28125
        print(f"  {k:24s} X {X:+.3f} Y {Y:+.3f} {'IN' if vis else 'out'}")
    # right wall fraction: image x of back right corner at mid height; wall occupies from there to right edge
    X, _ = proj(loc, aim, lens, shift, (CX, CY, 1.4))
    print(f"  right wall from X {X:+.3f}: {max(0, 0.5 - X)*100:.0f}% of width")
print("\n==== search")
best = []
for cx in (0.0, 0.15, 0.3, 0.45):
    for cy in (-1.85, -2.05, -2.25):
        for ax in (-0.3, -0.5, -0.7, -0.9):
            for sh in (-0.12, -0.14):
                loc, aim, shift = (cx, cy, 1.42), (ax, 1.6, 1.42), (0.0, sh)
                X, _ = proj(loc, aim, 20, shift, (CX, CY, 1.4))
                rw = max(0, 0.5 - X)
                st = proj(loc, aim, 20, shift, (0.58, CY, 2.38))
                pl = proj(loc, aim, 20, shift, (-0.25, 0.3, SLAB)); pr = proj(loc, aim, 20, shift, (0.66, 0.15, SLAB))
                lw = proj(loc, aim, 20, shift, (-CX, CY, 1.4))
                fp = proj(loc, aim, 20, shift, (-0.42, -0.18, SLAB))
                ok = rw <= 0.13 and st[1] < 0.27 and abs(st[0]) < 0.45 and pr[1] > -0.27 and pl[0] > -0.45 and abs(pr[0]) < 0.45
                if ok:
                    best.append((rw, cx, cy, ax, sh, round(st[0],3), round(st[1],3), round(pl[0],3), round(pr[0],3), round(pr[1],3), round(lw[0],3), round(fp[0],3)))
for b in sorted(best)[:20]:
    print(b)
print("\n==== table")
for cx in (0.0, 0.2, 0.4):
    for cy in (-1.85, -2.2):
        for ax in (-0.5, -0.9, -1.3):
            loc, aim, shift = (cx, cy, 1.42), (ax, 1.6, 1.42), (0.0, -0.13)
            X, _ = proj(loc, aim, 20, shift, (CX, CY, 1.4))
            st = proj(loc, aim, 20, shift, (0.58, CY, 2.38)); sl = proj(loc, aim, 20, shift, (-0.14, CY, 2.38))
            pr = proj(loc, aim, 20, shift, (0.66, 0.15, SLAB)); pl = proj(loc, aim, 20, shift, (-0.25, 0.3, SLAB))
            lw = proj(loc, aim, 20, shift, (-CX, CY, 1.4)); fp = proj(loc, aim, 20, shift, (-0.42, -0.18, SLAB))
            print(f"cam ({cx},{cy}) aimx {ax}: rwall {max(0,0.5-X)*100:.0f}% slot X {sl[0]:+.2f}..{st[0]:+.2f} Y {st[1]:+.2f} patch X {pl[0]:+.2f}..{pr[0]:+.2f} Y {pr[1]:+.2f} lwall corner {lw[0]:+.2f} footpost {fp[0]:+.2f},{fp[1]:+.2f}")
print("\n==== candidates")
pts.update({"unit_bowl": (0.83, 1.36, SLAB+0.36), "unit_floor_r": (1.13, 1.8, SLAB), "lw_front_top": (-CX, -1.8, 2.87), "lw_front_floor": (-CX, -1.8, SLAB),
            "lower_mattress_open_edge_foot": (-0.45, -0.1, SLAB+0.5), "rwall_shelf": (CX-0.1, 0.9, SLAB+1.3), "slab_front_r": (CX, -1.86, SLAB)})
for loc, aim, shift in [((0.2, -2.2, 1.42), (-1.3, 1.6, 1.42), (0.0, -0.12)), ((0.25, -2.15, 1.42), (-1.1, 1.6, 1.42), (0.0, -0.12)),
                        ((0.35, -2.3, 1.45), (-1.0, 1.6, 1.45), (0.0, -0.12))]:
    print("==", loc, aim, shift)
    X, _ = proj(loc, aim, 20, shift, (CX, CY, 1.4)); print(f"  right wall {max(0,0.5-X)*100:.0f}%")
    for k, P in pts.items():
        X, Y = proj(loc, aim, 20, shift, P)
        print(f"  {k:30s} X {X:+.3f} Y {Y:+.3f} {'IN' if abs(X)<=0.5 and abs(Y)<=0.28125 else 'out'}")
print("\n==== diagonal")
pts.update({"bunk_foot_wall_floor": (-1.22, -0.18, SLAB), "bunk_foot_wall_top": (-1.22, -0.18, SLAB+1.72), "lw_mid_floor": (-CX, -0.8, SLAB)})
for loc, aim, shift in [((0.9, -1.9, 1.45), (-0.9, 1.6, 1.45), (0.0, -0.1)), ((0.85, -2.1, 1.45), (-0.8, 1.6, 1.45), (0.0, -0.1)),
                        ((0.95, -2.2, 1.5), (-0.7, 1.6, 1.5), (0.0, -0.11)), ((0.95, -2.2, 1.5), (-0.95, 1.6, 1.5), (0.0, -0.11))]:
    print("==", loc, aim, shift)
    X, _ = proj(loc, aim, 20, shift, (CX, CY, 1.4)); print(f"  right wall {max(0,0.5-X)*100:.0f}%")
    for k in ("slot_top_l", "slot_top_r", "patch_near", "patch_r", "patch_l", "bunk_foot_post_top", "bunk_foot_post_floor", "bunk_head_top",
              "bunk_foot_wall_floor", "back_l_floor", "books", "unit_top", "unit_floor_r", "towel", "lw_front_top", "lw_mid_floor", "rwall_shelf", "lower_mattress_open_edge_foot"):
        X, Y = proj(loc, aim, 20, shift, pts[k])
        print(f"  {k:30s} X {X:+.3f} Y {Y:+.3f} {'IN' if abs(X)<=0.5 and abs(Y)<=0.28125 else 'out'}")
print("\n==== diag2")
for loc, aim, shift in [((1.0, -1.9, 1.45), (-1.0, 1.6, 1.45), (0.0, -0.1)), ((0.95, -1.95, 1.45), (-1.15, 1.6, 1.45), (0.0, -0.1)),
                        ((1.0, -2.0, 1.45), (-1.2, 1.6, 1.45), (0.0, -0.1))]:
    print("==", loc, aim, shift)
    X, _ = proj(loc, aim, 20, shift, (CX, CY, 1.4)); print(f"  right wall {max(0,0.5-X)*100:.0f}%")
    for k in ("slot_top_l", "slot_top_r", "patch_near", "patch_r", "patch_l", "bunk_foot_post_top", "bunk_foot_post_floor", "bunk_head_top",
              "bunk_foot_wall_floor", "back_l_floor", "books", "unit_top", "unit_floor_r", "towel", "lw_mid_floor", "rwall_shelf"):
        X, Y = proj(loc, aim, 20, shift, pts[k])
        print(f"  {k:30s} X {X:+.3f} Y {Y:+.3f} {'IN' if abs(X)<=0.5 and abs(Y)<=0.28125 else 'out'}")
