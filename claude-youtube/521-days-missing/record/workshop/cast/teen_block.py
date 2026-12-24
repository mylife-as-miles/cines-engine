# ------------------------------------------------------------------------------------------------ the teen
TEEN_TOP = (0.13, 0.135, 0.145)      # dark cold-grey hooded sweatshirt (read colour)
TEEN_TROUSERS = (0.06, 0.062, 0.068)  # darker plain trousers
TEEN_HEIGHT_ARG = 177  # cast.person's height argument for 1.63 m at age 0.30 (MakeHuman's height macro is not linear)
TEEN_SPINE = "DEF-spine.006", "DEF-spine.005", "DEF-spine.004"   # head, neck, upper chest


def _lerp_keys(keys, z):
    """Smoothly interpolate rows (z, a, b, ...) sorted by descending z at height z."""
    if z >= keys[0][0]:
        return keys[0][1:]
    for k0, k1 in zip(keys, keys[1:]):
        if z >= k1[0]:
            t = _ss(k1[0], k0[0], z)
            return tuple(b + (a - b) * t for a, b in zip(k0[1:], k1[1:]))
    return keys[-1][1:]


def _vg_weights(ob, names):
    idx = {ob.vertex_groups[n].index for n in names if n in ob.vertex_groups}
    return [sum(g.weight for g in v.groups if g.group in idx) for v in ob.data.vertices]


def _keep_verts(me, keep):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
    bm.to_mesh(me)
    bm.free()


def _set_attr(me, name, values):
    a = me.attributes.get(name) or me.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", values)


def fleece(name, rgb):
    """Brushed cotton fleece in a read colour (the fabric rule applied): matt, a soft sheen at grazing angles, a fine
    knit tooth everywhere, and 1x1 rib where the mesh's `rib` attribute is 1 (the phase comes from the `rib_c`,
    `rib_s` angle pair and the `rib_n` count, so the ribs run round a cuff or hem band without a seam)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(c * FABRIC_VALUE for c in rgb), 1)
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = FABRIC_SPEC
    b.inputs["Sheen Weight"].default_value = 0.45
    b.inputs["Sheen Roughness"].default_value = 0.45
    b.inputs["Sheen Tint"].default_value = (0.55, 0.58, 0.64, 1)

    def attr(n):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = n
        return a.outputs["Fac"]

    def op(kind, x, y=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    phase = op("MULTIPLY", op("ARCTAN2", attr("rib_s"), attr("rib_c")), attr("rib_n"))
    rib = op("MULTIPLY", op("POWER", op("ABSOLUTE", op("SINE", phase)), 0.6), attr("rib"))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    knit = nt.nodes.new("ShaderNodeTexNoise")
    knit.inputs["Scale"].default_value = 650.0
    knit.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], knit.inputs["Vector"])
    pill = nt.nodes.new("ShaderNodeTexNoise")           # soft unevenness of brushed fleece
    pill.inputs["Scale"].default_value = 60.0
    pill.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], pill.inputs["Vector"])
    height = op("ADD", op("ADD", rib, op("MULTIPLY", knit.outputs["Fac"], 0.25)),
                op("MULTIPLY", pill.outputs["Fac"], 0.15))
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.32
    bp.inputs["Distance"].default_value = 0.0012
    nt.links.new(height, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def _split_top(holder, garment):
    """Separate a stock outfit's top (its upper mesh islands) into its own object `<holder>_hoodie`; the outfit keeps
    the trousers. Both keep the outfit's weights and rig."""
    g = bpy.data.objects[f"{holder.name}_{garment}"]
    me = g.data
    zs = [v.co.z for v in me.vertices]
    mid = (min(zs) + max(zs)) / 2
    upper = set()
    for comp in _islands(me):
        if sum(me.vertices[i].co.z for i in comp) / len(comp) > mid:
            upper |= comp
    top = g.copy()
    top.data = me.copy()
    top.name = top.data.name = f"{holder.name}_hoodie"
    for c in g.users_collection:
        c.objects.link(top)
    _keep_verts(top.data, upper)
    _keep_verts(me, set(range(len(me.vertices))) - upper)
    return top, g


