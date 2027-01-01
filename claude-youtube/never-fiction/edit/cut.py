#!/usr/bin/env python3
"""The cut: plan + script + the voices that exist -> edit/cut.json. Same inputs, same cut.

    python3 edit/cut.py [--as-planned] [--quiet]

Reads   design/shotplan.json, script/script.json, out/vo/lines/lines.json (the narrator's takes, once they are recorded),
        edit/real.json (where each real recording lies, once they have come) and what stands in out/clips and out/stages.
Writes  edit/cut.json            every shot: first and last frame, where its picture comes from, its move, what is heard on it
        out/edit/script_now.json the script as this cut needs it: a real voice that never came is a narrator's line here
        out/edit/timing.json     the same times in the form that the music wants (audio/score/score.py --timing ...)
        out/film/missing.txt     what is missing or standing in
        out/film/captions.srt    every spoken word, for YouTube
        With --as-planned all of them get "_planned" in their names and cut_planned.json lies in out/edit: cut.json is always today's cut.

How long a row is: a narrator's row is its take plus its pause; without a take, the seconds that the script gives it. A real
recording is as long as the piece of it that real.json names. If the recording is not there, the row's "without" is read by
the narrator instead, or the row drops out when "without" says so, and everything after it moves. --as-planned counts every
recording as if it were there (silent), for looking at the cut the script plans.
A row's shots share its time as in the plan. Cut points are whole frames, rounded from the running time, so nothing drifts.
"""
import argparse
import json
import os
import re
import struct
import subprocess
import sys
import textwrap

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import depth  # noqa: E402

ROOT = os.path.dirname(HERE)
FPS = 24
NONE = 0.6 / FPS                                                     # what lies so near to a cut lies on the other side of it
LEAST, LONGEST = 0.34, 0.75                                          # how far a pause between two lines may give way to the music
PAUSE = 0.45                                                         # after a line that names no pause of its own (script/tools/clock.py)
HIS_VOICE = ("2.21", "2.24", "2.26", "4.03")                         # rows in which he himself is heard: 4.16 speaks of his voice
AFTER_REAL = {"4.03": 0.5}                                           # half a second of nothing before the cut to gold; other recordings: PAUSE
INSTEAD = {"2.27b": ("hospital_bay", "him_far", "night")}            # a shot whose picture has another name than the plan gives it (the lead, 1 January)
BEFORE = 6 / 24                                                       # seconds of picture and room before the first word: telephones and websites swallow the first tenth, and the ear needs a moment
MARKS = {"2.08b": {"lets go": 0.30, "strikes": 1.35, "strikes again": 1.50}, "2.10a": {"the television stops": 1.25}, "2.29a": {"the television goes off": 0.75}}      # seconds into a clip, for the sound
LANDS = {"2.08b": ("strikes", 0.30)}                                 # this mark comes so many seconds after the row's last word: the shot starts where that makes it start
P = lambda *a: os.path.join(ROOT, *a)
load = lambda f, d=None: json.load(open(f, encoding="utf8")) if os.path.exists(f) else d
rel = lambda f: os.path.relpath(f, ROOT)


# ------------------------------------------------------------------------------------------------ time
def read_time(s):
    """Seconds the narrator needs (script/tools/clock.py, measured on the voice itself)."""
    s = re.sub(r"\d", "xxxx", s)
    letters = len(re.sub(r"[^A-Za-z]", "", s))
    return max(0.6, -0.17 + .0758 * letters + .2077 * len(re.findall(r'[.?!…]["”’]?\s', s)) + .2039 * len(re.findall(r'[,;:]["”’]?\s', s)))


