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
3. Public records in place of repeats, only where the narration says what they show: the commission's page for the
   2024 hearing (Tim's line lit) for the void's empty pool at 5:34, H.R. 5491's short title for the window at 10:31.
4. Three narrated beats for the records no line introduced: the chairs' letter to two presidents (ch. 8, after the
   bill), Rep. Smith on the House floor in May 2026, the reporter's question in the Oval Office on 31 Aug 2026.
5. The fourth fresh review: the letter shown as the 2024 transcript of Tim reading it; the Oval Office exchange lit line by
   line; the prize email one line; spoken caption words brighter; B6's levitating lift replaced by the plate's grip;
   two repeats dropped; card 01 held 6 s; the score up between lines and deeper under the voices.
6. The bed: cues that outlast their take loop; chapter 5 scored (G7's tail, G8's opening); the drone under the letter
   and plea, after Gene's death, and under the closing testimony. The silences after his death and under 'She keeps
   asking me the same question' stay.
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

# --- 3. public records in place of repeats (gfx/records: U.S. federal records' own words, typeset; the records found and
# checked on 30 Nov 2026 are in archive/media/records). Only where the narration already says what the record shows.
cut["pieces"]["rec_hearing2024"] = {"file": None, "len": 8.0, "gen": {"tool": "doc", "shot": "design/edit/shots/rec_hearing2024.json"},
                                    "about": "the CECC's page for the 18 Sep 2024 hearing, Tim's line in its witness list lit"}
cut["pieces"]["rec_bill_title"] = {"file": None, "len": 7.0, "gen": {"tool": "doc", "shot": "design/edit/shots/rec_bill_title.json"},
                                   "about": "H.R. 5491 as introduced (18 Sep 2025), its short title lit"}
S = shots()
for ch in cut["chapters"]:
    for i, s in enumerate(ch["shots"]):
        if s["id"] == "05-04":                # was R-3-05-04, the void's empty pool (the plate of the same pool follows at 05-06)
            ch["shots"][i] = {"id": "05-04", "at": s["at"], "piece": "rec_hearing2024",
                              "row": "'In 2024, Tim told the commission': the commission's hearing page, his line lit"}
        if s["id"] == "08-11":                # was tim_desk/window
            ch["shots"][i] = {"id": "08-11", "at": s["at"], "piece": "rec_bill_title",
                              "row": "'named for her and for Nelson Wells Junior': H.R. 5491's short title lit"}

# --- 4. three narrated beats for the records that no line introduced (the author's choice, 30 Nov 2026): the chairs'
# letter to two presidents, Smith on the House floor, the reporter's question in the Oval Office. Each line voiced by
# the narrator (audio/vo/scratch_v3/08_10..12, chapter 8's 0.8 speed), each record typeset from its verified words.
for n, z in (("rec_letter2024", 8.0), ("rec_crec2026", 8.0), ("rec_dcpd2026", 11.0)):
    cut["pieces"][n] = {"file": None, "len": z, "gen": {"tool": "doc", "shot": f"design/edit/shots/{n}.json"},
                        "about": json.load(open(ROOT / f"design/edit/shots/{n}.json"))["about"]}
c8 = chs["08"]
def after(lst, key, *new):
    k = next(i for i, x in enumerate(lst) if x["id"] == key) + 1
    lst[k:k] = list(new)
after(c8["voice"], "08.09", {"id": "08.10", "text": "Lawmakers wrote to two presidents, asking them to bring her home."},
      {"id": "08.h3", "hold": 1.5, "note": "the letter's last line read"})
after(c8["voice"], "08.R3", {"id": "08.11", "text": "In May, on the House floor, Congressman Chris Smith named her."},
      {"id": "08.h4", "hold": 1.5, "note": "the Record's line read"})
after(c8["voice"], "08.R2", {"id": "08.12", "text": "On August 31st, in the Oval Office, a reporter asked the President about her by name."},
      {"id": "08.h5", "hold": 3.0, "note": "the exchange read, to the President's answer"})
after(c8["shots"], "08-11", {"id": "08-11b", "at": "08.10", "piece": "rec_letter2024",
                             "row": "the CECC chairs' letter to President Biden, 3 Oct 2024: 'They have suffered enough and it is time they come home.'"})
after(c8["shots"], "08-16c", {"id": "08-16d", "at": "08.11", "piece": "rec_crec2026",
                              "row": "the Congressional Record, 12 May 2026, H3372: Smith names her on the House floor"})
after(c8["shots"], "08-18", {"id": "08-18b", "at": "08.12", "piece": "rec_dcpd2026",
                             "row": "the White House transcript, 31 Aug 2026: the reporter's question naming her, the President's answer"})

