# ---------------------------------------------------------------- the check-in row
B = 0.007   # every counter edge that catches light: a 7 mm bevel, 3 segments


def desk(x0, idx, open_):
    m = materials()
    p = f"desk{idx}_"
    hw = 0.7
    # two-tone laminate front (dark lower band, lighter upper band, a steel reveal between), a recessed dark kick plate
    RV = 0.7
    for s in (-1, 1):
        box(p + "front_lo", (hw - 0.006, 0.03, RV - 0.11), (x0 + s * hw / 2, 0.015, 0.1 + (RV - 0.11) / 2), m["laminate_dark"], bevel=B)
        box(p + "front_hi", (hw - 0.006, 0.03, LEDGE - RV - 0.01), (x0 + s * hw / 2, 0.015, RV + (LEDGE - RV) / 2), m["laminate"], bevel=B)
    box(p + "reveal", (2 * hw - 0.02, 0.024, 0.016), (x0, 0.02, RV - 0.005), m["steel"], bevel=0.004)
    box(p + "kick", (2 * hw - 0.04, 0.02, 0.1), (x0, 0.075, 0.05), m["kick"], bevel=0.003)      # recessed 6 cm
    for s in (-1, 1):  # stainless corner guards on the front corners
        box(p + "corner", (0.04, 0.04, LEDGE - 0.12), (x0 + s * (hw - 0.012), 0.012, 0.1 + (LEDGE - 0.12) / 2), m["satin"], bevel=B)
    for s in (-1, 1):  # the ends: darker laminate (they face the lights side-on), a recessed kick along each
        box(p + "side_lo", (0.03, 0.74, RV - 0.11), (x0 + s * (hw - 0.015), 0.39, 0.1 + (RV - 0.11) / 2), m["laminate_dark"], bevel=B)
        box(p + "side_hi", (0.03, 0.74, LEDGE - RV - 0.03), (x0 + s * (hw - 0.015), 0.39, RV + (LEDGE - RV - 0.02) / 2), m["laminate_side"], bevel=B)
        box(p + "side_reveal", (0.036, 0.72, 0.016), (x0 + s * (hw - 0.015), 0.39, RV - 0.005), m["steel"], bevel=0.004)
        box(p + "side_kick", (0.02, 0.7, 0.1), (x0 + s * (hw - 0.035), 0.41, 0.05), m["kick"], bevel=0.003)
    # dark transaction ledge (overhangs the front) with a 12 mm brushed-steel nosing, the lower work surface behind it
    box(p + "ledge", (2 * hw + 0.04, 0.33, 0.035), (x0, 0.125, LEDGE + 0.0175), m["top"], bevel=0.008)
    box(p + "nosing", (2 * hw + 0.044, 0.008, 0.013), (x0, -0.0415, LEDGE + 0.0285), m["steel"], bevel=0.003)
    box(p + "upstand", (2 * hw - 0.06, 0.025, LEDGE - WORK), (x0, 0.3, WORK + (LEDGE - WORK) / 2), m["top"], bevel=0.005)
    box(p + "work", (2 * hw - 0.06, 0.45, 0.03), (x0, 0.53, WORK - 0.015), m["top"], bevel=B)
    box(p + "back", (2 * hw - 0.06, 0.02, WORK - 0.2), (x0, 0.7, 0.16 + (WORK - 0.2) / 2), m["laminate_side"], bevel=0.004)
    # the agent's monitor: a 45 mm housing on a neck and foot, a dark bezel round a blank glowing screen. It stands in
    # front of the agent's right hand, its face turned three-quarter to him (so the profile sees the face, not an edge)
    mx, my, yaw = x0 + MON[0], MON[1], -math.radians(MON[2])
    R = Matrix.Rotation(yaw, 3, "Z")
    bk = R @ Vector((0, -0.075, 0))                       # the neck stands behind the screen
    box(p + "mon_foot", (0.24, 0.18, 0.014), (mx + bk.x, my + bk.y, WORK + 0.007), m["plastic"], bevel=0.005, rot=(0, 0, yaw))
    box(p + "mon_neck", (0.06, 0.035, 0.3), (mx + bk.x * 0.55, my + bk.y * 0.55, WORK + 0.16), m["plastic"], bevel=0.008, rot=(0, 0, yaw))
    zc = WORK + 0.44
    body = box(p + "mon_body", (0.46, 0.045, 0.29), (mx, my, zc), m["plastic"], bevel=0.009, rot=(math.radians(8), 0, yaw))
    child(box(p + "mon_bezel", (0.44, 0.004, 0.27), (0, 0.0215, 0), m["bezel"], bevel=0.002), body)
    child(box(p + "mon_screen", (0.41, 0.003, 0.232), (0, 0.0235, 0.007), m["monitor"] if open_ else m["screen_off"]), body)
    child(box(p + "mon_vent", (0.3, 0.003, 0.02), (0, -0.0235, 0.1), m["plastic_mid"]), body)     # back vent strip: blank
    # keyboard in front of the agent, a small dark bag-tag printer, the boarding-pass printer, a cable grommet
    kx = x0 + 0.16
    box(p + "keyboard", (0.4, 0.14, 0.018), (kx, 0.7, WORK + 0.009), m["plastic"], bevel=0.004, rot=(math.radians(-3), 0, 0))
    box(p + "keys", (0.37, 0.11, 0.004), (kx, 0.7, WORK + 0.02), m["plastic_mid"], rot=(math.radians(-3), 0, 0))
    box(p + "tagprinter", (0.16, 0.2, 0.13), (x0 + 0.5, 0.5, WORK + 0.065), m["plastic"], bevel=0.01)
    box(p + "tagslot", (0.1, 0.006, 0.008), (x0 + 0.5, 0.398, WORK + 0.095), m["screen_off"])
    box(p + "bpprinter", (0.24, 0.26, 0.14), (x0 - 0.54, 0.62, WORK + 0.07), m["plastic"], bevel=0.012)
    sk.cyl(p + "grommet", 0.03, 0.004, (x0 + 0.42, 0.68, WORK + 0.002), m["plastic"], verts=24)
    if open_:
        # Dawn's passport, closed, on the ledge between her hand and the agent (a plain cover, nothing printed)
        box(p + "passport", (0.128, 0.09, 0.008), (x0 + 0.12, 0.17, LEDGE + 0.035 + 0.004), m["passport"], bevel=0.002,
            rot=(0, 0, math.radians(14)))
        # the screen's light on the agent's face and chest, aimed by numbers
        n = R @ (Matrix.Rotation(math.radians(8), 3, "X") @ Vector((0, 1, 0)))
        c = Vector((mx, my, zc)) + n * 0.15
        ml = light(p + "mon_light", tuple(c), (0.35, 0.22), 10.0, spread=140, colour=(0.65, 0.8, 1.0))
        tgt = Vector((x0 + AGENT[0] - 0.05, AGENT[1] - 0.12, 1.45))
        ml.rotation_euler = (c - tgt).to_track_quat("Z", "Y").to_euler()
        ml.visible_camera = False


