#!/usr/bin/env python3
"""Rig trial: Sam as a Synfig bone rig, playing reach_v2.

    python3 build_sam_sif.py            ->  sam_reach_stepped.sif  sam_reach_smooth.sif

Reads out/reach_v2_joints.json (node extract_pose.js: POPP's own joints for each reach_v2 drawing) and stage.js
(the shared stage numbers). Writes two Synfig 1.4-format files that differ only in their waypoint interpolation:

    stepped   every key is a 'constant' waypoint at the frame its drawing starts (reach_v2's exposure sheet: all on
              2s, 8 6 4 4 2 12 12 frames; it has no ones keys, so nothing is on 1s)
    smooth    the same keys with 'clamped' waypoints (Synfig Studio's default smooth interpolation)

How the rig is built (all of it plain Synfig, nothing baked):
  * <bones>: a skeleton of 51 bones (pelvis > spine > chest > neck > head; clavicles > upper arm > forearm > hand >
    two-segment fingers and thumb; thighs > shins > feet), plus 'twin' bones for the cloth lag (vest hem, shirt
    tails, sleeve ends, trouser hems) and a shoulder-mass anchor per side. A Skeleton layer lists them so Studio
    shows and edits them. Elbow and knee joints sit halfway along POPP's rounded 'noodle' limb (what it skins),
    not at the IK joint it rounds off, so the two-bone limbs bend like rig v2's.
  * Artwork: regions and outlines whose vertices are bone-linked. A vertex near a joint is a Weighted Average of
    Bone Links (what Studio's "Link to Skeleton" writes), so elbows, knees and the spine bend smoothly; the torso
    follows the spine only (as POPP's torsoPts does) and a shoulder-mass capsule carries the leading shoulder; hands,
    head and shoes are rigid on one bone each. Region and outline share one exported spline.
  * Each drawing's pose is POPP's: bone angle, origin and Local Length Scale (stretch) are solved from the joints.
  * The back arm swaps from in front of the torso (drawings 0-2) to behind it (3-6), as in POPP: two copies of the
    arm group whose Opacity switches (a step in both files; layer order cannot tween).
Shapes are ported from pop_people.js point lists (head, hair, beard, nose, hands, battered lace shoes) and its
width profiles (arms, sleeves, trousers, vest/shirt rows), built on a straight rest pose.
"""
import hashlib, json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(HERE, 'out', 'reach_v2_joints.json')))
ST = json.loads(re.search(r'STAGE-BEGIN\s*window\.STAGE = (\{.*?\});', open(os.path.join(HERE, 'stage.js')).read(), re.S).group(1))
C = J['cast']
SC, X0, FLOOR = ST['scale'], ST['x'], ST['floor']
FPS = ST['fps']
SPAN_FRAMES = round((ST['span'][1] - ST['span'][0]) * FPS)          # 72 frames: 2 s of reach + 1 s of hold
UNIT = 100.0                                                          # 1 Synfig unit = 100 px (view-box below)
LW = 2.6 * SC ** 0.6                                                  # POPP line width at this scale, canvas px
INK = '#16121a'

# ------------------------------------------------------------------ small math (POPP local px: x forward, y down)
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, s): return (a[0] * s, a[1] * s)
def ln(a): return math.hypot(a[0], a[1])
def norm(a):
    l = ln(a) or 1e-9
    return (a[0] / l, a[1] / l)
def rot(a, r):
    c, s = math.cos(r), math.sin(r)
    return (a[0] * c - a[1] * s, a[0] * s + a[1] * c)