def rows_now(script, takes, real, as_planned):
    """Every row that is in this cut, with its time. voice: 'take' recorded, 'real' a recording, 'planned' silence of the right length."""
    heard = as_planned or any(ready(real, i) for i in HIS_VOICE)
    out, gone, t = [], [], 0.0
    for r in script["rows"]:
        kind, say, was = r["kind"], r["say"], None
        q = dict(id=r["id"], t=t, kind=kind, voice=None, who=r.get("who"))
        if kind == "v":
            clip = ready(real, r["id"])
            if clip or as_planned:
                q["voice"] = "real" if clip else "planned"
                q["clip"] = clip
                speech = clip["to"] - clip["from"] if clip else r["sec"] - r.get("after", 0.0)
                after = clip.get("after", r.get("after", AFTER_REAL.get(r["id"], PAUSE))) if clip else r.get("after", 0.0)
            elif "left out" in r["without"]:
                gone.append(dict(id=r["id"], t=round(t, 3), say=say))
                continue
            else:
                kind, was = "n", "without"
                say = say if r["without"].startswith("The narrator reads") else r["without"]
        elif r.get("without") and not heard:
            say, was = r["without"], "without"
        if kind in "nq":
            after = r.get("after", PAUSE)
            take = takes.get(r["id"])
            if take and take["text"] == say:
                q["voice"], q["file"], speech = "take", take["path"], take["duration"]
            else:
                q["voice"], speech = "planned", (read_time(say) if was else r["sec"] - after)
                q["stale"] = bool(take)
        elif kind in "tb":
            speech, after = (0.0, r["sec"])
        q.update(kind=kind, say=say, said=t + speech, end=t + speech + after)
        if was:
            q["instead"] = True
        if r.get("chapter_start"):
            q["chapter"] = r["chapter_start"]
        out.append(q)
        t = q["end"]
    return out, gone


def settle(rows, keep):
    """The pauses a little longer or shorter, so that the rows at which a piece of music starts keep the times it was written for (edit/keep.json).
    Inside a stretch every pause after a line gets the same share; what that cannot carry goes to the holds (no words, or silence after the words).
    Pauses stay between LEAST and LONGEST seconds, a hold loses at most a fifth, the title and the chapter cards nothing (their words have their own time); what is left over waits for the next stretch. The words never change."""
    if not keep: return rows
    at, moved = dict(keep["at"]), 0.0
    marks = [i for i, r in enumerate(rows) if r["id"] in at] + [len(rows)]; a = 0
    for b in marks:
        seg = rows[a:b]
        for r in seg: moved += (r["end"] - r["t"] - keep["instead"].get(r["id"], 0)) if r.get("voice") == "real" else 0
        if not seg: continue
        t0 = rows[a - 1]["end"] if a else 0.0
        need = (at[rows[b]["id"]] if b < len(rows) else keep["end"]) + moved - t0 - sum(r["end"] - r["t"] for r in seg)
        gap = {r["id"]: r["end"] - r["said"] for r in seg}; lines = [r["id"] for r in seg if r["said"] > r["t"] and .3 < gap[r["id"]] <= .7 and r["id"] not in AFTER_REAL]; holds = [r["id"] for r in seg if gap[r["id"]] > .7 and r["kind"] != "t" and not r.get("chapter")]
        for who, lo, hi in ((lines, lambda g: LEAST, lambda g: LONGEST), (holds, lambda g: .8 * g, lambda g: 1.1 * g)):
            was = {i: gap[i] for i in who}
            for _ in range(6):
                free = [i for i in who if (need > 1e-6 and gap[i] < hi(was[i]) - 1e-6) or (need < -1e-6 and gap[i] > lo(was[i]) + 1e-6)]
                if not free: break
                for i in free: gap[i] = min(max(gap[i] + need / len(free), lo(was[i])), hi(was[i]))
                need = (at[rows[b]["id"]] if b < len(rows) else keep["end"]) + moved - t0 - sum(r["said"] - r["t"] + gap[r["id"]] for r in seg)
        t = t0
        for r in seg: said = r["said"] - r["t"]; r["t"], r["said"] = t, t + said; t = r["end"] = r["said"] + gap[r["id"]]
        a = b
    return rows


def ready(real, i):
    """The entry of a real recording, if its file is there too."""
    c = real.get(i)
    return c if c and c.get("file") and os.path.exists(P(c["file"])) else None