def scale(x0, idx, open_):
    """The baggage scale: a stainless weigh plate (diamond tread) in a raised, bevelled steel rim on a dark painted steel
    body; the display on its own post beside it; a flat rubber belt behind it between steel rails, into the wall."""
    m = materials()
    p = f"scale{idx}_"
    xs = x0 + SX
    W, D = 0.9, 0.92
    box(p + "plinth", (W - 0.06, D - 0.06, 0.06), (xs, D / 2 + 0.01, 0.03), m["kick"], bevel=0.003)
    box(p + "body", (W, D, PLATE - 0.07), (xs, D / 2, 0.05 + (PLATE - 0.07) / 2), m["painted"], bevel=0.006)
    t, rh = 0.04, 0.03
    rz = PLATE + 0.008 - rh / 2                       # the rim stands 8 mm proud of the plate
    for nm, size, loc in (("rim_f", (W, t, rh), (xs, t / 2, rz)), ("rim_b", (W, t, rh), (xs, D - t / 2, rz)),
                          ("rim_l", (t, D - 2 * t + 0.002, rh), (xs - (W - t) / 2, D / 2, rz)),
                          ("rim_r", (t, D - 2 * t + 0.002, rh), (xs + (W - t) / 2, D / 2, rz))):
        box(p + nm, size, loc, m["steel"], bevel=0.006)
    box(p + "gap", (W - 2 * t, D - 2 * t, 0.012), (xs, D / 2, PLATE - 0.012), m["kick"])
    box(p + "plate", (W - 2 * t - 0.014, D - 2 * t - 0.014, 0.012), (xs, D / 2, PLATE - 0.006), m["stainless"], bevel=0.003)
    # the display on its own post beside the scale, facing the passenger, under a small hood
    px, py = x0 + POST[0], POST[1]
    box(p + "post_foot", (0.17, 0.17, 0.018), (px, py, 0.009), m["iron"], bevel=0.006)
    sk.cyl(p + "post", 0.024, 0.86, (px, py, 0.018 + 0.43), m["steel_v"], verts=24)
    sk.cyl(p + "post_collar", 0.032, 0.04, (px, py, 0.9), m["plastic"], verts=24)
    head = box(p + "disp_head", (0.3, 0.075, 0.15), (px, py - 0.01, 0.995), m["plastic"], bevel=0.012,
               rot=(math.radians(-14), 0, math.radians(-30)))
    child(box(p + "disp_hood", (0.31, 0.05, 0.01), (0, -0.058, 0.07), m["plastic"], bevel=0.003), head)
    child(box(p + "disp_bezel", (0.264, 0.004, 0.112), (0, -0.0385, 0.0), m["bezel"], bevel=0.002), head)
    if open_:  # backlight bleed: a hairline of light round the panel inside the bezel
        for dz in (-0.0465, 0.0465):
            child(box(p + "disp_bleed", (0.244, 0.0025, 0.0015), (0, -0.0403, dz), m["display_edge"]), head)
        for dx in (-0.1215, 0.1215):
            child(box(p + "disp_bleed", (0.0015, 0.0025, 0.094), (dx, -0.0403, 0.0), m["display_edge"]), head)
    child(box(("scale_display" if idx == 0 else p + "display"), (0.24, 0.003, 0.09), (0, -0.0405, 0.0),
              m["display"] if open_ else m["display_off"]), head)
    if open_:
        dl = light(p + "disp_light", (0, -0.06, 0.0), (0.22, 0.08), 12.0, rot=(math.radians(-90), 0, 0), spread=120,
                   colour=(0.5, 1.0, 0.86))
        dl.parent = head
        dl.visible_camera = False
        bpy.context.view_layer.update()
        # under the hood: the panel's glow falling down onto the post top and the duffel's near face
        c = head.matrix_world @ Vector((0, -0.045, -0.09))
        uh = light(p + "disp_under", tuple(c), (0.18, 0.08), 3.0, spread=140, colour=(0.55, 0.95, 0.9))
        uh.rotation_euler = (c - Vector((xs - 0.05, 0.04, 0.42))).to_track_quat("Z", "Y").to_euler()
        uh.visible_camera = False
        sp = light(p + "disp_spill", tuple(head.matrix_world @ Vector((0, -0.07, 0.03))), (0.2, 0.06), 6.0, spread=150,
                   colour=(0.5, 1.0, 0.86))
        sp.rotation_euler = (Vector((0.4, 0.5, 0.75))).to_track_quat("Z", "Y").to_euler()
        sp.visible_camera = False
    belt(xs, W, D, idx)


