#!/usr/bin/env python3
"""Natural Earth (public domain) -> the small, projected JSON the map pages draw: gfx/data/map_region.json (gfx/map.html),
gfx/data/map_continent.json (gfx/map_continent.html) and gfx/data/search_board.json (gfx/search_pins.html).

    <gfx python> tools/prep_map_data.py [--raw DIR] [--out gfx/data]

Sources (Natural Earth vector 5.2.0-pre GeoJSON, https://github.com/nvkelso/natural-earth-vector, `geojson/<name>.geojson`;
public domain, no credit required): ne_10m_admin_1_states_provinces, ne_10m_admin_2_counties, ne_10m_lakes,
ne_10m_lakes_north_america, ne_10m_rivers_lake_centerlines, ne_10m_populated_places_simple, ne_50m_admin_0_countries
(countries50.geojson), ne_50m_admin_1_states_provinces_lines. The script looks for each file (by name, also inside a
folder of that name) under --raw and then under archive/media/maps/ (the archive's crops, git-ignored).

Every map is pre-projected here (spherical Lambert conformal conic, R = 6371 km) into kilometres with y pointing DOWN
(screen order), rounded to 0.1 km, so a page only scales and translates. Lines are built as arcs (TopoJSON's idea):
a border shared by two states is one arc, simplified once (Douglas-Peucker, ends fixed), and each state's rings are
lists of signed arc indices (~i = arc i reversed), so a shared border is never stroked twice and fills meet exactly.

Town coordinates that Natural Earth lacks are written below with their source (archive/CATALOGUE.md section 2, from
GNIS / Wikipedia values: Garden City 41 deg 56' 47" N, 111 deg 23' 37" W; Huntington 44 deg 21' 03" N, 117 deg 15' 55" W).
Nothing else is placed: no roads, no route, no mileage.
"""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = 6371.0
DEFAULT_RAW = "/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/ne521/raw"

# places the narration names (and the complaint's reported pickup town, drawn only as an unnamed point)
TOWNS = {
    "garden_city": (41.9464, -111.3936),   # GNIS / Wikipedia (CATALOGUE.md: 41.947, -111.393)
    "huntington": (44.3508, -117.2653),    # GNIS / Wikipedia (CATALOGUE.md: 44.351, -117.266)
    "perry": (41.4650, -112.0320),         # CATALOGUE.md (approx.): the arc's unnamed Utah end
    "salt_lake_city": (40.7770, -111.9320),  # Natural Earth populated places
    "logan": (41.7359, -111.8336),         # Natural Earth populated places
    "logan_canyon": (41.80, -111.65),      # mid-canyon on US-89 (CATALOGUE.md mouth 41.742 -111.783, summit 41.92 -111.52)
    "ontario": (44.0266, -116.9619),       # Natural Earth populated places
    "boise": (43.6086, -116.2275),         # Natural Earth populated places
}


class LCC:
    def __init__(self, lon0, lat0, lat1, lat2):
        r = math.radians
        self.l0, f1, f2, f0 = r(lon0), r(lat1), r(lat2), r(lat0)
        t = lambda f: math.tan(math.pi / 4 + f / 2)
        self.n = math.log(math.cos(f1) / math.cos(f2)) / math.log(t(f2) / t(f1))
        self.F = math.cos(f1) * t(f1) ** self.n / self.n
        self.rho0 = R * self.F / t(f0) ** self.n
        self.t = t
        self.spec = {"type": "lcc", "lon0": lon0, "lat0": lat0, "lat1": lat1, "lat2": lat2, "R_km": R, "units": "km, y down"}

    def __call__(self, lon, lat):
        rho = R * self.F / self.t(math.radians(lat)) ** self.n
        th = self.n * (math.radians(lon) - self.l0)
        return rho * math.sin(th), -(self.rho0 - rho * math.cos(th))


def find(raw, name):
    alias = {"countries50": ["countries50", "ne_50m_admin_0_countries"]}.get(name, [name])
    for base in [Path(raw), Path(raw).parent.parent / "ne", ROOT / "archive/media/maps"]:
        for nm in alias:
            for p in [base / f"{nm}.geojson", base / nm / f"{nm}.geojson"]:
                if p.exists():
                    return p
    raise SystemExit(f"missing {name}.geojson under {raw} or archive/media/maps (see the docstring for the source)")


def load(raw, name):
    return json.load(open(find(raw, name)))["features"]