def takes_now():
    """The narrator's takes: {row: {text, duration, path}}. The voice tool keeps the list (audio/vo/tools/vo_kokoro.py)."""
    d = os.environ.get("TAKES", P("out/vo/lines"))                    # TAKES: another folder of takes, for a test
    return {x["id"]: dict(text=x["text"], duration=x["duration"], path=rel(os.path.join(d, x["file"])))
            for x in load(os.path.join(d, "lines.json"), []) if os.path.exists(os.path.join(d, x["file"]))}


# ------------------------------------------------------------------------------------------------ pictures
# what may stand in for a camera that has no picture yet: other cameras of the same place, nearest first. None: nothing may
# (the table's pictures carry words, and a stand-in with somebody else's words on it says something untrue).
NEAR = {
    "her_kitchen": dict(cups="table", cups_close="table phone", maria_window="window wide", place="table", partner_window="window wide", phone_lights="phone", phone_him="phone",
                        maria_reaches="phone table", clock="wide", wide="window", ceiling="wide window", partner_stands="wide window", from_street="window wide"),
    "romania_table": dict(window="chair wide", wide_two="wide", place="chair wide", candle="chair wide"),
    "hospital_bay": dict(nurse="him bay wide", corridor_police="him wide", clock_342="clock"),
    "photo": dict(first="first", name="first", tune="later first"),
    "evidence_table": None,
}
ANY = r"^(final|color|look|proof|t|prev|test)(\d*)_(.+)$"
RANK = dict(final=5, color=5, look=4, proof=3, t=2, test=2, prev=1)
NOT = re.compile(r"\.(big|luma)\.|^(bench|mask|glass|back)|\.back\d|_size|layers|_depth(_|$|\.)")


def slug(s): return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def png_size(f):
    with open(f, "rb") as s: h = s.read(24)
    return struct.unpack(">II", h[16:24]) if h[:8] == b"\x89PNG\r\n\x1a\n" else (0, 0)


def shelf(place):
    """All pictures of a place: [(name after its prefix, rank, number, width, raw file, printed file)]."""
    d = P("out/gfx/looks") if place == "photo" else P("out/stages", place)
    out = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith(".png") or NOT.search(f) or f.endswith("_graded.png"): continue
        stem = f[:-4]
        if place == "photo":
            if stem.startswith("photo_"): out.append((stem[6:], 4, 0, png_size(os.path.join(d, f))[0], None, os.path.join(d, f)))
            continue
        m = re.match(ANY, stem)
        if not m: continue
        g = os.path.join(d, stem + "_graded.png")
        out.append((m[3], RANK[m[1]], int(m[2] or 0), png_size(os.path.join(d, f))[0], os.path.join(d, f), g if os.path.exists(g) else None))
    return out


def camera_of(name, cams):
    """Which camera a picture's name belongs to: him_far_night is him_far's, not him's."""
    return max((c for c in cams if name == c or name.startswith(c + "_")), key=len, default=None)


def best(pics, cam, cams, state=None, final=None):
    """The best picture of a camera. state: pictures of that state first, then those whose name carries none."""
    hit = []
    for name, rank, n, w, raw, printed in pics:
        if camera_of(name, cams | {cam}) != cam: continue
        if final is not None and (rank == 5) != final: continue
        tail = name[len(cam) + 1:]
        fits = 2 if state and tail == state else 1 if not tail or not state else 0
        hit.append((rank, fits, n, w, raw, printed, name))
    return max(hit, key=lambda h: h[:4]) if hit else None


BROKEN = {}                                                          # clips that cannot be read: a job was stopped while it wrote them, or still writes


