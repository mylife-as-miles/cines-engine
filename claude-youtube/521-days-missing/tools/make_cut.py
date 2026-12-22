#!/usr/bin/env python3
"""The shot plan -> the cut: design/shotplan.json -> design/edit/cut.json, deterministically (same plan, same cut).

    <gfx python> tools/make_cut.py [--plan design/shotplan.json] [--overrides design/edit/overrides.json] [--out design/edit/cut.json]

Then `tools/assemble.py all` renders it. The plan's shape (the design team's):
  {"chapters": [{"chapter", "title", "super": {"text", "on_shot"}}],
   "shots": [{"id", "line", "from", "to", "kind": "3d|gfx|doc|map|photo|type", "stage", "cam", "dial", "gfx",
              "over": "full|screen|page|frame", "see", "move", "words", "hero", "note"}], ...}
optional top-level "head" (silence before the first line, default 0.6 s), "holds" ({"03.02": 1.5}: a silence after a
line), "tail", "name" (default "cut"), "lines" ({"from", "to"} or a list; default: every line of the chapters from the
first shot's to the last shot's, so a chapter's last line is kept even when no shot starts in it), "voice" (the
narration's lines file, V2 "audio/vo/scratch/v2/lines.json"; none: V1's audio/vo/scratch/lines.json), "timing" (a
timing file for the clock; when the plan names a voice but no timing, audio/vo/timing_<name>.json is used if it exists,
V2's audio/vo/timing_v2.json), "plates" ({"<shot id>": "<stage>/final_<cam>"}: the render each shot uses, by name).

How a plan shot becomes a cut shot:
  at       "<line>@<from>": `from` is a fraction of the line's spoken length (negative: back into the pause before it).
           `to` is not needed: each shot runs to the next one's start. It is kept as "to" for reading.
  3d       a plate: the plan's `plates` entry for the shot ("lake_town/final_porch_night" -> out/stages/lake_town/
           final_porch_night.png, or frames/raw/lake_town/porch_night.png); without one, frames/raw/<stage>/<cam>.png or
           out/stages/<stage>/final_<cam>.png (with a dial: <cam>_<dial>, when that frame exists). With gfx and over "screen" or "page": the graphic (gfx/<name>.html, or a .png/.pdf path)
           laid on the plate's screen or sheet through its corner pins; over "frame": the graphic over the plate with alpha.
  gfx, map a canvas page gfx/<name>.html (gfx "name" or "name:mode", mode default "main"), full frame; with a stage and
           over "frame", over that plate instead.
  doc      with a stage: the page laid on the plate's sheet (kind page); without: the canvas page full frame.
  photo    the still named by gfx (a path), with a slow push.
  type     the dark ground with the words as one large word.
  move     "push in 3%", "pull out 2%", "drift left 2%", "drift right", "tilt up 1%" (combine with commas); default push in 3 %.
  words    story type on the shot: a date or a place (digits or a month) as a super, anything else as one large word; a
           dict {"mode", ...params} is passed as it is, except "t0", "hold", "at", "until" and "t1", which are the layer's own
           ("t0": {"at": anchor} starts it on a narration anchor and "t1": {"at": anchor} ends it on one; a "card" holds
           to the cut unless it says "hold": false). A chapter's super lands on its `on_shot` ("A / B"
           sets two lines).
  needs    a gfx page that draws plates itself (split_frame) lists them from its data file, so the shot is missing (a
           dark ground, or a slate) until they exist.
Hand changes live in design/edit/overrides.json, {"<shot id>": {field: value}}, applied last so a new plan keeps them: a
value replaces the field, null removes it, "drop": true removes the shot, "add_layers": [...] appends layers.
Shots whose frame, pins or graphic do not exist yet are listed (stdout and the cut's "missing"); the assembler renders
them as a plain dark ground with nothing on it, or, with --slates (a rough cut: "slates": true in the cut), as a flat
dark slate with the shot id small in its top left corner, a work marker.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import assemble as A  # noqa: E402

MONTHS = r"(january|february|march|april|may|june|july|august|september|october|november|december)"


def parse_move(m):
    if isinstance(m, dict):
        return m
    out = {}
    for part in re.split(r"[,;]| and ", str(m or "").lower()):
        mm = re.search(r"(push|pull|dolly|drift|pan|truck|tilt|pedestal)\w*\s*(in|out|left|right|up|down)?\s*(-?[0-9.]+)?\s*%?", part)
        if not mm:
            continue
        what, way, pct = mm.group(1), mm.group(2), mm.group(3)
        if what in ("push", "pull", "dolly"):
            v = float(pct or 3)
            out["push"] = -v if (what == "pull" or way == "out") else v
        elif what in ("drift", "pan", "truck"):
            v = float(pct or 2)
            out["drift"] = -v if way == "left" else v
        else:
            v = float(pct or 1.5)
            out["tilt"] = -v if way == "down" else v
    return out or {"push": 3}


def fmt(x):
    return f"{float(x):.3f}".rstrip("0").rstrip(".")


def at_of(s):
    f = float(s.get("from", 0) or 0)
    return s["line"] if f == 0 else f"{s['line']}@{fmt(f)}"


def type_layer(words):
    if isinstance(words, dict):
        d = dict(words)
        L = {"page": "type", "mode": d.pop("mode", "word")}
        for k in ("t0", "at", "until", "t1", "hold"):      # the layer's own timing, not the page's parameters
            if k in d:
                v = d.pop(k)
                if isinstance(v, dict) and "at" in v:       # "t0": {"at": anchor} starts on a narration anchor,
                    k = "until" if k in ("t1", "until") else "at"   # "t1": {"at": anchor} ends on one
                    v = v["at"]
                L[k] = v
        if L["mode"] == "card":                             # the legal card stays to the end of its shot
            L.setdefault("hold", True)
        L["params"] = d
        return L
    w = str(words).strip()
    m = re.fullmatch(r"(?:day\s+)?(\d+)(?:\s+days?)?", w.lower())
    if m:                                                  # a day count: the counter, landing 1.8 s in
        return {"page": "type", "mode": "counter", "params": {"to": int(m.group(1)), "land": 1.8, "run": 1.5, "pos": "c"}}
    if re.search(r"\d", w) or re.search(MONTHS, w.lower()):
        a, _, b = w.partition(" / ")
        return {"page": "type", "mode": "super", "params": {"a": a.upper(), **({"b": b.upper()} if b else {}), "pos": "tl"}}
    return {"page": "type", "mode": "word", "params": {"w": w.upper(), "pos": "c"}}


def gfx_ref(g):
    name, _, mode = str(g).partition(":")
    return name, (mode or "main")


PLATES = {}                                                 # the plan's "plates": shot id -> "<stage>/final_<cam>"


def plate_of(s):
    named = PLATES.get(s["id"])
    if named:                                              # the plan names the render: "<stage>/final_<cam>" -> "<stage>/<cam>"
        stage, _, cam = str(named).strip("/").partition("/")
        cam = cam[:-4] if cam.endswith(".png") else cam
        return f"{stage}/{cam[6:] if cam.startswith('final_') else cam}"
    cam = s["cam"]
    if s.get("dial"):
        alt = f"{cam}_{str(s['dial']).lower()}"
        if A.plate_image({"plate": f"{s['stage']}/{alt}"}):
            cam = alt
    return f"{s['stage']}/{cam}"


def tex_of(g):
    g = str(g)
    if g.lower().endswith(".pdf"):
        return {"pdf": g}
    if g.lower().endswith((".png", ".jpg", ".jpeg")):
        return {"image": g}
    name, mode = gfx_ref(g)
    return {"gfx": name, "mode": mode if mode != "main" else "screen"}


def page_needs(name, mode):
    """The plates a page draws by itself: split_frame's panels (gfx/data/split_frame.json), each a list of candidates."""
    if name != "split_frame":
        return []
    f = ROOT / "gfx/data/split_frame.json"
    if not f.exists():
        return []
    d = json.load(open(f))
    shot = d.get("shots", {}).get(mode, {})
    keys = []
    for side in ("left", "right"):
        sd = shot.get(side) or {}
        for k in (sd.get("plate"), (sd.get("swap") or {}).get("plate")):
            if k and k not in keys:
                keys.append(k)
    return [d["plates"][k] for k in keys if k in d.get("plates", {})]