def lerp(a, b, t): return a + (b - a) * t
def lerp2(a, b, t): return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
def clamp(x, a, b): return max(a, min(b, x))
def smooth(a, b, x):
    t = clamp((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)
def wkeys(keys):
    def f(u):
        if u <= keys[0][0]: return keys[0][1]
        for i in range(1, len(keys)):
            if u <= keys[i][0]:
                a, b = keys[i - 1], keys[i]
                t = (u - a[0]) / ((b[0] - a[0]) or 1e-6)
                return a[1] + (b[1] - a[1]) * t * t * (3 - 2 * t)
        return keys[-1][1]
    return f

# POPP local px -> Synfig world units (y up). Directions and angles flip with y.
def Wp(p): return ((X0 + p[0] * SC) - 960.0) / UNIT, (540.0 - (FLOOR + p[1] * SC)) / UNIT
def Wd(v): return (v[0] * SC / UNIT, -v[1] * SC / UNIT)
def ang_of(v): return math.atan2(v[1], v[0])

# ------------------------------------------------------------------ the bones
def guid(name):
    return hashlib.md5(('sam-rig-trial/' + name).encode()).hexdigest().upper()

class Bone:
    def __init__(self, name, parent, rest_o, rest_a, rest_len, width=0.12):
        self.name, self.parent = name, parent
        self.rest_o, self.rest_a, self.rest_len = rest_o, rest_a, rest_len   # world (Synfig units / radians)
        self.width = width
        self.anim = []                                                       # per drawing: (O, A, s) world
        self.guid = guid(name)
    def local(self, p):            # world rest point -> this bone's local coordinates
        return rot(sub(p, self.rest_o), -self.rest_a)
    def local_dir(self, v): return rot(v, -self.rest_a)

BONES, BY = [], {}
def bone(name, parent, rest_o, rest_a, rest_len, width=0.12):
    b = Bone(name, BY[parent] if parent else None, rest_o, rest_a, rest_len, width)
    BONES.append(b); BY[name] = b
    return b

# ---- the rest pose (POPP local px): straight spine, arms and legs hanging, hands down, fingers straight
T0, L, A, H0 = C['torso'], C['leg'], C['arm'], C['hand']
TURN = 0.5                                     # body turn the torso widths are drawn for (reach_v2 goes .4 -> .6)
kF, kB = 1 - .2 * TURN, 1 - .38 * TURN
ROOT = (0.0, -(.955 * L + C['ankle']))
def spineR(s): return (ROOT[0], ROOT[1] - s * T0)
def atS(s, w): p = spineR(s); return (p[0] + w, p[1])          # straight rest spine: the front normal is +x
SK = C['shW'] * (1 - .78 * TURN)
SH92 = spineR(.92)
SHR = {'F': (SH92[0] + SK * .92, SH92[1]), 'B': (SH92[0] - SK, SH92[1])}
HKR = C['hipW'] * (1 - .7 * TURN)
HIPR = {'B': (ROOT[0] - HKR, ROOT[1]), 'F': (ROOT[0] + HKR * .95, ROOT[1])}
NECKR = spineR(.98)
HEADR = (NECKR[0], NECKR[1] - C['neck'])
UP, DOWN, FWD, BACK = math.pi / 2, -math.pi / 2, 0.0, math.pi     # world angles (y up)
u2w = SC / UNIT                                                     # POPP px -> Synfig units

GEST, FB = J['gest'], J['fb']
FINGER_REST = [[s[1] for s in f] for f in GEST['open']['f']]        # segment lengths (hand units) at rest
THUMB_REST = [s[1] for s in GEST['open']['t']]

def build_skeleton():
    bone('pelvis', None, Wp(ROOT), UP, T0 / 3 * u2w, .5)
    bone('spine', 'pelvis', Wp(spineR(1 / 3)), UP, T0 / 3 * u2w, .5)
    bone('chest', 'spine', Wp(spineR(2 / 3)), UP, T0 / 3 * u2w, .5)
    bone('neck', 'chest', Wp(NECKR), UP, C['neck'] * u2w, .15)
    bone('head', 'neck', Wp(HEADR), FWD, .5 * C['head'] * u2w, .3)
    for s in 'FB':
        bone('clav' + s, 'chest', Wp(SH92), FWD if s == 'F' else BACK, (SK * .92 if s == 'F' else SK) * u2w, .2)
        bone('shm' + s, 'chest', Wp(SHR[s]), FWD, .1, .1)          # POPP sh0: where the chest alone puts the shoulder
        bone('uarm' + s, 'clav' + s, Wp(SHR[s]), DOWN, A / 2 * u2w, .16)
        bone('farm' + s, 'uarm' + s, Wp(add(SHR[s], (0, A / 2))), DOWN, A / 2 * u2w, .14)
        bone('hand' + s, 'farm' + s, Wp(add(SHR[s], (0, A))), DOWN, .48 * H0 * u2w, .14)
        for i in range(4):
            bone('f%d%sa' % (i, s), 'hand' + s, None, None, FINGER_REST[i][0] * H0 * u2w, .05)
            bone('f%d%sb' % (i, s), 'f%d%sa' % (i, s), None, None, FINGER_REST[i][1] * H0 * u2w, .05)
        bone('th%sa' % s, 'hand' + s, None, None, THUMB_REST[0] * H0 * u2w, .05)
        bone('th%sb' % s, 'th%sa' % s, None, None, THUMB_REST[1] * H0 * u2w, .05)
    for s in 'FB':
        bone('thigh' + s, 'pelvis', Wp(HIPR[s]), DOWN, L / 2 * u2w, .25)
        bone('shin' + s, 'thigh' + s, Wp(add(HIPR[s], (0, L / 2))), DOWN, L / 2 * u2w, .22)
        bone('foot' + s, 'shin' + s, Wp(add(HIPR[s], (0, L))), FWD, .7 * C['shoe'] * u2w, .1)
    # twins: same frame as their parent plus the cloth lag (follow-through) as a translation
    for tw, par in [('hemV', 'pelvis'), ('hemT', 'pelvis')] + [(('slvU' if p == 'uarm' else 'slvL') + s, p + s) for s in 'FB' for p in ('uarm', 'farm')] \
            + [(('cufT' if p == 'thigh' else 'cufS') + s, p + s) for s in 'FB' for p in ('thigh', 'shin')]:
        P = BY[par]
        bone(tw, par, P.rest_o, P.rest_a, P.rest_len * .5, P.width * 1.2)
    # finger rest frames: on the straight hand, at the finger bases, pointing along the hand
    for s in 'FB':
        hb = BY['hand' + s]
        flip = s == 'F'
        for i in range(4):
            bx, by = FB[i][0] * H0, FB[i][1] * H0
            lo = (bx, by if flip else -by)
            a = BY['f%d%sa' % (i, s)]
            a.rest_o, a.rest_a = add(hb.rest_o, rot(mul(lo, u2w), hb.rest_a)), hb.rest_a
            b = BY['f%d%sb' % (i, s)]
            b.rest_o, b.rest_a = add(a.rest_o, rot((a.rest_len, 0), a.rest_a)), a.rest_a
        lo = (.1 * H0, -.15 * H0 if flip else .15 * H0)
        a = BY['th%sa' % s]
        a.rest_o, a.rest_a = add(hb.rest_o, rot(mul(lo, u2w), hb.rest_a)), hb.rest_a
        b = BY['th%sb' % s]
        b.rest_o, b.rest_a = add(a.rest_o, rot((a.rest_len, 0), a.rest_a)), a.rest_a

# ---- each drawing's pose: world frames from POPP's joints
def pose_drawing(r):
    def frame(nm, O, tip=None, A=None, s=None):
        b = BY[nm]
        if tip is not None:
            v = sub(tip, O); A = ang_of(v); s = ln(v) / b.rest_len
        b.anim.append((O, A, 1.0 if s is None else s))
    sp = [Wp(p) for p in r['spine']]
    frame('pelvis', sp[0], sp[1]); frame('spine', sp[1], sp[2]); frame('chest', sp[2], sp[3])
    frame('neck', Wp(r['neckBase']), Wp(r['headBase']))
    frame('head', Wp(r['headBase']), A=-r['headAng'])
    for s in 'FB':
        a = r['a' + s]
        frame('clav' + s, Wp(r['spine92']), Wp(a['sh']))
        frame('shm' + s, Wp(r['sh0'][s] if r['sh0'] else a['sh']), A=BY['chest'].anim[-1][1], s=1.0)
        # the elbow joint sits on POPP's rounded 'noodle' arm (halfway along it), not at the IK elbow it rounds off
        frame('uarm' + s, Wp(a['sh']), Wp(a['mid']))
        frame('farm' + s, Wp(a['mid']), Wp(a['wr']))
        hk = a['hk']
        frame('hand' + s, Wp(a['wr']), A=-a['handAng'], s=hk)
        Oh, Ah = BY['hand' + s].anim[-1][:2]
        flip = a['flip']
        g = GEST[a['shape']] if a['shape'] in GEST else GEST['relax']
        H = H0 * hk
        sp_, fl = a['splay'], a['fing']
        for i in range(4):
            bx, by = FB[i][0] * H, FB[i][1] * H * (1 + (sp_ - 1) * .35)
            lo = (bx, by if flip else -by)
            O1 = add(Oh, rot(mul(lo, u2w), Ah))
            segs = g['f'][i]
            a1, a2 = segs[0][0] * sp_, segs[1][0] * sp_
            l1, l2 = segs[0][1] * fl * H, segs[1][1] * fl * H
            sa1 = math.radians(a1 if flip else -a1); sa2 = math.radians(a2 if flip else -a2)
            frame('f%d%sa' % (i, s), O1, A=Ah + sa1, s=l1 * u2w / BY['f%d%sa' % (i, s)].rest_len)
            O2 = add(O1, rot((l1 * u2w, 0), Ah + sa1))
            frame('f%d%sb' % (i, s), O2, A=Ah + sa2, s=l2 * u2w / BY['f%d%sb' % (i, s)].rest_len)
        ts = g['t']
        lo = (.1 * H, -.15 * H if flip else .15 * H)
        O1 = add(Oh, rot(mul(lo, u2w), Ah))
        ka, kl = 1 + (sp_ - 1) * .35, 1 + (fl - 1) * .6
        t1, t2 = ts[0][0] * ka, ts[1][0] * ka
        l1, l2 = ts[0][1] * kl * H, ts[1][1] * kl * H
        sa1 = math.radians(t1 if flip else -t1); sa2 = math.radians(t2 if flip else -t2)
        frame('th%sa' % s, O1, A=Ah + sa1, s=l1 * u2w / BY['th%sa' % s].rest_len)
        O2 = add(O1, rot((l1 * u2w, 0), Ah + sa1))
        frame('th%sb' % s, O2, A=Ah + sa2, s=l2 * u2w / BY['th%sb' % s].rest_len)
    for s in 'FB':
        g = r['l' + s]
        frame('thigh' + s, Wp(g['hip']), Wp(g['mid']))
        frame('shin' + s, Wp(g['mid']), Wp(g['ank']))
        frame('foot' + s, Wp(g['ank']), A=-g['a'])
    fol = r['fol'] or {'hem': [0, 0], 'arms': {'B': [0, 0], 'F': [0, 0]}, 'legs': {'B': [0, 0], 'F': [0, 0]}}
    def twin(nm, par, lag):
        O, A_, s_ = BY[par].anim[-1]
        BY[nm].anim.append((add(O, Wd(lag)), A_, s_))
    twin('hemV', 'pelvis', fol['hem']); twin('hemT', 'pelvis', mul(fol['hem'], 1.3))
    for s in 'FB':
        twin('slvU' + s, 'uarm' + s, fol['arms'][s]); twin('slvL' + s, 'farm' + s, fol['arms'][s])
        twin('cufT' + s, 'thigh' + s, fol['legs'][s]); twin('cufS' + s, 'shin' + s, fol['legs'][s])

def bone_params():
    """Per bone, per drawing: Synfig's (origin, angle deg, scalelx) relative to the parent."""
    out = {}
    for b in BONES:
        rows = []
        for d, (O, A_, s) in enumerate(b.anim):
            if b.parent is None:
                o, a = O, A_
            else:
                Op, Ap, sp = b.parent.anim[d]
                lo = rot(sub(O, Op), -Ap)
                o, a = (lo[0] / sp, lo[1]), A_ - Ap
            rows.append([o, math.degrees(a), s])
        for i in range(1, len(rows)):                       # unwrap: no 360-degree spins between keys
            while rows[i][1] - rows[i - 1][1] > 180: rows[i][1] -= 360
            while rows[i][1] - rows[i - 1][1] < -180: rows[i][1] += 360
        out[b.name] = rows
    return out

# ------------------------------------------------------------------ artwork (rest pose, POPP local px)
class V:
    __slots__ = ('p', 'w', 'corner', 'width')
    def __init__(self, p, w, corner=False, width=1.0):
        self.p, self.w, self.corner, self.width = p, w, corner, width

def normw(w):
    w = {k: v for k, v in w.items() if v > 1e-4}
    t = sum(w.values())
    return {k: v / t for k, v in w.items()}

def spine_w(s):
    """Weights along the spine for a torso point at spine fraction s."""
    j1, j2, h = 1 / 3, 2 / 3, .12
    if s <= j1 - h: return {'pelvis': 1}
    if s < j1 + h:
        t = smooth(j1 - h, j1 + h, s); return {'pelvis': 1 - t, 'spine': t}
    if s <= j2 - h: return {'spine': 1}
    if s < j2 + h:
        t = smooth(j2 - h, j2 + h, s); return {'spine': 1 - t, 'chest': t}
    return {'chest': 1}

def torso_w(s, w, hem=None):
    """Spine blend, the hem rows to the lag twins. Like POPP's torsoPts, the torso follows the spine only; the shoulder
    lead is carried by the shoulder-mass capsule (chest -> clavicle), not by dragging the vest's shoulder rows."""
    ww = dict(spine_w(s))
    if hem:
        tw, frac = hem
        if 'pelvis' in ww and frac > 0:
            m = ww['pelvis'] * frac
            ww['pelvis'] -= m; ww[tw] = ww.get(tw, 0) + m
    return normw(ww)

def torso_pts(rows, hem=None):
    """POPP torsoPts on the straight rest spine; rows [s, half width, corner?, front extra, back extra]."""
    F, B = [], []
    for r in rows:
        s, hw = r[0], r[1]
        corner = bool(r[2]) if len(r) > 2 else False
        fe = r[3] if len(r) > 3 else 0
        be = r[4] if len(r) > 4 else 0
        hm = hem(s) if hem else None
        wf, wb = hw * kF + fe, -(hw * kB + be)
        F.append(V(atS(s, wf), torso_w(s, wf, hm), corner))
        B.append(V(atS(s, wb), torso_w(s, wb, hm), corner))
    return F + B[::-1]

def ring(center_fn, n, r, a0, a1, wfn):
    """Points on an arc (for caps and capsules)."""
    out = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        out.append(V(add(center_fn, (math.cos(a) * r, math.sin(a) * r)), wfn))
    return out

def limb(p0, p1, wf, u0, u1, wfn, cap0='round', cap1='round', n=14, ext=0.0):
    """POPP skin() on a straight rest limb from p0 (u=0) to p1 (u=1): a closed outline, round or flat caps.
    wfn(u) -> weights."""
    d = norm(sub(p1, p0)); nrm = (-d[1], d[0]); Lr = ln(sub(p1, p0))
    def at(u, extra=0.0): return add(p0, mul(d, u * Lr + extra))
    us = [u0 + (u1 - u0) * k / (n - 1) for k in range(n)]
    Ls, Rs = [], []
    for k, u in enumerate(us):
        w = wf(u) / 2
        c = at(u, ext if k == n - 1 else 0.0)
        Ls.append(V(add(c, mul(nrm, w)), wfn(u)))
        Rs.append(V(add(c, mul(nrm, -w)), wfn(u)))
    pts = []
    a_n = math.atan2(nrm[1], nrm[0])
    if cap0 == 'round':                   # half disc behind u0, from the R side round to the L side
        w0 = wf(u0) / 2; c0 = at(u0)
        for i in range(1, 4):
            a = a_n + math.pi - (math.pi * i / 4)
            pts.append(V(add(c0, (math.cos(a) * w0, math.sin(a) * w0)), wfn(u0)))
    else:
        Rs[0].corner = Ls[0].corner = True
    pts += Ls
    if cap1 == 'round':
        w1 = wf(u1) / 2; c1 = at(u1, ext)
        for i in range(1, 4):
            a = a_n - (math.pi * i / 4)
            pts.append(V(add(c1, (math.cos(a) * w1, math.sin(a) * w1)), wfn(u1)))
    else:
        Rs[-1].corner = Ls[-1].corner = True
    pts += Rs[::-1]
    return pts, (Ls, Rs, at, nrm)

def capsule(a, b, ra, rb, wfn, n=4):
    d = norm(sub(b, a)); an = math.atan2(d[1], d[0])
    pts = []
    for i in range(n + 1):                       # around b (the tip)
        t = an - math.pi / 2 + math.pi * i / n
        pts.append(V(add(b, (math.cos(t) * rb, math.sin(t) * rb)), wfn(1)))
    for i in range(n + 1):                       # around a
        t = an + math.pi / 2 + math.pi * i / n
        pts.append(V(add(a, (math.cos(t) * ra, math.sin(t) * ra)), wfn(0)))
    return pts

def ellipse(c, rx, ry, rr, wfn, n=8):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        q = rot((math.cos(t) * rx, math.sin(t) * ry), rr)
        pts.append(V(add(c, q), wfn))
    return pts

def arc_line(c, r, a0, a1, wfn, n=6):
    return [V(add(c, (math.cos(a0 + (a1 - a0) * i / (n - 1)) * r, math.sin(a0 + (a1 - a0) * i / (n - 1)) * r)), wfn) for i in range(n)]

# ---- frames for rigid parts: local point lists -> rest world (POPP px), one bone
def rigid(pts, origin, angle, scale, wname, flip=False, corners=True):
    out = []
    for q in pts:
        x, y = q[0] * scale, q[1] * scale
        if flip: y = -y
        out.append(V(add(origin, rot((x, y), angle)), {wname: 1}, corners and len(q) > 2 and bool(q[2])))
    return out

SHAPES = []          # (kind, name, verts, loop, style)  in draw order; groups open/close with ('group', ...)
def shape(name, verts, fill, ol=0.0, loop=True):
    SHAPES.append(('shape', name, verts, loop, {'fill': fill, 'ol': ol}))
def union(name, parts, fill, ol):
    """POPP P.shape([paths], col, ol): outlines of every path under the fills of every path = one union outline."""
    SHAPES.append(('union', name, parts, True, {'fill': fill, 'ol': ol}))
def line(name, verts, w, col=INK, alpha=1.0):
    SHAPES.append(('line', name, verts, False, {'w': w, 'col': col, 'alpha': alpha}))
def group(name, amount=None):
    SHAPES.append(('group', name, None, None, {'amount': amount}))
def end():
    SHAPES.append(('end', None, None, None, None))

def shade(hexc, k):
    h = hexc.lstrip('#'); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    f = (lambda c: c + (255 - c) * k) if k > 0 else (lambda c: c * (1 + k))
    return '#%02x%02x%02x' % tuple(int(round(f(c))) for c in (r, g, b))

# ---- POPP point lists (pop_people.js, read-only port)
HEAD = [[-.20, .02], [-.42, -.28], [-.44, -.62], [-.28, -.92], [.02, -1.02], [.28, -.92], [.38, -.72], [.40, -.56], [.39, -.32], [.38, -.16], [.30, -.03], [.08, .05]]
NOSE_SAM = [[.36, -.62], [.50, -.46], [.57, -.36], [.55, -.30], [.47, -.28], [.37, -.30]]
HAIR_SIDE = [[-.24, -.24], [-.40, -.36], [-.47, -.62], [-.41, -.88], [-.22, -1.05], [.06, -1.11], [.31, -1.05], [.45, -.92], [.48, -.80],
             [.38, -.78], [.24, -.83], [.10, -.80], [.03, -.70], [.07, -.56], [.06, -.42], [.0, -.40], [-.03, -.56], [-.12, -.62], [-.20, -.44]]
COWLICK = [[-.31, -1.0], [-.38, -1.18], [-.29, -1.12], [-.22, -1.21], [-.17, -1.04]]
BEARD = [[-.06, -.32], [.03, -.30], [.10, -.17], [.20, -.115], [.31, -.12], [.38, -.10], [.41, -.04], [.37, .03], [.24, .085], [.06, .085], [-.12, .02], [-.16, -.16]]
TACHE = [[.25, -.212], [.33, -.236], [.43, -.236], [.46, -.206], [.40, -.198], [.32, -.20], [.26, -.193]]
PALM = [[-.05, -.12], [.14, -.17], [.40, -.17], [.48, -.07], [.47, .1], [.40, .17], [.14, .17], [-.05, .12]]

def build_art():
    SKIN, SHIRT, VEST, TROU = C['skin'], C['top']['shirt'], C['top']['color'], C['bottom']['color']
    LC = C['bottom']['lines']
    b = C['body']; e = C['top']['ease']; turn = TURN
    belly = b['belly'] * (.4 + .6 * turn)
    off = b['sh'] * .5 * turn
    hw = b['hip'] + e
    neckW = C['neckW']

    # ----------------------------------------------------------- an arm (POPP drawArm0, vest top: rolled sleeves)
    def arm(s, label):
        sh = SHR[s]; wr = add(sh, (0, A))
        aw = C['armW']
        awf = wkeys([[0, aw['up']], [.25, aw['up'] * .97], [.5, aw['el']], [.68, aw['fo']], [1, aw['wr']]])
        def w_arm(u):
            t = smooth(.30, .70, u)
            return normw({'uarm' + s: 1 - t, 'farm' + s: t})
        Ls = .6; es = C['top']['sleeveEase']
        def w_slv(u):
            ww = w_arm(u); r = clamp((u - (Ls - .35)) / .35, 0, 1)
            return normw({'uarm' + s: ww.get('uarm' + s, 0) * (1 - r), 'slvU' + s: ww.get('uarm' + s, 0) * r,
                          'farm' + s: ww.get('farm' + s, 0) * (1 - r), 'slvL' + s: ww.get('farm' + s, 0) * r})
        group(label)
        sk, (_, _, at, nrm) = limb(sh, wr, awf, 0, 1, w_arm, 'round', 'round', n=16)
        shape('arm%s skin' % s, sk, SKIN)
        sw = wkeys([[0, aw['up'] + es + 6], [Ls * .6, aw['up'] + es], [Ls, aw['up'] + es + 6]])
        sl, (sL, sR, _, _) = limb(sh, wr, sw, 0, Ls, w_slv, 'round', 'flat', n=12)
        shape('arm%s sleeve' % s, sl, SHIRT)
        rb, (rL, rR, _, _) = limb(sh, wr, lambda u: sw(u) + 9, Ls - .09, Ls + .01, w_slv, 'flat', 'flat', n=4)
        shape('arm%s roll' % s, rb, SHIRT)
        line('arm%s roll top' % s, [rL[0], V(lerp2(rL[0].p, rR[0].p, .5), rL[0].w), rR[0]], .9)
        line('arm%s roll end' % s, [rL[-1], V(lerp2(rL[-1].p, rR[-1].p, .5), rL[-1].w), rR[-1]], .9)
        # inner seam of the sleeve: edge(sl, 'R', .55, .9, 6)
        seam = []
        for k in range(len(sR)):
            f = k / (len(sR) - 1)
            if .55 <= f <= .9:
                u = f * Ls; c = at(u); q = sR[k].p
                seam.append(V(lerp2(q, c, 6 / max(1, sw(u) / 2)), sR[k].w))
        line('arm%s seam' % s, seam, .8)
        # forearm highlight: edge(sk, 'L', .62, .72, fo * .2), white
        hl = []
        for u in [.62, .655, .69, .72]:
            c = at(u); w = awf(u) / 2; q = add(c, mul(nrm, w))
            hl.append(V(lerp2(q, c, aw['fo'] * .2 / max(1, w)), w_arm(u)))
        line('arm%s highlight' % s, hl, 1.1, '#ffffff', .95)
        hand(s)
        end()

    # ----------------------------------------------------------- a hand: palm + two-segment fingers + thumb, one union
    def hand(s):
        flip = s == 'F'
        hb = BY['hand' + s]
        # rest frame in POPP px: wrist, pointing down
        wr = add(SHR[s], (0, A))
        ang = math.pi / 2                       # POPP hand angle: down
        H = H0; r = .07 * H
        parts = [rigid(PALM, wr, ang, H, 'hand' + s, flip, corners=False)]
        def seg_caps(base, lens, rad, names):
            out = []; p = base
            for i, (l, nm) in enumerate(zip(lens, names)):
                q = add(p, rot((l * H, 0), ang))
                ra, rb_ = (rad * (.94 if i else 1), rad * (.9 if i else .97))
                out.append(capsule(p, q, ra, rb_, lambda u, nm=nm: {nm: 1}))
                p = q
            return out
        for i in range(4):
            bx, by = FB[i][0] * H, FB[i][1] * H
            base = add(wr, rot((bx, -by if flip else by), ang))
            parts += seg_caps(base, FINGER_REST[i], r, ['f%d%sa' % (i, s), 'f%d%sb' % (i, s)])
        base = add(wr, rot((.1 * H, .15 * H if flip else -.15 * H), ang))
        parts += seg_caps(base, THUMB_REST, r * 1.1, ['th%sa' % s, 'th%sb' % s])
        union('hand%s' % s, parts, SKIN, 1)

    # ----------------------------------------------------------- a battered lace shoe on the foot bone (drawLace)
    def shoe(s):
        sh = C['shoes']; k = C['shoe']; G = C['ankle']
        sT = .075 * k; gy = G - sT; cl = -.10 * k; sag = .035 * k if sh.get('worn') else 0
        col, sole, shd, lace = sh['color'], sh['sole'], sh['shade'], sh['lace']
        ank = add(HIPR[s], (0, L)); nm = 'foot' + s
        R = lambda pts, corners=True: rigid(pts, ank, 0.0, 1.0, nm, False, corners)
        K = lambda pts: [[q[0] * k, q[1]] + ([1] if len(q) > 2 else []) for q in pts]
        up = [[-.27 * k, gy + 1, 1], [-.30 * k, (gy + cl) * .5], [-.24 * k, cl + sag], [-.05 * k, cl + .05 * k], [.08 * k, cl + .02 * k], [.17 * k, cl + .07 * k],
              [.33 * k, gy - .20 * k], [.55 * k, gy - .18 * k], [.71 * k, gy - .10 * k], [.75 * k, gy + 1, 1]]
        so = [[-.29 * k, gy, 1], [.68 * k, gy, 1], [.77 * k, gy - .02 * k], [.77 * k, G - .02 * k], [.70 * k, G, 1], [-.26 * k, G, 1], [-.29 * k, G - .03 * k]]
        group('shoe ' + s)
        union('shoe%s upper' % s, [R(up)], col, 1)
        union('shoe%s sole' % s, [R(so)], sole, 1)
        shape('shoe%s lining' % s, R([[-.21 * k, cl + .015 * k + sag], [-.05 * k, cl + .055 * k], [.07 * k, cl + .035 * k], [-.04 * k, cl + .09 * k], [-.19 * k, cl + .06 * k + sag]]), shd)
        line('shoe%s toe cap' % s, R([[.47 * k, gy], [.51 * k, gy - .12 * k], [.63 * k, gy - .145 * k]]), .8)
        line('shoe%s heel seam' % s, R([[-.13 * k, gy], [-.12 * k, cl + .16 * k]]), .7)
        l0, l1 = (.10 * k, cl + .09 * k), (.31 * k, gy - .18 * k)
        for i in range(3):
            c = lerp2(l0, l1, .12 + i * .34)
            line('shoe%s lace %d' % (s, i), R([add(c, (-.04 * k, -.025 * k)), add(c, (.035 * k, .045 * k))]), .9, lace)
        for j, (cx, rr) in enumerate([(.04 * k, -.5), (.15 * k, .5)]):
            pts = ellipse((cx, cl + .045 * k), .055 * k, .03 * k, rr, {nm: 1})
            line('shoe%s bow %d' % (s, j), pts + [pts[0]], .85, lace)
        line('shoe%s lace end' % s, R([[.10 * k, cl + .07 * k], [.07 * k, cl + .13 * k], [.05 * k, cl + .17 * k]]), .8, lace)
        line('shoe%s lace end 2' % s, R([[.11 * k, cl + .07 * k], [.17 * k, cl + .14 * k], [.15 * k, cl + .22 * k], [.18 * k, cl + .25 * k]]), .8, lace)
        line('shoe%s crease' % s, R([[.36 * k, gy - .17 * k], [.40 * k, gy - .12 * k], [.38 * k, gy - .06 * k]]), .75)
        line('shoe%s crease 2' % s, R([[.43 * k, gy - .17 * k], [.46 * k, gy - .13 * k]]), .7)
        for j, (cx, cy, rx, ry, rr) in enumerate([(.62 * k, gy - .07 * k, .06 * k, .025 * k, -.3), (-.22 * k, gy - .06 * k, .04 * k, .022 * k, .4), (.20 * k, gy - .10 * k, .03 * k, .015 * k, .2)]):
            shape('shoe%s scuff %d' % (s, j), [V(add(ank, q.p), q.w) for q in ellipse((cx, cy), rx, ry, rr, {nm: 1})], sh.get('scuffCol', '#a08f80'))
        end()

    # ----------------------------------------------------------- a trouser leg (wide, flat hem over the shoe)
    def leg(s, near):
        bw = C['bottom']['w']
        tw = wkeys([[0, bw[0]], [.5, bw[1]], [.88, bw[2]], [1, bw[2] * 1.02]])
        hip = HIPR[s]; ank = add(hip, (0, L))
        def w_leg(u):
            t = smooth(.34, .66, u); r = clamp((u - .5) / .5, 0, 1)
            return normw({'thigh' + s: (1 - t) * (1 - r), 'cufT' + s: (1 - t) * r, 'shin' + s: t * (1 - r), 'cufS' + s: t * r})
        shoe(s)
        group('leg ' + s)
        sk, (Ls_, Rs_, at, nrm) = limb(hip, ank, tw, 0, 1, w_leg, 'round', 'flat', n=18, ext=C['ankle'] * .72)
        if near:
            pel = torso_pts([[-.24, b['hip'] + 10 - 6], [-.06, b['hip'] + 10], [.08, b['hip'] + 10 - 1], [.17, b['waist'] + 10, 1]])
            union('trousers %s + seat' % s, [sk, pel], TROU, 0)
        else:
            shape('trousers ' + s, sk, TROU)
        # which side faces the other leg: the near leg (B, behind in the stride) shows its front edge; the crease is
        # inset on the side away from the other knee (POPP sideToward)
        front = Rs_ if nrm[0] < 0 else Ls_          # the +x side on the straight rest leg
        back = Ls_ if front is Rs_ else Rs_
        def edge(arr, a, b_, inset):
            out = []; n = len(arr)
            for k_ in range(n):
                f = k_ / (n - 1)
                if a <= f <= b_:
                    c = at(f); q = arr[k_].p
                    out.append(V(lerp2(q, c, inset / max(1, tw(f) / 2)) if inset else q, arr[k_].w))
            return out
        if near: line('leg%s edge' % s, edge(front, .16, .97, 0), 1, LC)
        line('leg%s crease' % s, edge(back if near else front, .58, .9, bw[1] * .36), .9, LC)
        hemL, hemR = Ls_[-1], Rs_[-1]
        mid = V(add(lerp2(hemL.p, hemR.p, .5), (0, 2)), hemL.w)
        line('leg%s hem' % s, [V(sub(hemL.p, (0, 2)), hemL.w), mid, V(sub(hemR.p, (0, 2)), hemR.w)], .9, LC)
        end()

    # ================================================================ draw order (POPP drawPerson)
    group('Sam')
    group('arm B (behind)', amount='armB_back')
    arm('B', 'arm B')
    end()
    leg('F', False)
    leg('B', True)
    wb = (b['waist'] + 10)
    line('waistband', [V(atS(.15, -wb * (1 - .38 * turn)), torso_w(.15, -wb)), V(atS(.13, 0), torso_w(.13, 0)), V(atS(.15, wb * (1 - .2 * turn)), torso_w(.15, wb))], .9, LC)
    pw = (b['hip'] + 10) * (1 - .2 * turn)
    line('pocket', [V(atS(.12, pw * .5), torso_w(.12, pw * .5)), V(atS(0, pw * .72), torso_w(0, pw * .72)), V(atS(-.06, pw * .98), torso_w(-.06, pw * .98))], .9, LC)

    # ---- torso: bare torso, neck, shirt, vest, V-neck, collar (drawTorso, vest)
    group('torso')
    shape('torso skin', torso_pts([[-.08, b['hip'] * .9], [0, b['hip']], [.42, b['waist'], 0, belly], [.74, b['chest']], [.9, b['sh']], [1.0, b['sh'] * .78], [1.06, neckW * .6]]), SKIN)
    nb, hbz = NECKR, add(HEADR, mul(sub(NECKR, HEADR), .05))
    shape('neck', capsule(nb, hbz, neckW * .5, neckW * .46, lambda u: {'neck': 1} if u > .5 else {'neck': .5, 'chest': .5}), SKIN)
    tails = lambda s: ('hemT', 1.0) if s < -.05 else (('hemT', .3) if s < .35 else None)
    hemv = lambda s: ('hemV', 1.0) if s < .05 else (('hemV', .35) if s < .25 else None)
    shape('shirt', torso_pts([[-.12, hw - 4, 1, belly * .9], [.3, b['waist'] + e - 2, 0, belly], [.8, b['chest'] + e - 2], [.95, b['sh'] + e * .4], [1.02, b['sh'] * .66], [1.05, neckW * .62]], tails), SHIRT)
    def tl(s, w, hm): return V(atS(s, w), torso_w(s, w, hm))
    line('shirt tails hem', [tl(-.10, -(hw - 4) * .92 * kB, ('hemT', 1)), tl(-.125, off * .3, ('hemT', 1)), tl(-.10, (hw - 4) * .92 * kF + belly * .5, ('hemT', 1))], .9)
    lo = -.03
    shape('vest', torso_pts([[lo, hw, 1, belly * .9], [lo + .2, b['waist'] + e, 0, belly * 1.1], [.5, b['waist'] + e - 1, 0, belly], [.76, b['chest'] + e - 3], [.9, b['sh'] + e * .05], [.98, b['sh'] * .62], [1.01, neckW * .64]], hemv), VEST)
    line('vest hem', [tl(lo + .07, -hw * kB, ('hemV', 1)), tl(lo + .055, off * .3, ('hemV', 1)), tl(lo + .07, hw * kF + belly * .6, ('hemV', 1))], .9)
    for i in range(-2, 3):
        x = i * hw * .3 + off * .3
        line('vest rib %d' % (i + 2), [tl(lo + .012, x, ('hemV', 1)), tl(lo + .055, x, ('hemV', 1))], .7)
    vb, vx = .58, off + belly * .4
    Vp = [tl(1.02, -neckW * .66, None), tl(1.02, neckW * .66 + off * .4, None), tl(vb, vx, None)]
    for q in Vp: q.corner = True
    shape('V-neck', Vp, SHIRT)
    line('V-neck left', [Vp[0], Vp[2]], .9); line('V-neck right', [Vp[1], Vp[2]], .9)
    line('V-neck rib left', [tl(.99, -neckW * .66 - 7, None), tl(vb - .05, vx, None)], .7)
    line('V-neck rib right', [tl(.99, neckW * .66 + off * .4 + 7, None), tl(vb - .05, vx, None)], .7)
    line('placket', [tl(1.0, off * .5, None), tl(vb + .03, vx, None)], .8)
    bt = atS(.80, off * .62 + 3)
    shape('button', ellipse(bt, 2.4, 2.4, 0, torso_w(.80, off * .62 + 3), n=6), INK)
    cw = neckW
    cl_ = [tl(1.035, -cw * .62, None), tl(.94, -cw * .12 + off * .35, None), tl(.965, -cw * .95 + off * .1, None)]
    cr_ = [tl(1.035, cw * .62 + off * .35, None), tl(.94, cw * .22 + off * .5, None), tl(.965, cw * 1.05 + off * .45, None)]
    cl_[0].corner = cl_[1].corner = cr_[0].corner = cr_[1].corner = True
    union('collar', [cl_, cr_], SHIRT, 1)
    line('vest wear 1', [tl(.26, off + hw * .30, None), tl(.19, off + hw * .46, None)], .7)
    line('vest wear 2', [tl(.32, -hw * .28 * kB, None), tl(.25, -hw * .44 * kB, None)], .7)
    # the shoulder mass (drawShoulderMass): a vest capsule from the chest's shoulder (POPP sh0) to the leading
    # shoulder, shown only on drawings where the shoulder leads (POPP skips it otherwise). Only F leads in reach_v2.
    rr = (C['armW']['up'] + C['top']['sleeveEase'] + 6) * .5
    for s in 'F':
        group('shoulder mass ' + s, amount='shm' + s)
        shape('shoulder mass ' + s, capsule(SHR[s], SHR[s], rr * 1.05, rr, lambda u, s=s: {'shm' + s: 1} if u < .5 else {'uarm' + s: 1}, n=5), VEST)
        end()
    end()

    # ---- head (drawHead, profile): rigid on the head bone
    group('head')
    h = C['head']; hk_ = C['headK']
    HD = lambda pts, corners=True: rigid(pts, HEADR, 0.0, h, 'head', False, corners)
    head_pts = [[q[0] * hk_[0], q[1] * (hk_[2] if q[1] > -.2 else hk_[1])] for q in HEAD]
    union('head + nose', [HD(head_pts), HD(NOSE_SAM)], SKIN, 0)
    line('nose line', HD([NOSE_SAM[-2], NOSE_SAM[-1], [.34, -.34]]), .9)
    ear = [V(add(HEADR, q.p), {'head': 1}) for q in ellipse((-.06 * h, -.44 * h), .11 * h, .14 * h, 0, {'head': 1})]
    shape('ear', ear, SKIN)
    line('ear line', [V(add(HEADR, q.p), {'head': 1}) for q in arc_line((-.05 * h, -.44 * h), .07 * h, -1.2, 1.4, {'head': 1})], .9)
    ey = (.22 * h, (C['face'].get('eyeY', -.56)) * h)
    shape('eye', [V(add(HEADR, q.p), {'head': 1}) for q in ellipse((ey[0], ey[1] + .01 * h), .058 * h, .058 * h, 0, {'head': 1}, n=6)], INK)
    line('eyelid', [V(add(HEADR, p), {'head': 1}) for p in [(ey[0] - .09 * h, ey[1] - .02 * h), (ey[0], ey[1] - .075 * h), (ey[0] + .09 * h, ey[1] - .04 * h)]], 1)
    line('brow', HD([[.10, -.70 + .01], [.20, -.74 - .03], [.32, -.70 - .10]]), 1.3)
    union('beard', [HD(BEARD), HD(TACHE)], C['face']['beard'], 0)
    shape('mouth', [V(add(HEADR, q.p), {'head': 1}) for q in ellipse((.30 * h, -.165 * h), .03 * h, .038 * h, 0, {'head': 1}, n=6)], '#5b1020', 1)   # 'longing': POPP DARK, inked
    hc = C['hair']['color']
    union('hair', [HD(HAIR_SIDE), HD(COWLICK)], hc, 0)
    line('hair shine', HD([[.30, -.98], [.12, -1.0], [-.06, -.96]]), .8, shade(hc, .28))
    end()

    # ---- arms in front: F, then B while it is in front (drawings 0-2)
    arm('F', 'arm F')
    group('arm B (in front)', amount='armB_front')
    arm('B', 'arm B')
    end()
    end()

# ------------------------------------------------------------------ Synfig XML
def f6(x): return ('%.6f' % x).rstrip('0').rstrip('.') if abs(x) > 1e-9 else '0'
def vec(p): return '<vector><x>%s</x><y>%s</y></vector>' % (f6(p[0]), f6(p[1]))
def col(hexc, a=1.0):
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return '<color><r>%s</r><g>%s</g><b>%s</b><a>%s</a></color>' % (f6(r), f6(g), f6(b), f6(a))

def tangents(pts, loop):
    """Catmull-Rom (POPP blob/curve, tension 1): hermite tangent = (next - prev) / 2; corners and straight 2-point
    lines get zero tangents."""
    n = len(pts); out = []
    for i in range(n):
        if pts[i].corner or n == 2: out.append((0.0, 0.0)); continue
        if loop: a, b = pts[(i - 1) % n].p, pts[(i + 1) % n].p
        else: a, b = pts[max(0, i - 1)].p, pts[min(n - 1, i + 1)].p
        out.append(mul(sub(b, a), .5))
    return out

def blinepoint_xml(p, t, width=1.0):
    return ('<composite type="bline_point"><point>%s</point><width><real value="%s"/></width><origin><real value="0.5"/></origin>'
            '<split><bool value="false"/></split><t1>%s</t1><t2>%s</t2><split_radius><bool value="true"/></split_radius>'
            '<split_angle><bool value="false"/></split_angle></composite>') % (vec(p), f6(width), vec(t), vec(t))

FLAGS = ('<translate><bool value="true"/></translate><rotate><bool value="true"/></rotate><skew><bool value="true"/></skew>'
         '<scale_x><bool value="true"/></scale_x><scale_y><bool value="true"/></scale_y>')

def vertex_xml(v, t_popp):
    """A spline vertex linked to its bone(s): one Bone Link, or a Weighted Average of Bone Links."""
    P, T = Wp(v.p), Wd(t_popp)
    links = []
    for nm, w in sorted(v.w.items()):
        bn = BY[nm]
        lp, lt = bn.local(P), bn.local_dir(T)
        links.append((w, '<bone_link type="bline_point"><bone><bone_valuenode type="bone_object" guid="%s"/></bone><base_value>%s</base_value>%s</bone_link>'
                      % (bn.guid, blinepoint_xml(lp, lt, v.width), FLAGS)))
    if len(links) == 1: return links[0][1]
    return '<weighted_average type="weighted_bline_point">' + ''.join(
        '<entry><composite type="weighted_bline_point"><weight><real value="%s"/></weight><value>%s</value></composite></entry>' % (f6(w), x)
        for w, x in links) + '</weighted_average>'

DEFS = []
def export_bline(id_, verts, loop):
    t = tangents(verts, loop)
    DEFS.append('<bline type="bline_point" loop="%s" id="%s">\n%s\n</bline>' % ('true' if loop else 'false', id_,
                '\n'.join('<entry>%s</entry>' % vertex_xml(v, tt) for v, tt in zip(verts, t))))
    return id_

def layer(kind, desc, params, amount='1'):
    return '<layer type="%s" active="true" exclude_from_rendering="false" version="%s" desc="%s">%s%s</layer>' % (
        kind, {'region': '0.1', 'outline': '0.3', 'group': '0.3', 'import': '0.1', 'skeleton': '0.1'}.get(kind, '0.1'), desc.replace('&', 'and'),
        '<param name="amount">%s</param>' % amount, params)

def region_xml(desc, bid, fill):
    return layer('region', desc, '<param name="blend_method"><integer value="0"/></param><param name="color">%s</param>'
                 '<param name="origin">%s</param><param name="invert"><bool value="false"/></param><param name="antialias"><bool value="true"/></param>'
                 '<param name="feather"><real value="0"/></param><param name="blurtype"><integer value="1"/></param>'
                 '<param name="winding_style"><integer value="0"/></param><param name="bline" use="%s"/>' % (col(fill), vec((0, 0)), bid), '<real value="1"/>')

def outline_xml(desc, bid, color, width_px, alpha=1.0):
    return layer('outline', desc, '<param name="blend_method"><integer value="0"/></param><param name="color">%s</param>'
                 '<param name="origin">%s</param><param name="invert"><bool value="false"/></param><param name="antialias"><bool value="true"/></param>'
                 '<param name="feather"><real value="0"/></param><param name="blurtype"><integer value="1"/></param>'
                 '<param name="winding_style"><integer value="0"/></param><param name="bline" use="%s"/>'
                 '<param name="width"><real value="%s"/></param><param name="expand"><real value="0"/></param>'
                 '<param name="sharp_cusps"><bool value="false"/></param><param name="round_tip[0]"><bool value="true"/></param>'
                 '<param name="round_tip[1]"><bool value="true"/></param><param name="homogeneous_width"><bool value="true"/></param>'
                 % (col(color, alpha), vec((0, 0)), bid, f6(width_px / UNIT)), '<real value="1"/>')

def group_open(desc, amount_xml='<real value="1"/>'):
    return ('<layer type="group" active="true" exclude_from_rendering="false" version="0.3" desc="%s"><param name="amount">%s</param>'
            '<param name="blend_method"><integer value="0"/></param><param name="origin">%s</param>'
            '<param name="transformation"><composite type="transformation"><offset>%s</offset><angle><angle value="0"/></angle>'
            '<skew_angle><angle value="0"/></skew_angle><scale>%s</scale></composite></param><param name="canvas"><canvas>'
            % (desc, amount_xml, vec((0, 0)), vec((0, 0)), vec((1, 1))))
GROUP_CLOSE = ('</canvas></param><param name="time_dilation"><real value="1"/></param><param name="time_offset"><time value="0s"/></param>'
               '<param name="children_lock"><bool value="false"/></param><param name="outline_grow"><real value="0"/></param>'
               '<param name="z_range"><bool value="false"/></param><param name="z_range_position"><real value="0"/></param>'
               '<param name="z_range_depth"><real value="0"/></param><param name="z_range_blur"><real value="0"/></param></layer>')

def animated(type_, values, times, interp, enc):
    if all(enc(v) == enc(values[0]) for v in values): return enc(values[0])
    w = []
    for v, t in zip(values, times):
        w.append('<waypoint time="%df" before="%s" after="%s">%s</waypoint>' % (t, interp, interp, enc(v)))
    return '<animated type="%s">%s</animated>' % (type_, ''.join(w))

def write(interp, path, params, starts, z_switch):
    real = lambda v: '<real value="%s"/>' % f6(v)
    angle = lambda v: '<angle value="%s"/>' % f6(v)
    bones_xml = ['<bone_root type="bone_object" guid="%s"/>' % guid('root')]
    for b in BONES:
        rows = params[b.name]
        par = b.parent.guid if b.parent else guid('root')
        bones_xml.append(
            '<bone type="bone_object" guid="%s"><name><string>%s</string></name><parent><bone_valuenode type="bone_object" guid="%s"/></parent>'
            '<origin>%s</origin><angle>%s</angle><scalelx>%s</scalelx><width>%s</width><scalex><real value="1"/></scalex>'
            '<tipwidth>%s</tipwidth><bone_depth><real value="0"/></bone_depth><length>%s</length></bone>' % (
                b.guid, b.name, par,
                animated('vector', [r[0] for r in rows], starts, interp, vec),
                animated('angle', [r[1] for r in rows], starts, interp, angle),
                animated('real', [r[2] for r in rows], starts, interp, real),
                real(b.width * .6), real(b.width * .5), real(b.rest_len)))
    # the layers
    out = []
    import itertools
    seq = itertools.count()
    for kind, name, verts, loop, st in SHAPES:
        if kind == 'group':
            am = st['amount']
            amx = '<real value="1"/>'
            if am:
                vals = z_switch[am]
                amx = '<animated type="real">%s</animated>' % ''.join(
                    '<waypoint time="%df" before="constant" after="constant"><real value="%s"/></waypoint>' % (t, f6(v)) for v, t in zip(vals, starts))
            out.append(group_open(name, amx))
        elif kind == 'end':
            out.append(GROUP_CLOSE)
        elif kind == 'shape':
            bid = 'sp%03d' % next(seq)
            export_bline(bid, verts, True)
            if st['ol']: out.append(outline_xml(name + ' line', bid, INK, 2 * LW * st['ol']))
            out.append(region_xml(name, bid, st['fill']))
        elif kind == 'union':
            ids = []
            for part in verts:
                bid = 'sp%03d' % next(seq); export_bline(bid, part, True); ids.append(bid)
            out.append(group_open(name))
            if st['ol']:
                for i, bid in enumerate(ids): out.append(outline_xml('%s line %d' % (name, i), bid, INK, 2 * LW * st['ol']))
            for i, bid in enumerate(ids): out.append(region_xml('%s %d' % (name, i), bid, st['fill']))
            out.append(GROUP_CLOSE)
        elif kind == 'line':
            if len(verts) < 2: continue
            bid = 'sp%03d' % next(seq)
            export_bline(bid, verts, False)
            out.append(outline_xml(name, bid, st['col'], LW * st['w'], st['alpha']))
    skel = layer('skeleton', 'skeleton (bones; not rendered)', '<param name="name"><string>Sam</string></param><param name="bones"><static_list type="bone_object">%s</static_list></param>'
                 % ''.join('<entry><bone type="bone_object" guid="%s"/></entry>' % b.guid for b in BONES), '<real value="0.5"/>')
    skel = skel.replace('exclude_from_rendering="false"', 'exclude_from_rendering="true"', 1)
    stage = layer('import', 'stage (shared backdrop, from reach_page.html mode stage)',
                  '<param name="blend_method"><integer value="0"/></param><param name="tl">%s</param><param name="br">%s</param>'
                  '<param name="c"><integer value="3"/></param><param name="gamma_adjust"><real value="1"/></param>'
                  '<param name="filename"><string>stage.png</string></param><param name="time_offset"><time value="0s"/></param>'
                  % (vec((-9.6, 5.4)), vec((9.6, -5.4))), '<real value="1"/>')
    head = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<canvas version="1.2" width="%d" height="%d" xres="2834.645669" yres="2834.645669" view-box="-9.6 5.4 9.6 -5.4" antialias="1" '
            'fps="%d" begin-time="0f" end-time="%df" bgcolor="0.886275 0.898039 0.917647 1.000000">\n'
            '<name>Sam reach (%s) - rig trial</name>\n<desc>Sam as a Synfig bone rig playing POPP reach_v2. Generated by build_sam_sif.py; '
            'do not edit by hand if you want to regenerate.</desc>\n' % (ST['w'], ST['h'], FPS, SPAN_FRAMES - 1, interp))
    kfs = ''.join('<keyframe time="%df" active="true">drawing %d</keyframe>\n' % (t, i) for i, t in enumerate(starts))
    xml = (head + kfs + '<bones>\n' + '\n'.join(bones_xml) + '\n</bones>\n<defs>\n' + '\n'.join(DEFS) + '\n</defs>\n'
           + stage + '\n' + '\n'.join(out) + '\n' + skel + '\n</canvas>\n')
    open(path, 'w').write(xml)
    return len(xml)

def main():
    build_skeleton()
    for r in J['drawings']: pose_drawing(r)
    params = bone_params()
    build_art()
    ex = J['exposure']
    starts, t = [], 0
    for e in ex: starts.append(t); t += e['frames']
    # the back arm: in front of the torso while its key says z 'front', behind it while 'back' (POPP drawPerson)
    zb = [r['aB']['z'] for r in J['drawings']]
    z_switch = {'armB_back': [1.0 if z == 'back' else 0.0 for z in zb], 'armB_front': [0.0 if z == 'back' else 1.0 for z in zb]}
    for s in 'FB':
        z_switch['shm' + s] = [1.0 if r['sh0'] and math.dist(r['sh0'][s], r['a' + s]['sh']) >= 1 else 0.0 for r in J['drawings']]
    for interp, nm in [('constant', 'sam_reach_stepped.sif'), ('clamped', 'sam_reach_smooth.sif')]:
        DEFS.clear()
        n = write(interp, os.path.join(HERE, nm), params, starts, z_switch)
        print('%s: %d bones, %d drawings keyed at frames %s, %d KB' % (nm, len(BONES), len(starts), starts, n // 1024))

if __name__ == '__main__':
    main()