def clip_length(f):
    """How many pictures a clip has; 0 if it cannot be read. Such a file is not there, whatever its name says."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f], capture_output=True, text=True)
    n = r.stdout.strip().strip(","); return int(n) if r.returncode == 0 and n.isdigit() else 0


def picture(shot, place, cam, state, uses, cams, light):
    """Where the picture comes from: a a finished clip, b a final still, c the best look at the same camera, d the nearest picture
    of the same place, e dark cloth."""
    s, c = slug(state or ""), P("out/clips")
    shared = [f"{place}_{cam}_{s}", f"{place}/{cam}_{s}", f"{cam}_{s}"] + ([f"{place}_{cam}", f"{place}/{cam}"] if uses[place, cam] == 1 or not s else [])
    for n in [shot] + shared:
        f = os.path.join(c, n + ".mp4")
        if os.path.exists(f):
            if clip_length(f): return dict(source="a", file=rel(f), own=n == shot)
            BROKEN[shot] = rel(f)
    if place == "real": return dict(source="e")
    pics = shelf(place)
    if place == "photo":
        h = next((q for n in dict(first=["first"], tune=["tune", "later"]).get(cam, [cam]) for q in pics if q[0] == n), None)
        if h: return dict(source="c", file=rel(h[5]), printed=rel(h[5]), width=h[3], flat=True)
    for source, final in (("b", True), ("c", False)):
        h = best(pics, cam, cams, s, final) if place != "photo" else None
        if h and final and not h[1] and h[6][len(cam) + 1:] in light.get((place, cam), ()):            # finished, but in another light than this shot's
            source = "c"
        if h:
            q = dict(source=source, file=rel(h[4]), printed=rel(h[5]) if h[5] else None, width=h[3])
            deep = depth.find(h[4], cam)
            if deep: q["depth"] = [deep[0], rel(deep[1])]
            if s and h[1] < 2: q["state_not_sure"] = True
            if source == "c" and final: q["other_light"] = h[6][len(cam) + 1:].replace("_", " ")
            return q
    near = NEAR.get(place, {})
    if near is None: return dict(source="e")
    for n in near.get(cam, "").split() + ["wide", "him", "title", None]:
        h = best(pics, n, cams) if n else max([(p[1], 0, p[2], p[3], p[4], p[5], p[0]) for p in pics], key=lambda h: h[:4]) if pics else None
        if h: return dict(source="d", file=rel(h[4] or h[5]), printed=rel(h[5]) if h[5] else None, width=h[3], of=h[6], flat=h[4] is None)
    return dict(source="e")


# ------------------------------------------------------------------------------------------------ the cut
def moves_on(plan):
    """Shots whose move goes on from the one before: {shot: shot before}."""
    ids = [q["id"] for q in plan]
    return {q["id"]: ids[i - 1] for i, q in enumerate(plan) if "goes on" in (q["move"] or "")}


def build(as_planned=False):
    plan, script = load(P("design/shotplan.json"))["shots"], load(P("script/script.json"))
    real = {k: v for k, v in (load(os.path.join(HERE, "real.json"), {}) or {}).items() if not k.startswith("_")}
    rows, gone = rows_now(script, takes_now(), real, as_planned)
    if not as_planned: rows = settle(rows, load(os.path.join(HERE, "keep.json")))
    for r in rows: r.update(t=r["t"] + BEFORE, said=r["said"] + BEFORE, end=r["end"] + BEFORE)       # everything moves together; keep.json's times are the ones without it
    for g in gone: g["t"] = round(g["t"] + BEFORE, 3)
    by = {}
    frame = lambda t: int(round(t * FPS + 1e-6))
    plan = [dict(q, **dict(zip(("place", "cam", "state"), INSTEAD[q["id"]]))) if q["id"] in INSTEAD else q for q in plan]
    for q in plan: by.setdefault(q["row"], []).append(q)
    lost = [r["id"] for r in rows if r["id"] not in by]
    if lost: raise SystemExit(f"cut.py: no shot in the plan for {', '.join(lost)}: run script/tools/shots.py")
    on, uses, cams, shots = moves_on(plan), {}, {}, []
    for q in plan:
        for w in [q] + ([dict(q["alt"], state="")] if q.get("alt") else []): uses.setdefault((w["place"], w["cam"]), set()).add(w["state"]); cams.setdefault(w["place"], set()).add(w["cam"])
    light = {k: {slug(x) for x in v if x} for k, v in uses.items()}; uses = {k: len(v) for k, v in uses.items()}
    table_marks = {c: {**({"wakes": v.get("wake", v.get("msg"))} if "wake" in v or "msg" in v else {}), **{f"lights up {i + 1}": x for i, x in enumerate(v.get("on", []))}} for c, v in load(P("gfx/table/times.json"), {}).items() if isinstance(v, dict)}
    for r in rows:
        mine, whole, at = by[r["id"]], sum(q["sec"] for q in by[r["id"]]), [r["t"]]
        for q in mine: at.append(at[-1] + (r["end"] - r["t"]) * q["sec"] / whole)
        at[-1] = r["end"]
        for i, q in enumerate(mine):
            if i and q["id"] in LANDS: m, late = LANDS[q["id"]]; at[i] = max(at[i - 1] + 1, min(r["said"] + late - MARKS[q["id"]][m], at[i + 1] - 1))
        for q, t, t1 in zip(mine, at, at[1:]):
            place, cam, state, alt = q["place"], q["cam"], q["state"], False
            if place == "real" and not (r.get("clip") and r["clip"].get("picture", True)) and q.get("alt"):
                place, cam, state, alt = q["alt"]["place"], q["alt"]["cam"], "", True
            s = dict(id=q["id"], row=r["id"], place=place, cam=cam, state=state, move=q["move"] or ("" if place == "real" else "push 2%"), start=frame(t), end=frame(t1))
            if alt: s["stands_for"] = q["cam"]
            s["picture"] = dict(source="real", clip=r["clip"]["file"], row=r["id"], offset=round(t - r["t"], 4)) if place == "real" and r.get("clip") else picture(q["id"], place, cam, state, uses, cams[place], light)
            m = {**table_marks.get({"2.22a": "owner_phone_days"}.get(q["id"], cam), {}), **MARKS.get(q["id"], {})} if place != "real" else {}
            if m: s["marks"] = m
            shots.append(s)
    shots[0]["start"] = 0
    keep = {} if as_planned else load(os.path.join(HERE, "keep.json")) or {}
    for before, s in zip(shots, shots[1:]):                           # the picture is there before its words, or waits for a pause
        n = keep.get("picture leads", {}).get(s["id"], 0) - keep.get("picture waits", {}).get(s["id"], 0)
        if n: before["end"] -= n; s["start"] -= n; assert before["end"] > before["start"] and s["end"] > s["start"], f"keep.json: {s['id']} cannot come {n} frames earlier"
    for s in shots: s.update(frames=s["end"] - s["start"], seconds=round((s["end"] - s["start"]) / FPS, 3))
    for s in shots:                                                   # a clip that the next one goes on from ends where that one begins: a shorter shot starts later in it
        late = keep.get("joined", {}).get(s["id"], [0])[0] - s["frames"]
        if late > 0 and s["picture"]["source"] == "a": s["picture"]["from"] = late
    # one move through several shots
    for i, s in enumerate(shots):
        before = on.get(s["id"])
        if before and i and shots[i - 1]["id"] == before:
            a = shots[i - 1]
            s["goes_on"] = "same camera" if (a["place"], a["cam"], a["state"]) == (s["place"], s["cam"], s["state"]) else "next camera"
        elif i and twice(shots[i - 1], s): s["goes_on"] = "same camera"
    for s in shots:
        a, b = s["start"] / FPS, s["end"] / FPS
        s["voice"] = [dict(row=r["id"], kind=r["kind"], at=round(r["t"] - a, 3), to=round(r["said"] - a, 3)) for r in rows if r["kind"] in "nqv" and r["t"] < b - NONE and r["said"] > a + NONE]
        c = [r["id"] for r in rows if r["kind"] == "v" and r.get("clip") and r["t"] < b - NONE and r["said"] > a + NONE]
        if c: s["captions"] = c
    cut = dict(film=script["title"], fps=FPS, frames=shots[-1]["end"], seconds=round(shots[-1]["end"] / FPS, 3), as_planned=as_planned, rows=[tidy(r) for r in rows],
               left_out=gone, silences=silences(rows), shots=shots)
    check(cut)
    return cut, script


def twice(a, b):
    """Two stand-ins (or a shot and a stand-in) that show the same picture one after the other: one move, or the picture would jump back at the cut."""
    return "real" not in (a["picture"]["source"], b["picture"]["source"]) and (a["place"], a["cam"]) == (b["place"], b["cam"]) and a["place"] != "photo" \
        and (a["state"] == b["state"] or not (a["state"] and b["state"])) and not a["move"].startswith("still")


def tidy(r):
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if v is not None and v is not False}


def silences(rows):
    """Where there is no music, and where there is nothing but the sound of the room. From the script's own pictures."""
    R, out = {r["id"]: r for r in rows}, []
    def add(i, a, b, kind, why):
        if i in R: r = R[i]; out.append({"from": round(r[a], 3), "to": round(r[b], 3), "kind": kind, "why": f"{i}: {why}"})
    out.append({"from": 0.0, "to": round(R["0.07"]["t"], 3), "kind": "no music", "why": "the music starts with the title"})
    add("2.08", "said", "end", "no music", "the metal door, and nothing said over it")
    add("2.18", "t", "end", "no music", "no words and no music")
    add("3.02", "said", "end", "no music", "the phone doesn't ring: two seconds of nothing")
    add("3.14", "t", "end", "no music", "no words and no music")
    add("4.03", "t", "end", "no music", "two words and a question")
    add("4.13", "said", "end", "room", "two seconds of silence")
    add("4.21", "said", "end", "room", "nothing is said for five seconds")
    add("4.23", "t", "end", "room", "only the sound of the room")
    for r in rows:
        if r["kind"] == "v" and r["id"] != "4.03": add(r["id"], "t", "said", "no music", "a real voice")
    return sorted(out, key=lambda s: s["from"])


