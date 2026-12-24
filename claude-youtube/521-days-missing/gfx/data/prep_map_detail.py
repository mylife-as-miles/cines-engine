"""gfx/data/map_detail.json: the close-range hydrography for gfx/map.html's close shots (zoom 3 and in), which the region
file leaves out because it reads as noise at region scale: Natural Earth's 10 m North American river supplement and its
small lakes and reservoirs, in the region file's projection (tools/prep_map_data.py's LCC, same parameters), simplified to
0.08 km. Rivers and water only: no roads, no places, nothing the narration has not said.

    <gfx python> -I gfx/data/prep_map_detail.py [--raw archive/media/maps]

It reads ne_10m_rivers_north_america and ne_10m_lakes_north_america (the archive keeps them clipped to Utah, Idaho and
Oregon as *_UT-ID-OR.geojson) and the scalerank 6-12 lakes of ne_10m_lakes. Public domain (see README.md).
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import prep_map_data as M  # noqa: E402  (read-only use: its projection and line helpers)

BOX = (-121.5, -110.0, 40.6, 46.2)          # the close shots: eastern Oregon to home lake


def load_any(raw, stem):
    for p in [Path(raw) / f"{stem}.geojson", Path(raw) / f"{stem}_UT-ID-OR.geojson"]:
        if p.exists():
            return json.load(open(p))["features"]
    raise SystemExit(f"missing {stem}.geojson or {stem}_UT-ID-OR.geojson under {raw}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "archive/media/maps"))
    ap.add_argument("--out", default=str(ROOT / "gfx/data/map_detail.json"))
    a = ap.parse_args()
    proj = M.LCC(-114.5, 43.5, 41.0, 46.0)  # = map_region.json "proj"
    rivers = []
    for f in load_any(a.raw, "ne_10m_rivers_north_america"):
        ls = [ln for ln in M.lines_of(f["geometry"]) if M.bbox_hit(ln, BOX)]
        if ls:
            rivers += M.project_lines(ls, proj, 0.08)
    lakes = []
    for stem, rank in (("ne_10m_lakes_north_america", None), ("ne_10m_lakes", 6)):
        for f in load_any(a.raw, stem):
            r = f["properties"].get("scalerank")
            if rank is not None and (r is None or r < rank):     # the region file already has scalerank <= 5
                continue
            lakes += [ring for l in M.lakes_of([f], proj, BOX, tol=0.08) for ring in l["rings"]]
    data = {"about": "Natural Earth (public domain), close-range rivers and lakes for gfx/map.html; gfx/data/prep_map_detail.py.",
            "proj": proj.spec, "rivers": rivers, "lakes": lakes}
    Path(a.out).write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", a.out, len(rivers), "river lines,", len(lakes), "lake rings,", Path(a.out).stat().st_size, "bytes")


if __name__ == "__main__":
    main()