def shot_of(s):
    kind, over = s.get("kind", "3d"), s.get("over") or ""
    c = {"id": s["id"], "at": at_of(s), "line": s["line"]}
    if s.get("to") is not None:
        c["to"] = f"{s['line']}@{fmt(s['to'])}"
    layers = []
    has_stage = bool(s.get("stage") and s.get("cam"))
    if kind == "3d" or (kind in ("gfx", "map", "doc") and has_stage and over in ("frame", "screen", "page")):
        c["kind"], c["plate"] = "plate", plate_of(s)
        if s.get("gfx") and over in ("screen", "page") or kind == "doc" and has_stage:
            c["kind"] = "page" if (over == "page" or kind == "doc") else "screen"
            c["tex"] = tex_of(s.get("gfx", ""))
        elif s.get("gfx") and over in ("frame", "full", ""):
            name, mode = gfx_ref(s["gfx"])
            layers.append({"page": name, "mode": mode})
    elif kind in ("gfx", "map", "doc"):
        name, mode = gfx_ref(s.get("gfx") or s["id"])
        c.update(kind="gfx", gfx=name, mode=mode)
        needs = page_needs(name, mode)
        if needs:
            c["needs"] = needs
    elif kind == "photo":
        c.update(kind="photo", photo=s.get("gfx") or s.get("see") or "")
    elif kind == "type":
        c["kind"] = "ground"
        if s.get("words"):
            L = type_layer(s["words"])
            if L["mode"] == "super":
                L["params"]["pos"] = "c"
            layers.append(L)
    else:
        raise SystemExit(f"{s['id']}: unknown kind {kind}")
    if c["kind"] in ("plate", "screen", "page", "photo"):
        c["move"] = parse_move(s.get("move"))
    if s.get("words") and kind != "type":
        layers.append(type_layer(s["words"]))
    if layers:
        c["layers"] = layers
    for k in ("see", "hero", "note"):
        if s.get(k) not in (None, ""):
            c[k] = s[k]
    return c