def check(cut):
    t = 0
    for s in cut["shots"]:
        assert s["start"] == t and s["frames"] > 0, f"{s['id']}: a hole or an empty shot at frame {t}"
        t = s["end"]
    assert len({s["id"] for s in cut["shots"]}) == len(cut["shots"]), "a shot is there twice"


# ------------------------------------------------------------------------------------------------ what it writes
def write(f, d, rows_on_a_line=()):
    """JSON that a person can read and a diff can follow: one row or shot on a line."""
    os.makedirs(os.path.dirname(f), exist_ok=True)
    body = []
    for k, v in d.items():
        if k in rows_on_a_line: body.append(f" {json.dumps(k)}: [\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in v) + "\n ]")
        else: body.append(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}")
    s = "{\n" + ",\n".join(body) + "\n}\n"
    if not os.path.exists(f) or open(f, encoding="utf8").read() != s:
        with open(f + ".tmp", "w", encoding="utf8") as o: o.write(s)
        os.replace(f + ".tmp", f)


def for_the_music(cut, script, f):
    """audio/score/timing.json's own form, made by its own tool, with this cut's times."""
    sys.path.insert(0, P("audio/score")); sys.dont_write_bytecode = True
    import timing
    at = {r["id"]: [r["t"], r["said"]] for r in cut["rows"]}
    for g in cut["left_out"]: at[g["id"]] = [g["t"], g["t"]]
    now = {r["id"]: r for r in cut["rows"]}
    s = dict(script, rows=[dict(r, kind=now[r["id"]]["kind"] if r["id"] in now else r["kind"], after=(now[r["id"]]["end"] - now[r["id"]]["said"]) if r["id"] in now else 0.0) for r in script["rows"]])
    t = timing.build(s, at)
    t["length"] = cut["seconds"]
    write(f, t)