def belt(xs, W, D, idx):
    """A flat black rubber belt between brushed-steel side rails (top 0.45 m) from the scale straight back into a dark
    opening in the back wall, hung with a curtain of PVC strips."""
    m = materials()
    p = f"belt{idx}_"
    fy0, fy1 = D + 0.012, WALL_Y
    fl, cy = fy1 - fy0, (fy0 + fy1) / 2
    bw = W - 0.12
    box(p + "body", (W - 0.04, fl, PLATE - 0.08), (xs, cy, 0.05 + (PLATE - 0.08) / 2), m["painted"], bevel=0.006)
    box(p + "plinth", (W - 0.1, fl, 0.05), (xs, cy, 0.025), m["kick"], bevel=0.003)
    box(p + "bed", (bw + 0.02, fl, 0.012), (xs, cy, PLATE - 0.03), m["steel_dark"])
    box(p + "belt", (bw, fl + 0.02, 0.014), (xs, cy, PLATE - 0.017), m["belt"], bevel=0.005)
    sk.cyl(p + "nose", 0.02, bw, (xs, fy0 + 0.012, PLATE - 0.026), m["belt"], rot=(0, math.radians(90), 0), verts=24)
    for s in (-1, 1):
        box(p + "rail", (0.032, fl, 0.2), (xs + s * (W / 2 - 0.036), cy, 0.35), m["steel"], bevel=0.007)
    # the mouth in the wall: black inside a satin steel frame, PVC strips over it
    oz0, oz1, ow = PLATE - 0.03, 0.86, W - 0.02
    box(p + "mouth", (ow, 0.012, oz1 - oz0), (xs, WALL_Y - 0.004, (oz0 + oz1) / 2), m["void"])
    box(p + "head", (ow + 0.14, 0.09, 0.07), (xs, WALL_Y - 0.045, oz1 + 0.035), m["satin"], bevel=0.007)
    for s in (-1, 1):
        box(p + "jamb", (0.07, 0.09, oz1 - oz0 + 0.04), (xs + s * (ow / 2 + 0.035), WALL_Y - 0.045, (oz0 + oz1) / 2 + 0.02),
            m["satin"], bevel=0.007)
    rnd = random.Random(7 + idx)
    k = 8
    sw = ow / k
    z0 = PLATE + 0.006
    for i in range(k):
        xx = xs - ow / 2 + sw * (i + 0.5)
        box(f"{p}strip{i}", (sw + 0.012, 0.004, oz1 - z0), (xx, WALL_Y - 0.07 + 0.004 * (i % 2), (z0 + oz1) / 2), m["pvc"],
            rot=(math.radians(rnd.uniform(-1.5, 3.5)), 0, math.radians(rnd.uniform(-1.5, 1.5))))


