#!/usr/bin/env python3
"""Where everything falls. The edit's own cut is the truth (from_cut below; ../tools/parts.py works from it). This file also
makes the times from the script alone, for the music without an edit:

    python3 audio/score/timing.py [script/script.json] [--lines out/edit/lines.json] [--check]
        script/script.json (seconds of every line) and design/shotplan.json -> audio/score/timing.json

What score.py needs, in seconds of the finished film:
  length   how long the film is
  lines    every line of the script: [kind, start, end of the words, end of the pause after them]
           kinds: n narrator, q written words the narrator reads, v a real recording, t the title, b no words
  shots    every shot: [start, end, place, light], from design/shotplan.json, moved along with its line; the room tone and the
           effects hang on these
  at       the turns of the music, by name. Made from the lines with the table WHERE below; a number that the edit puts
           here by hand is kept if its name is also listed under "fixed"
--lines takes real times instead of planned ones: {"1.01": [start, end of the words]} in seconds (the narrator's takes as they
lie in the edit); lines that are missing there keep their planned length and move along.
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "audio/score/timing.json")
PAUSE = 0.45                                                              # after a line that names no pause of its own (script/tools/clock.py)
# the turns of the music: name -> (line, which moment of it); "start", "said" (end of the words), "end" (end of the pause), +/- seconds
WHERE = {
    "title": ("0.07", "start", 0), "maria": ("1.01", "start", 0), "romania": ("1.05", "start", 0), "saturday": ("1.06", "start", 0),
    "waiting_for_her": ("1.07", "start", 0), "student": ("2.00", "start", 0), "decision": ("2.06", "start", 0), "door": ("2.08", "said", 0),
    "booked": ("2.12", "start", 0), "contact": ("2.14", "start", 0), "she_arrived": ("2.17", "start", 0), "no_words_1": ("2.18", "start", 0),
    "never_found": ("2.19", "start", 0), "call_999": ("2.21", "start", 0), "owner": ("2.22", "start", 0), "bodycam": ("2.24", "start", 0),
    "hospital": ("2.27", "start", 0), "never_saw": ("2.29", "start", 0), "same_night": ("3.00", "start", 0), "no_ring": ("3.02", "said", 0),
    "he_tries": ("3.03", "start", 0), "detective": ("3.08", "start", 0), "three_calls": ("3.08b", "start", 0), "guest": ("3.09", "start", 0),
    "third_call": ("3.12", "start", 0), "find_her": ("3.13", "start", 0), "no_words_2": ("3.14", "start", 0), "her_car": ("3.15", "start", 0),
    "her_name": ("3.16", "start", 0), "books_again": ("3.17", "start", 0), "arrest": ("3.19", "start", 0), "his_name": ("3.20", "start", 0),
    "other_people": ("3.23", "start", 0), "pages": ("4.00", "start", 0), "flowers": ("4.04", "start", 0), "first_story": ("4.05", "start", 0),
    "untrue": ("4.06", "start", 0), "pleads": ("4.07", "start", 0), "doctors": ("4.08", "start", 0), "sentence": ("4.10", "start", 0),
    "screen_on": ("4.02", "start", 0), "interview": ("4.03", "start", 0), "nothing": ("4.12", "start", -0.5), "gold": ("4.12", "start", 0),
    "gold_ends": ("4.13", "said", 0), "headlines": ("4.14", "start", 0), "page_six": ("4.19", "start", 0), "father": ("4.20", "start", 0), "empty_chair": ("4.21", "said", 0), "photograph": ("4.17", "start", 0),
    "last_room": ("4.23", "start", 0),
}

# A real recording has nothing under it. If it has not come, the narrator reads it, and then the music goes on: this turn
# moves to another line. turn: (the recordings, the line, which moment of it)
READ = {"booked": (("2.11",), "2.11", "start"), "bodycam": (("2.24", "2.25"), "2.27", "start"), "detective": (("3.08",), "3.08b", "start"),
        "page_six": (("4.19",), "4.21", "start")}


def turns(lines):
    """The turns of the music, by name, from {line: [kind, start, end of the words, end of the pause]}."""
    at, k = {}, {"start": 1, "said": 2, "end": 3}
    for name, (i, which, plus) in WHERE.items():
        if i not in lines:
            raise SystemExit(f"timing.py: the script has no line {i} any more (needed for '{name}'): change WHERE")
        at[name] = round(lines[i][k[which]] + plus, 3)
    for name, (real, i, which) in READ.items():
        if all(lines[r][0] != "v" for r in real if r in lines):
            at[name] = round(lines[i][k[which]], 3)
    return at


def from_cut(cut):
    """The same from the edit's own file (edit/cut.json): its rows, its shots, its length."""
    lines = {r["id"]: [r["kind"], r["t"], r["said"], r["end"]] for r in cut["rows"]}
    for g in cut.get("left_out", []):
        lines[g["id"]] = ["-", g["t"], g["t"], g["t"]]
    fps = cut["fps"]
    return dict(film=cut["film"], length=cut["frames"] / fps, lines=lines, at=turns(lines), fixed=[],
                shots={s["id"]: [s["start"] / fps, s["end"] / fps, s["place"], s.get("state", "")] for s in cut["shots"]})