def stamp(t, comma=","):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{comma}{ms:03d}"


def halves(words, most=42):
    """Two lines of a caption, broken near the middle."""
    s = " ".join(words)
    if len(s) <= most: return s
    k = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(s) / 2) - (6 if words[i - 1][-1] in ",.;:?!" else 0))
    return " ".join(words[:k]) + "\n" + " ".join(words[k:])


def pieces(say, most=84, good=52):
    """A line in pieces that fit two lines of a caption: broken where the sense breaks, none of them a mere tail."""
    words = say.split()
    n, best = len(words), [(0.0, 0)] + [(1e9, 0)] * len(say.split())
    for j in range(1, n + 1):
        for i in range(j):
            k = len(" ".join(words[i:j]))
            if k > most and j - i > 1: continue
            end = words[j - 1].rstrip("”’\"'")[-1:]
            at = 0 if j == n or end in ".?!…" else 5 if end in ",;:" else 14 if words[j].lower() in ("and", "but", "that", "who", "which", "when", "while", "to", "for", "with", "in", "on", "of", "over", "because") else 30
            c = best[i][0] + 6 + at + abs(k - good) / 7 + (22 if k < 18 and n > 4 else 0)
            if c < best[j][0]: best[j] = (c, i)
    out, j = [], n
    while j: i = best[j][1]; out.insert(0, words[i:j]); j = i
    return out