def tray(loc, turn_deg):
    """A plain grey plastic tray somebody left on a closed scale (no print)."""
    m = materials()
    root = bpy.data.objects.new("tray", None)
    bpy.context.scene.collection.objects.link(root)
    L, Wd, H, t = 0.58, 0.4, 0.1, 0.008
    parts = [((L, Wd, t), (0, 0, t / 2)), ((L, t, H), (0, Wd / 2 - t / 2, H / 2)), ((L, t, H), (0, -Wd / 2 + t / 2, H / 2)),
             ((t, Wd - 2 * t, H), (L / 2 - t / 2, 0, H / 2)), ((t, Wd - 2 * t, H), (-L / 2 + t / 2, 0, H / 2))]
    for i, (size, lc) in enumerate(parts):
        child(box(f"tray{i}", size, lc, m["tray"], bevel=0.003), root)
    for s in (-1, 1):  # a rolled lip
        child(box("tray_lip", (L + 0.012, 0.016, 0.01), (0, s * (Wd / 2 + 0.002), H - 0.004), m["tray"], bevel=0.004), root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(turn_deg))
    return root


def bulkhead(x_left, x_right):
    m = materials()
    yf, zb, zt = BULK
    box("bulkhead", (x_right - x_left, WALL_Y - yf, zt - zb), ((x_left + x_right) / 2, (WALL_Y + yf) / 2, (zb + zt) / 2), m["bulk"], bevel=0.01)
    box("bulk_trim", (x_right - x_left + 0.02, 0.03, 0.04), ((x_left + x_right) / 2, yf - 0.015, zb + 0.02), m["steel"], bevel=0.004)


def position_lights(x0, idx, level):
    """Downlights in the bulkhead for one position (level 0..1), a linear slot diffuser beside them."""
    m = materials()
    p = f"pos{idx}_"
    yf, zb, _ = BULK
    lx = x0 + 0.6
    tube = m["tube"] if level > 0.5 else (m["tube_dim"] if level > 0 else m["diffuser_off"])
    for ly in (0.2, 1.45):  # one over the counter front and the scale, one over the agent
        if ly < 1 and level > 0.5:  # the open position's front run: bright over the passenger, dim over the scale
            box(p + "downlight", (1.35, 0.12, 0.01), (x0 + 0.075, ly, zb - 0.004), tube)
            box(p + "downlight_scale", (1.1, 0.12, 0.01), (x0 + 1.31, ly, zb - 0.004), m["tube_dim"])
        else:
            box(p + "downlight", (2.5, 0.12, 0.01), (lx, ly, zb - 0.004), tube)
    box(p + "vent", (2.0, 0.06, 0.012), (lx, 2.1, zb - 0.005), m["plastic"])
    box(p + "vent_front", (2.0, 0.06, 0.012), (lx, 0.85, zb - 0.005), m["plastic"])
    # blank lightbox sign on the bulkhead face
    face = m["sign_on"] if level > 0.5 else m["sign_dim"]
    box(p + "sign_frame", (1.5, 0.06, 0.4), (lx, yf - 0.03, (BULK[1] + BULK[2]) / 2), m["housing"], bevel=0.006)
    box(p + "sign_face", (1.42, 0.004, 0.33), (lx, yf - 0.062, (BULK[1] + BULK[2]) / 2), face)
    if level > 0:  # the front run is split: full over the passenger, only a dim pool over the scale (its display reads)
        light(p + "down_front", (x0 + 0.075, 0.2, zb - 0.02), (1.35, 0.12), 330 * level, spread=60)
        light(p + "down_scale", (x0 + 1.375, 0.2, zb - 0.02), (0.85, 0.12), 21 * level, spread=60)
        light(p + "down_agent", (lx, 1.45, zb - 0.02), (2.4, 0.12), 42 * level, spread=60)   # cut 40 %: his screen lights him
        if level > 0.5:
            # the island's soft key: a broad source in the bulkhead over the open desk, on Dawn, the ledge and the
            # counter front (unseen; the cutter below keeps it off the bags, which sit in the display's glow)
            soft = light(p + "island", (x0 + 0.15, 0.05, zb - 0.03), (1.2, 0.6), 230, rot=(math.radians(-14), 0, 0), spread=75)
            soft.visible_camera = False
            # a flag over the agent (unseen, casts shadow only): he is lit by his monitor, not the downlights
            fl = box(p + "agent_flag", (1.6, 0.8, 0.01), (x0 + 0.3, 0.95, 2.35), m["plastic"])
            # and a cutter (a barn door, also unseen) at the desk's end, so the passenger run does not spill over
            # the scale: the bags sit in the dark under their own dim pool and the display's glow
            cut = box(p + "scale_cutter", (0.01, 1.5, 1.8), (x0 + 0.78, 0.15, 2.25), m["plastic"])
            for ob in (fl, cut):
                for attr in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                    setattr(ob, attr, False)