def polys(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def lines_of(geom):
    if geom["type"] == "LineString":
        return [geom["coordinates"]]
    if geom["type"] == "MultiLineString":
        return geom["coordinates"]
    return []


def bbox_hit(coords, box):
    lo0, lo1, la0, la1 = box
    return any(lo0 <= x <= lo1 and la0 <= y <= la1 for x, y in coords[:: max(1, len(coords) // 400)] + coords[-1:])


def dp(pts, tol):
    """Douglas-Peucker with both ends fixed (iterative)."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            x, y = pts[i]
            d = abs(dy * (x - x1) - dx * (y - y1)) / L if L > 1e-12 else math.hypot(x - x1, y - y1)
            if d > best:
                best, bi = d, i
        if best > tol and bi > 0:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def rnd(v):
    return round(v, 1)


def flat(pts):
    return [c for p in pts for c in (rnd(p[0]), rnd(p[1]))]


def topology(features, proj, tol_of):
    """features: [(name, [ring lonlat lists])]. Returns arcs (flat km lists), each arc's owner names, and per feature its
    rings as signed arc refs. tol_of(owners) gives each arc's simplification tolerance in km."""
    q = lambda p: (round(p[0] * 1e6), round(p[1] * 1e6))
    seg = {}
    rings = []
    for name, rr in features:
        for ring in rr:
            pts = [q(p) for p in ring]
            out = [pts[0]]
            for p in pts[1:]:
                if p != out[-1]:
                    out.append(p)
            if out[0] == out[-1]:
                out.pop()
            if len(out) < 3:
                continue
            rings.append((name, out))
            for i in range(len(out)):
                a, b = out[i], out[(i + 1) % len(out)]
                seg.setdefault((a, b) if a < b else (b, a), set()).add(name)
    arcs, arc_ix, owners, refs = [], {}, [], {}
    for name, pts in rings:
        n = len(pts)
        own = [frozenset(seg[(pts[i], pts[(i + 1) % n]) if pts[i] < pts[(i + 1) % n] else (pts[(i + 1) % n], pts[i])]) for i in range(n)]
        cuts = [i for i in range(n) if own[i] != own[i - 1]]
        if not cuts:
            chains = [(pts + [pts[0]], own[0])]
        else:
            s = cuts[0]
            chains, cur = [], [pts[s]]
            for k in range(n):
                i = (s + k) % n
                cur.append(pts[(i + 1) % n])
                nxt = (i + 1) % n
                if nxt in cuts or k == n - 1:
                    chains.append((cur, own[i]))
                    cur = [pts[nxt]]
        my = []
        for ch, ow in chains:
            key, rev = tuple(ch), tuple(reversed(ch))
            if key in arc_ix:
                my.append(arc_ix[key])
            elif rev in arc_ix:
                my.append(~arc_ix[rev])
            else:
                arc_ix[key] = len(arcs)
                arcs.append(ch)
                owners.append(sorted(ow))
                my.append(len(arcs) - 1)
        refs.setdefault(name, []).append(my)
    out_arcs = []
    for ch, ow in zip(arcs, owners):
        km = [proj(x / 1e6, y / 1e6) for x, y in ch]
        tol = tol_of(ow)
        if km[0] == km[-1] and len(km) > 4:                 # a closed ring as one arc: simplify its two halves
            h = len(km) // 2
            km = dp(km[: h + 1], tol)[:-1] + dp(km[h:], tol)
        else:
            km = dp(km, tol)
        out_arcs.append(flat(km))
    return out_arcs, owners, refs


def project_lines(lines, proj, tol):
    out = []
    for ln in lines:
        km = dp([proj(x, y) for x, y in ln], tol)
        if len(km) >= 2:
            out.append(flat(km))
    return out


def graticule(proj, lons, lats, lon_rng, lat_rng):
    g = {"lon": [], "lat": []}
    for lo in lons:
        g["lon"].append({"v": lo, "line": flat([proj(lo, la / 4) for la in range(int(lat_rng[0] * 4), int(lat_rng[1] * 4) + 1)])})
    for la in lats:
        g["lat"].append({"v": la, "line": flat([proj(lo / 4, la) for lo in range(int(lon_rng[0] * 4), int(lon_rng[1] * 4) + 1)])})
    return g


def lakes_of(feats, proj, box, names=None, max_rank=None, tol=0.15):
    out = []
    for f in feats:
        p = f["properties"]
        nm = p.get("name")
        if names is not None and nm not in names:
            continue
        if max_rank is not None and (p.get("scalerank") is None or p["scalerank"] > max_rank):
            continue
        rings = []
        for poly in polys(f["geometry"]):
            outer = poly[0]
            if not bbox_hit(outer, box):
                continue
            km = [proj(x, y) for x, y in outer]
            km = dp(km, tol)
            if len(km) >= 4:
                rings.append(flat(km))
            for hole in poly[1:]:                           # islands in a lake: drawn as land again (even-odd)
                kh = dp([proj(x, y) for x, y in hole], tol)
                if len(kh) >= 4:
                    rings.append(flat(kh))
        if rings:
            out.append({"name": nm, "rings": rings})
    return out


def size_of(path):
    return f"{path.stat().st_size / 1024:.0f} KB"


def area_km2(ring, proj):
    pts = [proj(lon, lat) for lon, lat in ring]
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def region(raw, out):
    proj = LCC(-114.5, 43.5, 41.0, 46.0)
    box = (-128.0, -101.0, 36.0, 51.0)
    FOCUS = {"Utah", "Idaho", "Oregon"}
    feats = []
    for f in load(raw, "ne_10m_admin_1_states_provinces"):
        p = f["properties"]
        if p.get("adm0_a3") not in ("USA", "CAN"):
            continue
        # islands drop out under an area (km2): offshore rocks along Oregon's coast, the San Juans and the rest of
        # Puget Sound's islands, which read as noise when the map leans back at 06.05
        least = 30 if p["name"] in FOCUS else 250
        rr = [poly[0] for poly in polys(f["geometry"]) if bbox_hit(poly[0], box) and area_km2(poly[0], proj) >= least]
        if rr:
            feats.append((p["name"], rr))
    tol = lambda ow: 0.25 if FOCUS & set(ow) else 1.1
    arcs, owners, refs = topology(feats, proj, tol)
    # only the lakes that hold their shape at region scale (Natural Earth scalerank 5 or less): the Great Salt Lake,
    # Utah Lake, Bear Lake (beside Garden City), Malheur ... small reservoirs read as noise at this scale
    lakes = lakes_of(load(raw, "ne_10m_lakes"), proj, box, max_rank=5, tol=0.12)
    rivers = []
    for f in load(raw, "ne_10m_rivers_lake_centerlines"):
        p = f["properties"]
        if p.get("name") in ("Snake", "Bear", "Columbia", "Green", "Salmon"):
            ls = [ln for ln in lines_of(f["geometry"]) if bbox_hit(ln, box)]
            if ls:
                rivers.append({"name": p["name"], "lines": project_lines(ls, proj, 0.3)})
    places = {k: [rnd(v) for v in proj(lon, lat)] for k, (lat, lon) in TOWNS.items()}
    data = {"about": "Natural Earth (public domain), projected by tools/prep_map_data.py; see gfx/data/README.md.",
            "proj": proj.spec, "focus": sorted(FOCUS), "arcs": arcs, "arc_owners": owners, "states": refs,
            "lakes": lakes, "rivers": rivers, "places": places,
            "graticule": graticule(proj, range(-128, -100, 2), range(36, 52, 2), (-128, -100), (36, 51))}
    p = out / "map_region.json"
    p.write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", p.relative_to(ROOT), size_of(p), len(arcs), "arcs,", sum(len(a) // 2 for a in arcs), "points")


def continent(raw, out):
    proj = LCC(-100.0, 40.0, 33.0, 45.0)
    feats = []
    for f in load(raw, "countries50"):
        p = f["properties"]
        if p.get("CONTINENT") != "North America":
            continue
        rr = [poly[0] for poly in polys(f["geometry"])]
        rr = [r for r in rr if any(-170 <= x <= -50 and 5 <= y <= 84 for x, y in r[::5] + r[-1:])]
        if rr:
            feats.append((p["ADM0_A3"], rr))
    arcs, owners, refs = topology(feats, proj, lambda ow: 2.5)
    # tiny islands (under about 4 km across after projection) add nothing at continent scale
    inner = []
    for f in load(raw, "ne_50m_admin_1_states_provinces_lines"):
        p = f["properties"]
        if p.get("ADM0_A3") in ("USA", "CAN"):
            inner += project_lines(lines_of(f["geometry"]), proj, 1.5)
    lakes = lakes_of(load(raw, "ne_10m_lakes"), proj, (-170, -50, 5, 84), max_rank=1, tol=1.5)
    pts = []
    for f in load(raw, "ne_10m_populated_places_simple"):
        p = f["properties"]
        if p.get("adm0_a3") not in ("USA", "CAN", "MEX", "GTM", "BLZ", "HND", "SLV", "NIC", "CRI", "PAN", "CUB"):
            continue
        lon, lat = f["geometry"]["coordinates"]
        x, y = proj(lon, lat)
        pts.append([rnd(x), rnd(y), int(p.get("pop_max") or 0), p.get("adm0_a3"), p.get("adm1name") or ""])
    places = {k: [rnd(v) for v in proj(lon, lat)] for k, (lat, lon) in TOWNS.items()}
    data = {"about": "Natural Earth (public domain), projected by tools/prep_map_data.py; see gfx/data/README.md.",
            "proj": proj.spec, "arcs": arcs, "arc_owners": owners, "countries": refs, "state_lines": inner,
            "lakes": lakes, "points": pts, "points_fields": ["x", "y", "pop_max", "adm0_a3", "adm1name"], "places": places,
            "graticule": graticule(proj, range(-170, -40, 10), range(10, 81, 10), (-170, -40), (5, 84))}
    p = out / "map_continent.json"
    p.write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", p.relative_to(ROOT), size_of(p), len(arcs), "arcs,", len(pts), "points")


def board(raw, out):
    """The sheriff's wall map: northern Utah and its edges (a printed state map, no roads, no words)."""
    proj = LCC(-111.7, 41.0, 39.0, 43.0)
    box = (-117.5, -106.0, 38.3, 43.8)
    feats = []
    for f in load(raw, "ne_10m_admin_1_states_provinces"):
        p = f["properties"]
        if p.get("adm0_a3") == "USA":
            rr = [poly[0] for poly in polys(f["geometry"]) if bbox_hit(poly[0], box)]
            if rr:
                feats.append((p["name"], rr))
    arcs, owners, refs = topology(feats, proj, lambda ow: 0.15)
    counties = []
    rich = []
    for f in load(raw, "ne_10m_admin_2_counties"):
        p = f["properties"]
        if p.get("REGION") not in ("UT", "ID", "WY", "NV", "CO"):
            continue
        for poly in polys(f["geometry"]):
            if bbox_hit(poly[0], box):
                km = dp([proj(x, y) for x, y in poly[0]], 0.2)
                counties.append(flat(km))
                if p.get("NAME") == "Rich" and p.get("REGION") == "UT":
                    rich.append(flat(km))
    lakes = lakes_of(load(raw, "ne_10m_lakes"), proj, box, max_rank=8, tol=0.1)
    lakes += lakes_of(load(raw, "ne_10m_lakes_north_america"), proj, box, tol=0.1)
    rivers = []
    for f in load(raw, "ne_10m_rivers_lake_centerlines"):
        p = f["properties"]
        ls = [ln for ln in lines_of(f["geometry"]) if bbox_hit(ln, box)]
        if ls and (p.get("scalerank") or 9) <= 9:
            rivers.append({"name": p.get("name"), "lines": project_lines(ls, proj, 0.25)})
    places = {k: [rnd(v) for v in proj(lon, lat)] for k, (lat, lon) in TOWNS.items()}
    towns = []                                             # real places for the pins (unnamed on the board)
    for f in load(raw, "ne_10m_populated_places_simple"):
        p = f["properties"]
        if p.get("adm0_a3") == "USA" and p.get("adm1name") == "Utah":
            lon, lat = f["geometry"]["coordinates"]
            towns.append([rnd(proj(lon, lat)[0]), rnd(proj(lon, lat)[1]), int(p.get("pop_max") or 0)])
    data = {"about": "Natural Earth (public domain), projected by tools/prep_map_data.py; see gfx/data/README.md.",
            "proj": proj.spec, "arcs": arcs, "arc_owners": owners, "states": refs, "counties": counties, "rich_county": rich,
            "lakes": lakes, "rivers": rivers, "places": places, "utah_towns": towns}
    p = out / "search_board.json"
    p.write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", p.relative_to(ROOT), size_of(p), len(arcs), "arcs,", len(counties), "county rings")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default=DEFAULT_RAW)
    ap.add_argument("--out", default="gfx/data")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    region(a.raw, out)
    continent(a.raw, out)
    board(a.raw, out)


if __name__ == "__main__":
    main()
