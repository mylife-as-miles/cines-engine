#!/usr/bin/env python3
"""Animatic v3.7, from design/edit/cut_v3_6.json. Writes design/edit/cut_v3_7.json.

On the author's answers to the third fresh review of v3.6 (30 Nov 2026):
1. Tim's 2024 words, read by the narrator: each passage opens with a spoken lead voiced as its own sentence, then half
   a second, then his words exactly (audio/vo/scratch_v3/t24c, audio/vo/tools/vo_t24.py `read_gap`). Read in one
   breath, "He told the commission, it all started when my sister..." sounded like the narrator was Tim. Three new
   leads where his first person resumes after a break: "He went on:", "He told them about her letter:", "He asked
   them:". His read words are set in quotation marks on screen (tools/assemble.py card_plan, `q`).
2. A shorter cold open: about 36 s before the title instead of 62, 13 shots instead of 34 (the scale, the check-in,
   her photograph, called aside at the gate, the room and the tag, one YES, the cell, the 3D Tim and the match cut to
   the real man). The second yes, the purses, the linings, the meth and the death sentence wait for their chapters;
   chapter 4's room, her face at the suitcase and the seated call are no longer shown twice.
3. (to come) public records in place of repeats from 5:40 to 11:00.
Nine chapters kept.
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cut = json.load(open(ROOT / "design/edit/cut_v3_6.json"))
cut["paths"] = {"edl_json": "design/edit/EDL_v3_7.json", "edl_md": "design/edit/EDL_v3_7.md",
                "film": "out/film/animatic_v3_7.mp4", "srt": "out/film/animatic_v3_7.srt", "shots": "out/film/shots_v3_7",
                "sheets": "out/film/sheets_v3_7", "lines": "audio/vo/scratch_v3/lines.json", "mix": "out/audio/mix_v3_7.wav"}
cut["note_v3_7"] = __doc__
chs = {ch["n"]: ch for ch in cut["chapters"]}


def voices():
    return {v["id"]: v for ch in cut["chapters"] for v in ch["voice"]}


def shots():
    return {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}


# --- 1. the reads: a lead, a pause, his words; quotation marks on screen
reads = json.load(open(ROOT / "audio/vo/scratch_v3/t24c/reads.json"))
V = voices()
for vid, r in reads.items():
    v = V[vid]
    assert "t24" in v and r["say"] == v["say"], vid
    step = (r["duration"] + 0.05 - v["dur"]) * 24
    v.update(read_lead=r["lead"], read_gap=r["gap"], read=f"audio/vo/scratch_v3/t24c/{vid.replace('.', '_')}.wav",
             read_dur=r["duration"], dur_read=round(v["dur"] + math.ceil(step) / 24, 6), words_t=r["words"])
for vid, q in (("03.T2", "open"), ("04.T1", "close"), ("06.T1", "open"), ("06.T2", "close"), ("07.T1", "open"),
               ("07.T2", "close")):                      # one sentence or one breath run across two lines
    V[vid].setdefault("card", {})["q"] = q

# --- 2. the cold open
c0 = chs["00"]
gone_lines = {"00.T2", "00.06", "00.07", "00.08", "00.09", "00.10", "00.h2", "00.11"}
c0["voice"] = [v for v in c0["voice"] if v["id"] not in gone_lines]
keep = ["00-01", "00-02", "00-03", "00-05", "00-07", "00-09", "00-11", "00-11b", "00-13", "00-26", "00-28", "00-29",
        "00-30"]
S0 = {s["id"]: s for s in c0["shots"]}
c0["shots"] = [S0[k] for k in keep]
S0["00-07"]["sfx"] = S0["00-07"].get("sfx", []) + S0["00-08"]["sfx"]      # the tannoy that calls her
S0["00-07"]["row"] = "'Waiting to board, she's called aside.' (the gate window; the seated call is chapter 4's)"
S0["00-11b"]["row"] = "the tag: 'if the luggage belonged to her' (her face at the suitcase is chapter 3's and 4's)"
S0["00-26"]["at"] = "00.12"
cut["sound"]["score"] = [q for q in cut["sound"]["score"] if q["id"] not in ("SC00c", "SC00c_drone")]

# --- anchors that still point at removed lines (shots, effects, type, cues)
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in ("text", "say", "who", "note", "row", "was", "about", "why", "read_lead"):
                yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)
    elif isinstance(o, str):
        yield o
bad = [x for x in walk({"c": cut["chapters"], "s": cut["sound"]})
       if any(re.match(re.escape(g) + r"(?![0-9A-Za-z])", x) for g in gone_lines)]
if bad:
    raise SystemExit(f"anchors on removed lines: {bad[:8]}")
ids = {s["id"] for ch in cut["chapters"] for s in ch["shots"]}
dangling = [s["id"] for ch in cut["chapters"] for s in ch["shots"] if s.get("continue") and s["continue"] not in ids]
if dangling:
    raise SystemExit(f"match cuts continuing removed shots: {dangling}")

(ROOT / "design/edit/cut_v3_7.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("cut_v3_7.json:", sum(len(c["shots"]) for c in cut["chapters"]), "shots;", len(reads), "reads with a lead and a pause")