def queue():
    """Retractable-belt queue posts: a two-row serpentine in front of the open position. Every post sits wholly inside
    the wide or wholly outside it (none cut by the frame edge); the lane turns at the far left into the approach."""
    rows = [(-2.1, [-4.6, -2.6, -0.6, 1.0]), (-3.3, [-4.6, -2.6, -0.3])]
    for j, (y, xs) in enumerate(rows):
        for i, x in enumerate(xs):
            stanchion(f"q{j}_{i}", x, y)
        for i in range(len(xs) - 1):
            if j == 0 and i == 0:
                continue   # the turn from the lane into the approach to the desk
            qbelt(f"q{j}_belt{i}", (xs[i], y), (xs[i + 1], y))
    qbelt("q_link0", (-4.6, -2.1), (-4.6, -3.3))
    # where the next passenger waits: a dark rubber inlay in the floor (no words)
    box("wait_line", (1.7, 0.05, 0.002), (0.5, -1.3, 0.0005), materials()["kick"])


def stanchion(name, x, y):
    m = materials()
    sk.cyl(name + "_base", 0.17, 0.018, (x, y, 0.009), m["iron"], verts=40, r2=0.165)
    sk.cyl(name + "_dome", 0.14, 0.035, (x, y, 0.0355), m["chrome"], verts=40, r2=0.05)
    sk.cyl(name + "_post", 0.03, 0.86, (x, y, 0.053 + 0.43), m["chrome"], verts=24)
    sk.cyl(name + "_head", 0.036, 0.1, (x, y, 0.94), m["chrome"], verts=24)
    sk.cyl(name + "_cap", 0.036, 0.014, (x, y, 0.997), m["iron"], verts=24, r2=0.028)
    return (x, y)


def qbelt(name, a, b, z=0.935):
    m = materials()
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) - 0.075
    ang = math.atan2(dy, dx)
    box(name, (L, 0.004, 0.05), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), m["fabric"], rot=(0, 0, ang))
    ex, ey = b[0] - math.cos(ang) * 0.045, b[1] - math.sin(ang) * 0.045
    box(name + "_clip", (0.02, 0.012, 0.055), (ex, ey, z), m["iron"], bevel=0.002, rot=(0, 0, ang))


def checkin_row():
    for i, x0 in enumerate(POSITIONS):
        open_ = i == 0
        desk(x0, i, open_)
        scale(x0, i, open_)
        position_lights(x0, i, {0: 1.0, 3: 0.085}.get(i, 0.0))
    left = POSITIONS[-1] - 0.9
    right = POSITIONS[0] + SX + 0.5
    bulkhead(left - 0.3, right + 0.75)
    tray((POSITIONS[1] + SX - 0.05, 0.42, PLATE + 0.008), 9)   # a closed bag drop: a tray left on the scale


# ---------------------------------------------------------------- props and people
def bags():
    xs = POSITIONS[0] + SX
    duffel = props.load("extra-bag-closed", size=0.75, axis="long", loc=(xs - 0.01, 0.25, PLATE), turn_deg=3, sat=0.5,
                        val=0.25, rough_add=0.3)
    props.load("dawn-suitcase", size=0.66, axis="z", loc=(xs + 0.07, 0.69, PLATE), turn_deg=-84, sat=0.6)
    checkin_hall_trolley.trolley(materials(), (-0.85, -1.1, 0), 100)   # nose toward the counter, handle to the hall
    focus("focus_duffel", (xs - 0.01, 0.25, PLATE + duffel["dims"][2] * 0.5))


