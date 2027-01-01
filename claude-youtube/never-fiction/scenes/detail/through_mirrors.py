"""What do the shiny things of a picture mirror? Rays from the camera to every glossy thing, and from there on as a mirror sends them.
It only measures: it adds nothing to the scene and no light.

    import detail.through_mirrors as tm
    for r in tm.mirrors("her_kitchen", "phone"): print(tm.line(r))      # the scene has to stand as that camera's picture is taken

`lost` is the share of a thing's mirrored rays that leave the set and meet nothing: there a phone, a car door or a tap shows black emptiness
(or the plain world colour). Weighted by how strongly each spot mirrors (Fresnel), so that a graze counts for more than a straight look.
"""
import re

import bpy  # first


def span(sock, deep=0):
    """The least and the most a number socket can be, read from its nodes."""
    if not sock.is_linked or deep > 14:
        v = getattr(sock, "default_value", 0.0)
        if isinstance(v, (int, float)):
            return float(v), float(v)
        return float(min(v[:3])), float(max(v[:3]))
    n = sock.links[0].from_node
    s = lambda q: span(q, deep + 1)
    if n.type == "MAP_RANGE":
        q = s(n.inputs["To Min"]) + s(n.inputs["To Max"])
        return min(q), max(q)
    if n.type == "VALTORGB":
        q = [v for e in n.color_ramp.elements for v in e.color[:3]]
        return min(q), max(q)
    if n.type in ("MIX", "MIX_RGB"):
        ab = [i for i in n.inputs if i.enabled and i.name in ("A", "B", "Color1", "Color2")]
        q = [v for i in ab for v in s(i)]
        return (min(q), max(q)) if q else (0.0, 1.0)
    if n.type == "CLAMP":
        a, lo, hi = s(n.inputs[0]), s(n.inputs[1])[0], s(n.inputs[2])[1]
        return max(lo, a[0]), min(hi, a[1])
    if n.type == "VALUE":
        return (n.outputs[0].default_value,) * 2
    if n.type == "MATH":
        a = s(n.inputs[0])
        b = s(n.inputs[1]) if len(n.inputs) > 1 else (0.0, 0.0)
        r = {"ADD": (a[0] + b[0], a[1] + b[1]), "SUBTRACT": (a[0] - b[1], a[1] - b[0]), "MULTIPLY": (min(x * y for x in a for y in b), max(x * y for x in a for y in b)),
             "MAXIMUM": (max(a[0], b[0]), max(a[1], b[1])), "MINIMUM": (min(a[0], b[0]), min(a[1], b[1]))}.get(n.operation, (0.0, 1.0))
        return (max(0.0, r[0]), min(1.0, r[1])) if n.use_clamp else r
    return 0.0, 1.0