def _hoodie(holder, garment="male_casualsuit02", rgb=TEEN_TOP):
    """Turn the stock long-sleeved tee into a loose fleece hooded sweatshirt (the hood is _hood): the cloth refined for
    folds, eased off the body (more toward the forearms and the hem), hung straight down from the bust, shoulder
    blades and armpits instead of following the waist, gathered into a rib hem band and rib cuffs that it blouses
    over, stacked folds above the cuffs and in the elbows, soft drape folds at the back and sides, the cuffs a little
    long over the backs of the hands, and a dropped shoulder seam. Returns the hoodie object."""
    top, trousers = _split_top(holder, garment)
    rig = rigged.rig_of(holder)
    me = top.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    bm.to_mesh(me)
    bm.free()
    mw = top.matrix_world.copy()
    inv = mw.inverted()
    P = [mw @ v.co for v in me.vertices]
    n = len(P)
    bones = lambda k: [f"DEF-upper_arm.{k}", f"DEF-upper_arm.{k}.001", f"DEF-forearm.{k}", f"DEF-forearm.{k}.001",
                       f"DEF-hand.{k}", f"DEF-elbow-helper.{k}"]
    wl, wr = _vg_weights(top, bones("L")), _vg_weights(top, bones("R"))
    joints = {}
    for k in "LR":
        S, E, W = (rig.matrix_world @ rig.data.bones[b].head_local
                   for b in (f"DEF-upper_arm.{k}", f"DEF-forearm.{k}", f"DEF-hand.{k}"))
        joints[k] = (S, E, W)
    shoulder_z = joints["L"][0].z

    def on_arm(p, k):
        S, E, W = joints[k]
        best = None
        for a, b, s0, lo, hi in ((S, E, 0.0, -0.06, None), (E, W, (E - S).length, 0.0, 0.12)):
            ab = b - a
            L = ab.length
            u = ab / L
            t = (p - a).dot(u)
            t = max(lo, min(L + (hi or 0.0), t))
            c = a + u * t
            d = (p - c).length
            if best is None or d < best[0]:
                best = (d, s0 + t, c, u)
        return best

    # --- the sleeves' frame: arc length from the shoulder, the cuff's end, the angle round the arm
    wa = [max(a, b) for a, b in zip(wl, wr)]
    side = ["L" if p.x > 0 else "R" for p in P]
    arm = [on_arm(p, k) if w > 0.2 else None for p, k, w in zip(P, side, wa)]
    s_end = {k: max((a[1] for a, kk, w in zip(arm, side, wa) if a and kk == k and w > 0.6), default=0.5) for k in "LR"}
    L_up = {k: (joints[k][1] - joints[k][0]).length for k in "LR"}

    # --- the torso's frame: a centre line per height, polar angle round it, and the straight hang
    torso = [i for i in range(n) if wa[i] < 0.2]
    hem = min(P[i].z for i in torso)
    neck = max(P[i].z for i in torso)
    zb = 0.02
    nzb, nab = int((neck - hem) / zb) + 2, 48
    ylo, yhi = [9.0] * nzb, [-9.0] * nzb
    for i in torso:
        j = int((P[i].z - hem) / zb)
        ylo[j], yhi[j] = min(ylo[j], P[i].y), max(yhi[j], P[i].y)
    cyz = [((a + b) / 2 if b > a else None) for a, b in zip(ylo, yhi)]
    for j in range(nzb):
        if cyz[j] is None:
            cyz[j] = next((c for c in cyz[j:] + cyz[::-1] if c is not None), 0.0)

    def cy_at(z):
        f = max(0.0, min(nzb - 1.001, (z - hem) / zb))
        j = int(f)
        return cyz[j] + (cyz[min(j + 1, nzb - 1)] - cyz[j]) * (f - j)

    def polar(p):
        cy = cy_at(p.z)
        return math.atan2(p.x, -(p.y - cy)), math.hypot(p.x, p.y - cy), cy

    rmax = [[0.0] * nab for _ in range(nzb)]
    for i in torso:
        a, r, _ = polar(P[i])
        j = int((P[i].z - hem) / zb)
        q = int(((a + math.pi) / (2 * math.pi)) * nab) % nab
        rmax[j][q] = max(rmax[j][q], r)
    for row in rmax:   # fill gaps round the ring, then smooth
        for _ in range(3):
            row[:] = [max(row[q], 0.5 * (row[q - 1] + row[(q + 1) % nab])) for q in range(nab)]
        row[:] = [(row[q - 1] + 2 * row[q] + row[(q + 1) % nab]) / 4 for q in range(nab)]
    z_hang = shoulder_z - 0.075                       # armpits: the cloth falls straight from here down
    jh = max(0, min(nzb - 1, int((z_hang - hem) / zb)))
    hang = [row[:] for row in rmax]
    for j in range(jh - 1, -1, -1):
        hang[j] = [max(rmax[j][q], hang[j + 1][q]) for q in range(nab)]

    def hang_at(a, z):
        j = max(0, min(nzb - 1, int((z - hem) / zb)))
        f = ((a + math.pi) / (2 * math.pi)) * nab - 0.5
        q0 = int(math.floor(f)) % nab
        t = f - math.floor(f)
        return hang[j][q0] * (1 - t) + hang[j][(q0 + 1) % nab] * t

    ease_keys = [(neck - 0.012, 0.004), (neck - 0.05, 0.010), (z_hang, 0.013), (z_hang - 0.15, 0.018), (hem, 0.021)]

    def torso_pos(p):
        a, r, cy = polar(p)
        z = p.z
        e = _lerp_keys(ease_keys, z)[0]
        k = 1.0 - 0.045 * max(0.0, min(1.0, (z_hang - z) / max(0.05, z_hang - hem)))
        rt = max(r + e, k * hang_at(a, z) + 0.6 * e) if z < z_hang else r + e
        h = z - hem
        band = 1 - _ss(0.056, 0.076, h)                  # the rib hem band, snug on the hips
        roll = 0.006 * math.exp(-((h - 0.088) / 0.014) ** 2)  # the cloth bloused over it
        amp = 0.0055 * (1 - _ss(0.11, z_hang - hem - 0.06, h))
        drape = amp * (max(0.0, math.sin(7 * a + 0.9 * math.sin(3 * a + 1.0) + 0.5)) ** 1.4 - 0.28)
        rn = (rt + roll + drape) * (1 - band) + (r + 0.0055) * band
        return Vector((rn * math.sin(a), cy - rn * math.cos(a), z)), band, a, rn

    rib = [0.0] * n
    rib_c, rib_s, rib_n = [1.0] * n, [0.0] * n, [240.0] * n   # 240 ribs round the hem band, 72 round a cuff (4 mm)
    hand_w = {k: [0.0] * n for k in "LR"}
    new = []
    for i, p in enumerate(P):
        b = _ss(0.25, 0.75, wa[i])
        q_t = None
        band = 0.0
        if b < 1.0:
            q_t, band, a, rn = torso_pos(p)
            rib_c[i], rib_s[i] = math.cos(a), math.sin(a)
        q_s = None
        cuff = 0.0
        if b > 0.0 and arm[i] is not None:
            k = side[i]
            d, s, c, u = arm[i]
            rv = p - c
            r = rv.length
            rh = rv / r if r > 1e-6 else Vector((0, 0, -1))
            f = Vector((0, -1, 0)) - u * (-u.y)
            f.normalize()
            sd = u.cross(f)
            phi = math.atan2(rh.dot(sd), rh.dot(f))
            L = s_end[k]
            sc = L - s                                   # distance from the cuff's edge
            ease = 0.017 + 0.010 * _ss(0.2 * L, 0.85 * L, s)
            cuff = 1 - _ss(0.048, 0.072, sc)
            ease = ease * (1 - cuff) + 0.0035 * cuff
            stack = _ss(0.055, 0.085, sc) * (1 - _ss(0.15, 0.23, sc))
            ring = math.sin(2 * math.pi * s / 0.034 + 1.3 * math.sin(phi + 0.7) + 0.6 * math.sin(2 * phi))
            fold = 0.006 * stack * max(0.0, ring) ** 1.5
            crook = max(0.0, math.cos(phi - (0.6 if k == "L" else -0.6)))
            elbow = math.exp(-((s - L_up[k]) / 0.055) ** 2)
            fold += 0.0045 * elbow * crook * max(0.0, math.sin(2 * math.pi * s / 0.026 + 2.0 * phi)) ** 1.3
            fold += 0.0022 * math.sin(2 * math.pi * s / 0.085 + 2.0 * phi + 0.4) * _ss(0.05, 0.14, s) * (1 - cuff)
            seam = -0.0016 * math.exp(-((s - 0.045) / 0.004) ** 2)  # dropped shoulder seam
            q_s = c + rh * (r + ease + fold + seam)
            if sc < 0.035:                               # cuffs a little long, over the backs of the hands
                q_s += u * 0.016 * (1 - sc / 0.035)
            hand_w[k][i] = 0.4 * (1 - _ss(0.0, 0.05, sc)) * b
            if b >= 0.5:
                rib_c[i], rib_s[i], rib_n[i] = math.cos(phi), math.sin(phi), 72.0
        rib[i] = band * (1 - b) + cuff * b
        if q_t is None:
            q = q_s
        elif q_s is None:
            q = q_t
        else:
            q = q_t.lerp(q_s, b)
        new.append(q)
    for v, q in zip(me.vertices, new):
        v.co = inv @ q
    for k in "LR":
        g = top.vertex_groups.get(f"DEF-hand.{k}") or top.vertex_groups.new(name=f"DEF-hand.{k}")
        for i, w in enumerate(hand_w[k]):
            if w > 0.001:
                g.add([i], w, "ADD")
    _set_attr(me, "rib", rib)
    _set_attr(me, "rib_c", rib_c)
    _set_attr(me, "rib_s", rib_s)
    _set_attr(me, "rib_n", rib_n)
    for p in me.polygons:
        p.use_smooth = True
    # materials: the hoodie in fleece, the trousers plain
    mat = fleece(f"{holder.name} fleece", rgb)
    me.materials.clear()
    me.materials.append(mat)
    tm = trousers.material_slots[0].material.copy()
    tm.name = f"{holder.name} trousers"
    s = _mix_colour_socket(tm)
    if s is not None:
        s.default_value = (*(c * FABRIC_VALUE for c in TEEN_TROUSERS), 1)
    _plain(tm)
    trousers.data.materials.clear()
    trousers.data.materials.append(tm)
    # modifiers: rig, kept outside the body, a little thickness, then smooth
    body = bpy.data.objects[holder["body"]]
    sub = next((m for m in top.modifiers if m.type == "SUBSURF"), None)
    sw = top.modifiers.new("keep outside", "SHRINKWRAP")
    sw.target, sw.wrap_method, sw.wrap_mode, sw.offset = body, "NEAREST_SURFACEPOINT", "OUTSIDE", 0.004
    so = top.modifiers.new("cloth", "SOLIDIFY")
    so.thickness, so.offset, so.use_rim, so.use_even_offset = 0.0045, -1.0, True, True
    if sub is not None:
        top.modifiers.move(top.modifiers.find(sub.name), len(top.modifiers) - 1)
        sub.levels, sub.render_levels = 1, 2
    fabric(holder)
    for slot in top.material_slots:   # fabric() set the generic values; fleece keeps its own
        bb = slot.material.node_tree.nodes["Principled BSDF"]
        bb.inputs["Roughness"].default_value = 0.92
    print(f"CAST {holder.name} hoodie: {len(me.vertices)} verts, hem {hem:.3f}, neck {neck:.3f}, "
          f"cuffs at {s_end['L']:.3f}/{s_end['R']:.3f} m", flush=True)
    return top