def captions(cut, f):
    """Every spoken word, for YouTube. The narrator's pieces get their share of the line by their letters; a real recording's own word
    times are used: from real.json, or as the captions on the picture found them (gfx/voice_words.json)."""
    n, out, heard = 0, [], load(P("gfx/voice_words.json"), {})
    for r in cut["rows"]:
        if r["kind"] not in "nqv" or not r["say"]: continue
        say = r["say"]
        words = (r.get("clip") or {}).get("words") or (heard.get(r["id"]) or {}).get("words") if r.get("clip") else None
        cut_ = pieces(" ".join(w for w, _ in words) if words else say)
        size = [sum(len(re.sub(r"\W", "", w)) + 1.5 + 3 * (w[-1] in ".?!,;:") for w in p) for p in cut_]
        t, k = r["t"], 0
        for i, p in enumerate(cut_):
            if words: a = r["t"] + words[k][1]; k += len(p); b = r["t"] + words[k][1] if k < len(words) else r["said"]
            else: a, b = t, t + (r["said"] - r["t"]) * size[i] / sum(size)
            t, n = b, n + 1
            last = i == len(cut_) - 1
            b = min(b + .35, r["end"] - .04) if last and r["end"] - .04 > b else b
            out.append(f"{n}\n{stamp(a)} --> {stamp(max(b, a + .5))}\n{halves(p)}\n")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf8").write("\n".join(out))


SAYS = dict(a="finished clip", b="final still", c="an earlier look at the same camera", d="another picture of the same place", e="plain dark cloth")