# --- 5. the fourth fresh review (of v3.7's first build, 6.5/10)
# the letter: the 2024 hearing's transcript, where Tim reads her words out (GPO; archive/text/S5 lines 698-726), in place
# of the blank sheet and the spotlight's blank card; never a hand imitating hers
for n in ("rec_s5_letter_a", "rec_s5_letter_b"):
    cut["pieces"][n] = {"file": None, "len": 9.5, "gen": {"tool": "doc", "shot": f"design/edit/shots/{n}.json"},
                        "about": json.load(open(ROOT / f"design/edit/shots/{n}.json"))["about"]}
for ch in cut["chapters"]:
    for i, s in enumerate(ch["shots"]):
        if s["id"] == "07-13b":
            ch["shots"][i] = {"id": "07-13b", "at": s["at"], "piece": "rec_s5_letter_a",
                              "row": "'He told them about her letter': the transcript, his words lit as he says them"}
        if s["id"] == "07-14":
            ch["shots"][i] = {"id": "07-14", "at": s["at"], "piece": "rec_s5_letter_b",
                              "row": "the letter's own words in the transcript, closer, lit as they are read"}
        if s["id"] == "04-08":                # B6's tote leaves the table and hangs, its shadow detached: the plate's grip
            ch["shots"][i] = {"id": "04-08", "at": s["at"], "plate": "inspection_room/handbags_touch", "c": [0.545, 0.47],
                              "move": "drift", "speed": 2.5, "pace": "fast", "parallax": False,
                              "row": "the officer's hand on the tote's handles, his arm in from the edge (was R-B6's levitating lift)"}
# repeats: the visiting room's wide twice in nine seconds, her bowed head three times in a minute
S = shots()
S["07-03"]["at"] = S["07-02"]["at"]
drop_ids = {"07-02", "06-05b"}
for ch in cut["chapters"]:
    ch["shots"] = [s for s in ch["shots"] if s["id"] not in drop_ids]
# card 01 held as long as the others
for v in chs["01"]["voice"]:
    if v["id"] == "01.h00":
        v["hold"] = 6.0
# the score: a little up between lines, as low as before under the voices, slow moves (the author's rule for music
# under talk); the cards' lift lowered by the same 4.5 dB so they stay where they were
cut["sound"]["v35"].update(score_gain_db=8.5, duck_db=16.5, duck_down_s=0.8, card_boost_db=8.5)   # +8.5 between lines
# (the author's rule for music under talk: about 17 dB under its full level between lines, 25 dB under a voice)

# --- 6. the bed (the fourth review: the mix fell to near silence between lines, 10th-percentile momentary -34.7 LUFS
# against fern's -24.8 and -28.3). Cues that outlast their take go round again (mix_v3 score_loop); the stretches that
# had no cue get one, low: chapter 5 on G7's tail and G8's opening (which leads into chapter 6's G8), the film's drone
# under the letter and the plea, after Gene's death, and under the closing testimony. Two silences stay: the three
# seconds after "Gene Hunt died" and "She keeps asking me the same question".
D = "audio/sfx/sd_void_drone.flac"
cut["sound"]["v35"]["score_loop"] = True
for q in cut["sound"]["score"]:
    if q["id"] == "SC04b":
        q.update(to="05.h2$", fade_out=3.5)      # through the two holds, crossfading into SC05
    if q["id"] == "SC09b_drone":
        q.update(at="09.R1", fade_in=3.0)
cut["sound"]["score"] += [
    {"id": "SC05", "take": "G8", "from": 0.0, "at": "05.h1", "to": "05.h4$", "lufs": -38, "fade_in": 4.0, "fade_out": 2.5,
     "why": "the detention and its allegation: G8's opening, low and cold; chapter 6 carries on in the same take"},
    {"id": "SC07b_drone", "file": D, "at": "07.T4", "to": "07.h3$", "lufs": -40, "fade_in": 3.0, "fade_out": 3.0,
     "why": "under the letter and the plea: no melody under his words, but no hole"},
    {"id": "SC08b_drone", "file": D, "at": "08.07", "to": "08.08", "lufs": -40, "fade_in": 3.0, "fade_out": 3.0,
     "why": "after the silence for Gene: Tim's words, the Reuters promise, the House floor"},
    {"id": "SC09d_drone", "file": D, "from": 4.0, "at": "09.10", "to": "09.h3c$", "lufs": -40, "fade_in": 3.0,
     "fade_out": 2.0, "why": "under the closing testimony, into the last WHEN?"},
]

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