def shots(plan, lines):
    """Each shot keeps its share of its line, whatever the line's real length is."""
    out, by = {}, {}
    for s in plan["shots"]:
        by.setdefault(s["row"], []).append(s)
    for row, ss in by.items():
        if row in lines:
            _, a, _, b = lines[row]
            t0, n = ss[0]["t"], sum(s["sec"] for s in ss)
            t = a
            for s in ss:
                e = b if s is ss[-1] else a + (s["t"] + s["sec"] - t0) * (b - a) / n
                out[s["id"]] = [round(t, 3), round(e, 3), s["place"], s.get("state", "")]
                t = e
    return out


def build(script, real=None):
    real = real or {}
    lines, t = {}, 0.0
    for r in script["rows"]:
        after = r.get("after", PAUSE if r["kind"] in "nq" else 0.0)
        start = real.get(r["id"], [t])[0]
        said = real[r["id"]][1] if r["id"] in real and len(real[r["id"]]) > 1 else start + r["sec"] - after
        lines[r["id"]] = [r["kind"], round(start, 3), round(said, 3), round(said + after, 3)]
        t = said + after
    return dict(film=script["title"], length=round(t, 3), lines=lines, at=turns(lines), fixed=[])


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("script", nargs="?", default=os.path.join(ROOT, "script/script.json"))
    a.add_argument("--lines")
    a.add_argument("--check", action="store_true", help="say what would change, write nothing")
    a = a.parse_args()
    new = build(json.load(open(a.script, encoding="utf8")), json.load(open(a.lines)) if a.lines else None)
    old = json.load(open(OUT)) if os.path.exists(OUT) else {"at": {}, "fixed": []}
    for k in old.get("fixed", []):
        new["at"][k] = old["at"][k]
    new["fixed"] = old.get("fixed", [])
    plan = os.path.join(ROOT, "design/shotplan.json")
    new["shots"] = shots(json.load(open(plan, encoding="utf8")), new["lines"]) if os.path.exists(plan) else {}
    late = [k for k, v in new["at"].items() if abs(v - old["at"].get(k, -99)) > 0.02]
    print(f"{new['length']:.1f} s, {len(new['lines'])} lines, {len(new['shots'])} shots, {len(new['at'])} turns; moved since last time: {', '.join(late) or 'none'}")
    if not a.check:
        with open(OUT, "w", encoding="utf8") as f:
            f.write('{\n "film": %s,\n "length": %s,\n "lines": {\n%s\n },\n "shots": {\n%s\n },\n "at": {\n%s\n },\n "fixed": %s\n}\n' % (
                json.dumps(new["film"], ensure_ascii=False), new["length"],
                ",\n".join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in new["lines"].items()),
                ",\n".join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in new["shots"].items()),
                ",\n".join(f'  {json.dumps(k)}: {v}' for k, v in new["at"].items()), json.dumps(new["fixed"])))