def _hood(holder, hoodie, mat):
    """Model the hood, up: two panels over the head with a centre seam, standing 2 to 4 cm off the skull, the sides
    falling from the temples onto the shoulders (the neck never shows), a pouch of cloth behind the nape that drapes
    over the hoodie's back in a U, the front edges crossing under the chin. The face opening is a curved cut that
    runs 2.5 to 4.5 cm in front of the brow, nose and chin, finished with a thick rolled hem. Skinned to the head,
    neck and upper chest, kept outside the body and the hoodie, the drape laid onto the hoodie. Returns the hood."""
    body = bpy.data.objects[holder["body"]]
    rig = rigged.rig_of(holder)
    fr = cast._head_frame(body)
    lo, hi = fr["lo"], fr["hi"]
    eye_z = sum(e[0].z for e in fr["eyes"]) / 2
    W = (hi.x - lo.x) / 2
    N, B = lo.y, hi.y
    cyh = (N + B) / 2
    crown = fr["crown"]
    pts = _rest_points(body)
    skin = _group_mask(body, ("",), min_w=0.0)
    jaw = _group_mask(body, ("DEF-chin", "DEF-jaw"), min_w=0.3)
    chin = min(p.z for p, s in zip(pts, jaw) if s)
    nk = [p for p, s in zip(pts, skin) if s and chin - 0.05 < p.z < chin - 0.01 and abs(p.x) < 0.025]
    throat, nape = min(p.y for p in nk), max(p.y for p in nk)
    hp = [hoodie.matrix_world @ v.co for v in hoodie.data.vertices]
    neckline = max(p.z for p in hp)

    def hoodie_back(z):
        c = [p.y for p in hp if abs(p.z - z) < 0.012 and abs(p.x) < 0.05]
        return max(c) if c else nape + 0.05

    zt = crown + 0.024
    ycap = cyh + 0.028
    keys = [  # z, half-width, front, widest at, back
        (crown - 0.012, W + 0.011, N + 0.004, cyh + 0.006, B + 0.031),
        (eye_z + 0.045, W + 0.023, N - 0.075, N + 0.036, B + 0.038),
        (eye_z - 0.035, W + 0.021, N - 0.075, N + 0.032, B + 0.041),
        (chin + 0.004, W + 0.010, N - 0.036, N + 0.042, B + 0.037),
        (chin - 0.032, W + 0.017, throat - 0.034, (throat + nape) / 2, nape + 0.048),
        (neckline - 0.03, W + 0.036, throat - 0.03, (throat + nape) / 2 + 0.01, hoodie_back(neckline - 0.03) + 0.006),
        (neckline - 0.09, W + 0.058, throat - 0.03, (throat + nape) / 2 + 0.02, hoodie_back(neckline - 0.09) + 0.006),
    ]
    z1 = keys[0][0]

    def ring_at(z):
        if z > z1:
            f = math.sqrt(max(0.0, 1 - ((z - z1) / (zt - z1)) ** 2))
            rx, yf, ym, yb = keys[0][1:]
            return rx * f, ycap - (ycap - yf) * f, ycap - (ycap - ym) * f, ycap + (yb - ycap) * f
        return _lerp_keys(keys, z)

    zb_front, zb_side, zb_back = chin - 0.065, neckline - 0.03, neckline - 0.088

    def z_bot(th):
        a = abs(th)
        return zb_front + (zb_side - zb_front) * _ss(0, math.pi / 2, a) + (zb_back - zb_side) * _ss(math.pi / 2, math.pi, a)

    S, R = 112, 76
    bm = bmesh.new()
    grid, drape_w, ths = [], {}, {}
    for i in range(1, R + 1):
        v = (i / R) ** 1.15
        row = []
        for j in range(S):
            th = 2 * math.pi * j / S - math.pi        # 0 = front, +-pi = back, +pi/2 = her left (+x)
            z = zt - (zt - z_bot(th)) * v
            rx, yf, ym, yb = ring_at(z)
            c, s = math.cos(th), math.sin(th)
            y = ym - (ym - yf) * c if c > 0 else ym - (yb - ym) * c
            vert = bm.verts.new((rx * s, y, z))
            drape_w[vert] = 1 - _ss(z_bot(th) + 0.004, z_bot(th) + 0.05, z)
            ths[vert] = th
            row.append(vert)
        grid.append(row)
    top = bm.verts.new((0, ycap, zt))
    drape_w[top], ths[top] = 0.0, math.pi
    for j in range(S):
        bm.faces.new((top, grid[0][j], grid[0][(j + 1) % S]))
    for i in range(R - 1):
        for j in range(S):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][(j + 1) % S], grid[i][(j + 1) % S]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if top.normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
    # seam ridge, nape folds and side folds as small moves along the normal
    for vert in list(bm.verts):
        x, y, z = vert.co
        d = 0.0
        if y > N + 0.03:
            d += 0.0032 * math.exp(-(x / 0.0065) ** 2) - 0.0012 * math.exp(-((abs(x) - 0.011) / 0.004) ** 2)
        th = ths[vert]
        if abs(th) > 1.9:
            w = math.exp(-((z - (chin - 0.01)) / 0.045) ** 2)
            d += 0.0065 * w * (max(0.0, math.sin(6.5 * th + 1.1)) ** 1.4 - 0.25)
        if abs(x) > W and chin - 0.02 < z < eye_z + 0.05:
            d += 0.0028 * math.sin(2 * math.pi * y / 0.065 + 18 * z) * _ss(W, W + 0.015, abs(x))
        vert.co += vert.normal * d
    # the face opening: the kept side of three planes, most forward at the nose (edge seen from the side: a C)
    planes = []
    for (z0, y0), slope in (((eye_z - 0.045, N - 0.043), 0.0), ((eye_z + 0.02, N - 0.040), 0.42),
                            ((chin + 0.02, N - 0.030), -0.62)):
        nrm = Vector((0, -1, slope)).normalized()
        planes.append((Vector((0, y0, z0)), nrm))
    for p0, nrm in planes:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=nrm, clear_outer=True)
    bm.verts.index_update()
    drape = [drape_w.get(v, 0.0) for v in bm.verts]
    me = bpy.data.meshes.new(f"{holder.name}_hood")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    hood = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(hood)
    hood.matrix_world = body.matrix_world.copy()
    hood.parent = rig
    hood.matrix_parent_inverse = rig.matrix_world.inverted()
    head_g, neck_g, chest_g = (hood.vertex_groups.new(name=b) for b in TEEN_SPINE)
    rim_g = hood.vertex_groups.new(name="rim")
    drape_g = hood.vertex_groups.new(name="drape")
    for v in me.vertices:
        z = v.co.z
        wh = _ss(chin - 0.02, chin + 0.03, z)
        wc = 1 - _ss(neckline - 0.05, neckline - 0.005, z)
        wn = max(0.0, 1 - wh - wc)
        head_g.add([v.index], wh, "REPLACE")
        neck_g.add([v.index], wn, "REPLACE")
        chest_g.add([v.index], wc, "REPLACE")
        dist = -max(nrm.dot(v.co - p0) for p0, nrm in planes)
        rim_g.add([v.index], 1 - _ss(0.0, 0.026, dist), "REPLACE")
        drape_g.add([v.index], drape[v.index], "REPLACE")
    am = hood.modifiers.new("rig", "ARMATURE")
    am.object = rig
    lay = hood.modifiers.new("lie on the hoodie", "SHRINKWRAP")
    lay.target, lay.wrap_method, lay.wrap_mode, lay.offset = hoodie, "NEAREST_SURFACEPOINT", "OUTSIDE_SURFACE", 0.003
    lay.vertex_group = "drape"
    for target, off in ((hoodie, 0.004), (body, 0.014)):
        sw = hood.modifiers.new("keep outside", "SHRINKWRAP")
        sw.target, sw.wrap_method, sw.wrap_mode, sw.offset = target, "NEAREST_SURFACEPOINT", "OUTSIDE", off
    sm = hood.modifiers.new("ease", "SMOOTH")
    sm.factor, sm.iterations = 0.4, 2
    roll = hood.modifiers.new("rolled hem", "DISPLACE")
    roll.direction, roll.mid_level, roll.strength, roll.vertex_group = "NORMAL", 0.0, 0.003, "rim"
    so = hood.modifiers.new("cloth", "SOLIDIFY")
    so.thickness, so.offset, so.use_rim, so.use_even_offset = 0.013, -1.0, True, True
    so.vertex_group, so.thickness_vertex_group = "rim", 0.42
    sub = hood.modifiers.new("smooth", "SUBSURF")
    sub.levels, sub.render_levels = 1, 2
    hood.data.materials.append(mat)
    print(f"CAST {holder.name} hood: {len(me.vertices)} verts, chin {chin:.3f}, neckline {neckline:.3f}", flush=True)
    return hood