def apply_overrides(shots, ov):
    out, used = [], set()
    for s in shots:
        o = ov.get(s["id"])
        if o is None:
            out.append(s); continue
        used.add(s["id"])
        if o.get("drop"):
            continue
        s = json.loads(json.dumps(s))
        for k, v in o.items():
            if k == "add_layers":
                s.setdefault("layers", []).extend(v)
            elif v is None:
                s.pop(k, None)
            else:
                s[k] = v
        out.append(s)
    return out, sorted(set(ov) - used)


def missing_of(c, segs):
    """What the assembler would render as a dark ground, and why."""
    miss = []
    for s in c["shots"]:
        try:
            src = A.resolve_source(s, 48, [], segs, A.anchor_time(s["at"], segs))
        except Exception as ex:                  # noqa: BLE001
            miss.append(f"{s['id']}: {ex}"); continue
        if "missing" in src:
            miss.append(f"{s['id']}: {src['missing']}")
        for L in s.get("layers", []):
            p = A.TYPE_PAGE if L.get("page", "type") == "type" else f"gfx/{L['page']}.html"
            if not (ROOT / p).exists():
                miss.append(f"{s['id']}: no page {p} (layer)")
    return miss


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", default="design/shotplan.json")
    ap.add_argument("--overrides", default="design/edit/overrides.json")
    ap.add_argument("--out", default="design/edit/cut.json")
    ap.add_argument("--slates", action="store_true", help="a rough cut: every missing shot is a dark slate carrying its id")
    a = ap.parse_args()
    plan = json.load(open(ROOT / a.plan))
    PLATES.clear(); PLATES.update(plan.get("plates") or {})
    voice = {}
    if plan.get("voice"):                                  # the narration this plan is timed on (none: V1's)
        voice["voice"] = plan["voice"]
        tm = plan.get("timing") or f"audio/vo/timing_{plan.get('name', 'cut')}.json"
        if (ROOT / tm).exists():
            voice["timing"] = tm
        elif plan.get("timing"):
            raise SystemExit(f"the plan's timing file {tm} does not exist")
    shots = [shot_of(s) for s in plan["shots"]]
    byid = {s["id"]: s for s in shots}
    if len(byid) != len(shots):
        raise SystemExit("the plan has two shots with one id")
    for ch in plan.get("chapters", []):
        sup = ch.get("super")
        if sup and sup.get("text") and sup.get("on_shot") in byid:
            top, _, sub = sup["text"].partition(" / ")
            byid[sup["on_shot"]].setdefault("layers", []).insert(0, {"page": "type", "mode": "super", "t0": 0.3,
                "params": {"a": top.upper(), **({"b": sub.upper()} if sub else {}), "pos": sup.get("pos", "tl")}})
        elif sup and sup.get("on_shot"):
            print(f"WARNING chapter {ch.get('chapter')}: super on {sup['on_shot']}, which is not in the plan")
    ov_path = ROOT / a.overrides
    ov = json.load(open(ov_path)) if ov_path.exists() else {}
    shots, unmatched = apply_overrides(shots, ov)
    # the narration runs whole chapters: from the first line of the first shot's chapter to the last line of the last
    # shot's chapter (or the plan's own "lines"), so a line that no shot starts in (the chapter's last, under a shot
    # that began in the line before) is never dropped from the clock
    used = sorted({s["line"] for s in shots})
    if plan.get("lines"):
        sel = plan["lines"]
        lines = [sel["from"], sel["to"]] if isinstance(sel, dict) else [sel[0], sel[-1]]
    else:
        all_ids = sorted(A.load_lines(voice))
        lines = [next(i for i in all_ids if i[:2] == used[0][:2]), [i for i in all_ids if i[:2] == used[-1][:2]][-1]]
        sel = {"from": lines[0], "to": lines[-1]}
    cut = {"film": "521 Days Missing", "name": plan.get("name", "cut"),
           "about": f"Made by tools/make_cut.py from {a.plan}" + (f" and {a.overrides}" if ov else "") + "; do not edit by hand "
                    "(hand changes go in the overrides).",
           **voice, "lines": sel, "head": plan.get("head", 0.6), "holds": plan.get("holds", {}),
           "tail": plan.get("tail", 0.0), **({"slates": True} if a.slates else {}), "shots": shots}
    # each shot's start on the clock must come after the one before it
    segs, _ = A.build_clock(cut)
    prev = -1.0
    for s in shots:
        t = A.anchor_time(s["at"], segs)
        if t <= prev:
            print(f"WARNING {s['id']}: starts at {t:.2f} s, not after the shot before it ({prev:.2f} s)")
        prev = t
    cut["missing"] = missing_of(cut, segs)
    if unmatched:
        cut["overrides_unmatched"] = unmatched
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cut, indent=1, ensure_ascii=False, sort_keys=False) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(shots)} shots, lines {lines[0]}-{lines[-1]}, "
          f"{len(cut['missing'])} missing" + (f", overrides for unknown shots {unmatched}" if unmatched else ""))
    for m in cut["missing"]:
        print("  MISSING", m)


if __name__ == "__main__":
    main()