def finish_of(m, memo={}):
    """dict(rough, f0, clear, surface) of a material: how it mirrors, and whether one looks through it."""
    if m is None:
        return dict(rough=1.0, f0=0.04, clear=False, surface=True)
    key = m.as_pointer()
    if key in memo:
        return memo[key]
    r = dict(rough=1.0, f0=0.04, clear=False, surface=True)
    out = next((n for n in (m.node_tree.nodes if m.node_tree else ()) if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out is not None:
        r["surface"] = out.inputs["Surface"].is_linked
        todo, seen = [l.from_node for l in out.inputs["Surface"].links], set()
        while todo:
            n = todo.pop()
            if n.name in seen:
                continue
            seen.add(n.name)
            if n.type == "BSDF_PRINCIPLED":
                a = [sum(span(n.inputs[q])) / 2 for q in ("Roughness", "Metallic", "Specular IOR Level", "Transmission Weight", "Coat Weight", "Coat Roughness", "Alpha")]
                r["rough"] = min(r["rough"], a[0], a[5] if a[4] > 0.2 else 1.0)
                r["f0"] = max(r["f0"], 0.6 * a[1], 0.08 * min(1.0, a[2]))
                r["clear"] |= a[3] > 0.5 or a[6] < 0.5
            elif n.type in ("BSDF_GLOSSY", "BSDF_ANISOTROPIC", "BSDF_GLASS", "BSDF_METALLIC"):
                r["rough"] = min(r["rough"], sum(span(n.inputs["Roughness"])) / 2)
            if n.type in ("BSDF_TRANSPARENT", "BSDF_GLASS", "BSDF_REFRACTION"):
                r["clear"] = True
            todo += [l.from_node for i in n.inputs if i.type == "SHADER" for l in i.links]
    memo[key] = r
    return r


def ray(sc, dg, p, d, eye, passed=None):
    """The next thing a lens (eye) or a mirror sees: (place, normal, object, material) or None. Things hidden from it are passed; a mirror's look
    goes on through clear glass, whose name is noted in `passed`."""
    for _ in range(40):
        ok, q, n, i, o, _m = sc.ray_cast(dg, p, d)
        if not ok:
            return None
        if not (o.hide_render or (not o.visible_camera if eye else not o.visible_glossy)):
            e = o.evaluated_get(dg)
            m = None
            if e.type == "MESH" and len(e.material_slots):
                m = e.material_slots[min(e.data.polygons[i].material_index, len(e.material_slots) - 1)].material if i < len(e.data.polygons) else e.material_slots[0].material
            f = finish_of(m)
            if f["surface"] and (eye or not f["clear"]):
                return q, n, o, m
            if passed is not None and f["surface"]:
                passed.append(base(o.name))
        p = q + d * max(1e-4, 1e-5 * q.length)
    return None


base = lambda s: re.sub(r"[._ ]?\d+$", "", re.sub(r"\.\d+$", "", s))


def mirrors(place, cam, grid=(112, 63), rough=0.36, bounces=3):
    """The glossy things in the picture of the active camera, most mirroring first: [dict(thing, material, share of the picture, rough, strength,
    lost, low, lost_to, sees)]. A mirror in a mirror is followed `bounces` times."""
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    c = sc.camera.evaluated_get(dg)
    M = c.matrix_world
    tr, br, bl, tl = c.data.view_frame(scene=sc)
    R = {}
    for iy in range(grid[1]):
        for ix in range(grid[0]):
            u, v = (ix + 0.5) / grid[0], (iy + 0.5) / grid[1]
            d = (M.to_3x3() @ (tl + (tr - tl) * u + (bl - tl) * v)).normalized()
            p = M.translation.copy()
            a = ray(sc, dg, p + d * c.data.clip_start, d, True)
            if a is None:
                continue
            q, n, o, m = a
            f = finish_of(m)
            if f["rough"] > rough:
                continue
            e = R.setdefault((base(o.name), m.name if m else "-"), dict(n=0, w=0.0, lost=0.0, low=0.0, sees={}, by={}, rough=f["rough"]))
            n = -n if n.dot(d) > 0 else n
            w = f["f0"] + (1 - f["f0"]) * (1 - min(1.0, -n.dot(d))) ** 5
            e["n"] += 1
            e["w"] += w
            for b in range(bounces):
                d = d - n * (2 * d.dot(n))
                glass = []
                a = ray(sc, dg, q + n * 3e-4, d, False, glass)
                if a is None or finish_of(a[3])["f0"] < 0.3 or finish_of(a[3])["rough"] > 0.2:
                    break
                q, n = a[0], a[1]
                n = -n if n.dot(d) > 0 else n
            if a is None:
                e["lost"] += w
                e["low"] += w * (d.z < 0.14)                       # under 8 degrees over the horizon: no open sky, something should stand there
                way = max(zip((abs(d.x), abs(d.y), abs(d.z)), ("+x" if d.x > 0 else "-x", "+y" if d.y > 0 else "-y", "up" if d.z > 0 else "down")))[1]
                k = (f"through {glass[-1]} " if glass else "") + way
                e["by"][k] = e["by"].get(k, 0.0) + w
            else:
                k = base(a[2].name)
                e["sees"][k] = e["sees"].get(k, 0.0) + w
    N = grid[0] * grid[1]
    rows = [dict(place=place, cam=cam, thing=k[0], material=k[1], share=e["n"] / N, rough=e["rough"], strength=e["w"] / e["n"], lost=e["lost"] / e["w"], low=e["low"] / e["w"], lost_to=max(e["by"], key=e["by"].get) if e["by"] else "",
                 sees=sorted(((s, v / e["w"]) for s, v in e["sees"].items()), key=lambda t: -t[1])[:3]) for k, e in R.items()]
    return sorted(rows, key=lambda r: -r["share"] * r["strength"])


def line(r):
    return (f"{r['thing'][:22]:22s} {r['material'][:20]:20s} {100 * r['share']:5.2f}% of picture, rough {r['rough']:.2f}, mirrors {100 * r['strength']:3.0f}%, lost {100 * r['lost']:3.0f}%{' ' + r['lost_to'] + f" ({100 * r['low']:.0f}% low)" if r['lost'] >= 0.01 else ''}; sees "
            + ", ".join(f"{s} {100 * v:.0f}%" for s, v in r["sees"]))