def missing(cut, f):
    """What is missing or standing in, in words, for the lead. Never on the picture."""
    S, L = cut["shots"], []
    L.append(f"{cut['film']}: {stamp(cut['seconds'], '.')[3:-1]}, {len(S)} shots, {cut['frames']} frames" + (" (as planned: every recording counted as there)" if cut["as_planned"] else ""))
    L.append("")
    count = {k: sum(s["picture"]["source"] == k for s in S) for k in ("real", "a", "b", "c", "d", "e")}
    L.append("PICTURES  " + ", ".join(f"{n} {SAYS.get(k, 'real footage')}" for k, n in count.items() if n))
    for s in S:
        p, name = s["picture"], f"{s['place']} / {s['cam']}" + (f" / {s['state']}" if s["state"] else "")
        note = []
        if p["source"] in ("c", "d", "e"): note.append((SAYS[p["source"]] if not p.get("other_light") else f"the same camera in another light ({p['other_light']})") + (f": {p['file']}" if p.get("file") else ""))
        if s.get("stands_for"): note.append(f"stands for the footage '{s['stands_for']}'")
        if p["source"] == "b" and not p.get("depth") and not re.match("still|$", s["move"]): note.append("no depth beside it: a flat move")
        if p.get("state_not_sure") and p["source"] == "b": note.append("the file's name does not say which state it is")
        if p["source"] in "bcd" and p.get("width", 1920) < 1600: note.append(f"only {p['width']} pixels wide")
        if note: L.append(f"  {s['id']:7s} {name:44s} {'; '.join(note)}")
    halves_ = [(a, b) for a, b in zip(S, S[1:]) if b.get("goes_on") == "same camera" and (a["picture"]["source"] == "a") != (b["picture"]["source"] == "a")]
    if halves_: L += ["", "ONE MOVE, TWO SOURCES  look at the cut: one half is a finished clip, the other is moved here"] + [f"  {a['id']} > {b['id']}" for a, b in halves_]
    now, skip = {s["id"]: s["frames"] for s in S}, {s["id"]: s["picture"].get("from", 0) for s in S}
    torn = [f"  {i} has {now[i]} frames, {after} was filmed to go on after {n}: film it again" for i, (n, after) in (load(os.path.join(HERE, "keep.json")) or {}).get("joined", {}).items() if i in now and now[i] + skip[i] != n]
    if torn and not cut["as_planned"]:
        L += ["", "ONE MOVE, NO LONGER JOINED"] + torn
        print("\n".join(["a clip no longer goes on from the one before it:"] + torn), file=sys.stderr)
    if BROKEN: L += ["", "CLIPS THAT CANNOT BE READ  counted as missing: a job was stopped while it wrote them, or is still writing"] + [f"  {i:7s} {x}" for i, x in BROKEN.items()]
    R, L = cut["rows"], L + ["", "VOICES"]
    def those(say, ids):
        if ids: L.extend(textwrap.wrap(f"{say} ({len(ids)}): " + "  ".join(ids), 150, initial_indent="  ", subsequent_indent="      "))
    mine = [r for r in R if r["kind"] in "nq" and r["voice"] != "take"]
    those("the narrator, not recorded", [r["id"] for r in mine if not r.get("stale")])
    those("the narrator, recorded in older words, silent here", [r["id"] for r in mine if r.get("stale")])
    those("the narrator speaks here because a recording has not come", [r["id"] for r in R if r.get("instead") and r["id"] != "4.16"])
    those("a real recording, not here: silent", [r["id"] for r in R if r["kind"] == "v" and r["voice"] != "real"])
    those("left out, because the recording is not here", [g["id"] for g in cut["left_out"]])
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf8").write("\n".join(L) + "\n")
    return count


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--as-planned", action="store_true")
    a.add_argument("--quiet", action="store_true")
    a = a.parse_args()
    cut, script = build(a.as_planned)
    x = "_planned" if a.as_planned else ""
    write(P("out/edit/cut_planned.json") if x else os.path.join(HERE, "cut.json"), cut, ("rows", "left_out", "silences", "shots"))
    now = {r["id"]: r for r in cut["rows"]}
    write(P(f"out/edit/script_now{x}.json"), dict(title=script["title"], note="made by edit/cut.py: the script as this cut needs it", rows=[dict(r, kind=now[r["id"]]["kind"], say=now[r["id"]]["say"]) for r in script["rows"] if r["id"] in now]), ("rows",))
    for_the_music(cut, script, P(f"out/edit/timing{x}.json"))
    captions(cut, P(f"out/film/captions{x}.srt"))
    count = missing(cut, P(f"out/film/missing{x}.txt"))
    if not a.quiet: print(f"{'cut_planned' if x else 'cut'}.json: {stamp(cut['seconds'], '.')[3:-1]}, {len(cut['shots'])} shots, {cut['frames']} frames; pictures {count}; left out: {', '.join(g['id'] for g in cut['left_out']) or 'nothing'}")


if __name__ == "__main__":
    main()