def _shadow_face(holder):
    """Second safeguard: the face (front of the head) a near-black matte, no statue eyes."""
    body = bpy.data.objects[holder["body"]]
    for i in (0, 1):
        eye = bpy.data.objects.get(f"{body.name}_eye{i}")
        if eye is not None:
            bpy.data.objects.remove(eye, do_unlink=True)
    fr = cast._head_frame(body)
    eye_z = sum(e[0].z for e in fr["eyes"]) / 2
    cy = (fr["lo"].y + fr["hi"].y) / 2
    dark = cast.stone(f"{holder.name} shadowed face", (0.012, 0.012, 0.013), 0.9)
    me = body.data
    me.materials.append(dark)
    mi = len(me.materials) - 1
    head = _group_mask(body, ("DEF-spine.006", "DEF-jaw", "DEF-chin", "DEF-lip", "DEF-nose", "DEF-cheek", "DEF-lid",
                              "DEF-brow", "DEF-forehead", "DEF-temple", "DEF-tongue", "DEF-teeth"), min_w=0.2)
    n = 0
    for p in me.polygons:
        c = p.center
        if c.z > eye_z - 0.14 and c.y < cy + 0.01 and all(head[v] for v in p.vertices):
            p.material_index = mi
            n += 1
    return n


def teen(name="Teen", pose="stand", seat_z=0.45):
    """The girl (163 cm, slight): a loose dark cold-grey fleece hooded sweatshirt with the hood up (modelled, with a
    rolled hem, centre seam and back drape), rib cuffs and hem band, plain dark trousers, plain dark shoes. Only ever
    from behind or as a silhouette. pose: "stand" (arms hanging, head a little down), "sit_floor" (on the floor,
    knees up, arms wrapped round the shins, head bowed onto them) or "sit_edge" (hunched on a bed edge or bench at
    seat_z, forearms on the thighs, hands in the lap hidden by her body). Seated poses lift the holder."""
    h = cast.person(name, gender=0.0, height_cm=TEEN_HEIGHT_ARG, age=0.30, weight=0.36, muscle=0.38,
                    proportions=0.55, hair=None)
    _dress(h, ["male_casualsuit02", "shoes02"], tint={"male_casualsuit02": TEEN_TOP, "shoes02": (0.03, 0.03, 0.033)},
           flat=("male_casualsuit02", "shoes02"))
    hoodie = _hoodie(h, "male_casualsuit02", TEEN_TOP)
    _shadow_face(h)
    _hood(h, hoodie, hoodie.material_slots[0].material)
    if pose == "stand":
        rigged.pose_figure(h, {"chest": (5, 0), "neck": (6, 0), "head": (12, 0), "l_arm": (7, 11, 18),
                               "r_arm": (5, 12, 15), "fingers": 34})
    elif pose == "sit_floor":
        _teen_floor(h)
    elif pose == "sit_edge":
        _teen_edge(h, seat_z)
    else:
        raise ValueError(pose)
    return h
