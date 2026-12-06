#!/usr/bin/env python3
"""Animatic v3.8, from design/edit/cut_v3_7.json. Writes design/edit/cut_v3_8.json.

The cold open after the CCN check of 6 December 2026 (Paddy Galloway's filter; handbook claude-youtube.md section 9),
built at the author's word ("Build the v3.8 open"):
1. The method back in the open. After YES, two of the author's own script lines that v3.7 had moved out: "Methamphetamine,
   authorities say." over the lining seam (evidence_table/seam, the drugs sewn into the lining) and "Her family says she
   had no idea." over Dawn alone in the void (void_stage/dawn). A new viewer now knows why "yes" mattered before "Today,
   she is serving life", and the second question (how did they get her?) is open, with her innocence attributed.
2. The silent seam after the open: the title held 4.0 s instead of 6.5 (its lockup completes at 2.45 s) and chapter 01's
   card 3.5 s instead of 6.0 (its letters leave on their own before the cut). About 14 s without a voice becomes about
   9 s, including the designed 1.5 s pause after "She keeps asking me the same question".
3. Not done, on purpose: moving "Then an email told her she'd won" ahead of the family backstory. Tim's own words open
   chapter 01 ("It all started when my sister was tricked into believing she won...") about 9 s after the title, so the
   prize is already the first thing the chapter says, and moving the narrator's line would leave "His written
   statement calls the prize cash" without the prize it refers to.
The film's title card stays THE PRIZE THAT BECAME A PRISON; the YouTube title is "One Word at the Airport. Now She's
Serving Life" (thumbs/README.md).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cut = json.load(open(ROOT / "design/edit/cut_v3_7.json"))
v6 = json.load(open(ROOT / "design/edit/cut_v3_6.json"))
cut["paths"] = {"edl_json": "design/edit/EDL_v3_8.json", "edl_md": "design/edit/EDL_v3_8.md",
                "film": "out/film/animatic_v3_8.mp4", "srt": "out/film/animatic_v3_8.srt", "shots": "out/film/shots_v3_8",
                "sheets": "out/film/sheets_v3_8", "lines": "audio/vo/scratch_v3/lines.json", "mix": "out/audio/mix_v3_8.wav"}
cut["note_v3_8"] = __doc__
chs = {ch["n"]: ch for ch in cut["chapters"]}
V6 = {v["id"]: v for ch in v6["chapters"] for v in ch["voice"]}
S6 = {s["id"]: s for ch in v6["chapters"] for s in ch["shots"]}

# 1. the two lines after YES (and its 0.8 s hold), before "Today, she is serving life."
c0 = chs["00"]
ids = [v["id"] for v in c0["voice"]]
i = ids.index("00.h1") + 1
c0["voice"][i:i] = [dict(V6["00.06"]), dict(V6["00.07"])]
seam = dict(S6["00-18"]); seam.update(at="00.06", row="'Methamphetamine, authorities say.': the lining's seam, where the drugs were sewn in")
seam.pop("card", None)
alone = dict(S6["00-19"]); alone.update(row="'Her family says she had no idea.': Dawn alone in the void")
sids = [s["id"] for s in c0["shots"]]
j = sids.index("00-26")
c0["shots"][j:j] = [seam, alone]

# 2. the silent seam: title 4.0 s, chapter 01's card 3.5 s
for v in c0["voice"]:
    if v["id"] == "00.h5":
        v["hold"] = 4.0
# 3. the two new lines add 4.739 s (113.74 frames), so every later cut point would round to a different frame and 120
# cached shots would re-render for a one-frame change. 11 ms more on YES's hold makes the shift a whole 114 frames
# (and -6 frames from chapter 01 on), so the rest of the film is frame-identical to v3.7 and reuses its shots.
for v in c0["voice"]:
    if v["id"] == "00.h1":
        v["hold"] = round(v["hold"] + 0.011, 3)
for v in chs["01"]["voice"]:
    if v["id"] == "01.h00":
        v["hold"] = 3.5
for s in c0["shots"]:
    if s["id"] == "00-30":
        s["row"] = "the title, 4.0 s (complete at 2.45 s), the music under it"

# 4. The fresh review of this open (6 December 2026), the edit faults only; nothing here moves a voice or the timeline.
shots = {s["id"]: s for s in c0["shots"]}
# a. OVERWEIGHT under "overweight": the cut to the same plate's blank display (00-02) came just as the word was said, a
#    jump between two near-identical angles. The display piece now runs to "There's a small fee", and the place-and-year
#    super moves onto the check-in desk with it.
shots["00-03"]["type"] = shots["00-02"]["type"]
c0["shots"].remove(shots["00-02"])
# b. YES on the word: the narrator's "yes" begins at 19.27 s (its level rises out of the comma's pause); the card came
#    0.3 s early, while "responded" was still being said.
shots["00-13"]["at"] = "00.T1+3.74"
# c. His voice in his own mouth: "She keeps asking me the same question" (NTD's replay, IN-23 199.0-202.3) played over the
#    commission feed frozen at his previous line, so his lips were still while he spoke (the rule of v3.6: his face only
#    where his own voice plays). NTD's camera shows him saying it; the freeze on his full stop moves onto that frame.
#    The crop is chapter 09's (09-08 follows on from 202.3 s in the same take), clear of NTD's bug.
j = c0["shots"].index(shots["00-29"]) + 1
c0["shots"].insert(j, {"id": "00-29n", "at": "00.14", "clip": "IN-23", "sync": "00.14", "crop": [220, 0, 1220],
                       "crop1": [260, 12, 1140], "freeze": "00.14$+0.22", "card": {"maxw": 520},
                       "row": "his own voice in sync (NTD's camera), frozen on his full stop"})
# (the quote that dropped "had won a" at 0:54 was the card builder's, film-wide: tools/assemble.py card_layout)
# d. With "had won a" back, Tim's 2024 quote stands on one page of six lines, and its top line ran into SEPTEMBER 18,
#    2024 (top centre, baseline y 216) from 0:54. Anchored at y 930 its top stays about 45 px under the date's baseline.
for s in chs["01"]["shots"]:
    if s["id"] == "01-01":
        s["card"]["ya"] = 930
# e. Chapter 01's card came in 6.5 LU over the title before it (momentary -8.8 against -15.5 LUFS), the review's fifth
#    fault: the mixer lifts the score 8.5 dB under every chapter card, and under this one the score is the title's own
#    cue (SC00d), still sounding when the title is 4.0 s. That cue is written to resolve through its own decay over the
#    card, so this card gets no lift.
cut["sound"]["v35"].setdefault("card_boost_extra", {})["01.h00"] = -cut["sound"]["v35"]["card_boost_db"]

# f. A second fresh review of this open (6 December 2026), the faults it found that were checked against the frames and
#    that editing can fix. Its other notes are the author's (the dates, the tan bag, figures in the renders, Tim's 2024
#    words in the narrator's voice) or were by design (06-02 lets "the death penalty" land on Dawn's face as voice).
V = {v["id"]: v for ch in cut["chapters"] for v in ch["voice"]}
S = {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}
# His freeze on his own full stop: "question," ends at 202.04 s; he turns his head left and his lips close at 202.37-202.42
# (decode frames 80-81), then open at 202.45 for his next sentence. The freeze was at 202.52, lips apart on that word.
S["00-29n"]["freeze"] = "00.14$+0.08"
# The card's dark column over NTD's darker footage made this shot read a stop under the commission feed either side of it
S["00-29n"]["card"]["column"] = 0.6
# "the" was set from 200.60 s, where the transcript starts it in his pause; it is heard from 201.08 s
V["00.14"]["card"]["word_at"] = {"the": 201.08}
# "deteriorated." faded while he was still saying it and left his freeze bare for a second: the card stays through it
V["00.R1"]["card"]["through"] = True
# and so does his line on NTD's camera, through the pause on his freeze to the title (it faded on "question,")
V["00.14"]["card"]["through"] = True
# The quote crossed Dawn's back on the wide (0:15.5); it stands on the dark wall above her head (her head at y 345)
S["00-11"]["card"] = {"ya": 250}
# On the tag (0:16.8) "her," and "responded" ran onto the tag's light face (x 790): a narrower column; and the quote
# stops on "responded", so 'yes.' is first seen as YES, on the word (it flashed for six frames before)
S["00-11b"]["card"] = {"maxw": 600, "upto": "responded"}
# The prison cell (M7, 5.83 s rendered) ran out 0.58 s before its cut and froze; it starts earlier in the move
S["00-26"]["src"] = 2.4
# SEPTEMBER 18, 2024 sat under the quote's dark column, its first letters near black: it goes over the card, a little higher
for ty in S["01-01"]["type"]:
    if ty["mode"] == "place":
        ty["over"] = True
        ty["hash"] = ty["hash"].replace("&y=0.2&", "&y=0.18&")
# Tim's promise (11:02): "January" touched the empty chair's top rail (x 810)
S["08-16b"]["card"]["maxw"] = 640

(ROOT / "design/edit/cut_v3_8.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("cut_v3_8.json:", sum(len(c["shots"]) for c in cut["chapters"]), "shots; ch00 voice", [v["id"] for v in c0["voice"]])
