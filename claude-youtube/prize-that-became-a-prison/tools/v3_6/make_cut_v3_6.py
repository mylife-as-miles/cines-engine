#!/usr/bin/env python3
"""Animatic v3.6, from design/edit/cut_v3_5.json. Writes design/edit/cut_v3_6.json.

On the second fresh review (of v3.5, 6/10 against fern) and Codex's C57 (Dawn's corrected suitcase grip, 6d03c4e).

1. Chapters as title cards: the number and title centred and large over the held establishing shot (gfx/type.html
   chapter, layout=c), the score lifted under every card to carry it (sound.v35.card_boost_db 14).
2. Chapter breaks between thoughts, never inside one: chapter 02 now starts at "She sent them her passport details"
   (the trip), chapter 04 at "It was at the airport" (which used to be split from "that she was called by airport
   security" by the card), chapter 07 at "In June 2024, her brother was let in to see her".
3. Tim's 2024 words, read by the narrator, never over Tim's still or silent face (it read as lost sync): the 3D hearing
   room carries them (wide, witness table, dais, his hands); his face is shown only where his own voice plays.
4. The ends of real clips cut before their source's own transitions: NBC's statement slate (gone with 07-15), the jump
   in the Reuters interview (08-16c ends 0.5 s sooner), the burned-in thanks in Tim's message (09.R3 ends on "home").
5. Room to breathe after the turns: "what's inside the linings" (2.5 s), "He was ninety-two" (3.0 s), Tim's last
   words (2.0 s on his last frame).
6. Fewer repeats: five of Tim's statement pages give way to the places they describe (the passport, the Baiyun market,
   the detention chair, the corridor, the family's chair); no near-black void cut straight against a white page.
7. Captions and clarity: narrower columns on the faces at the glass and in Tim's message; "Trusting the organizers"
   set lower; "2014 / CHINA" off Dawn's photograph onto the check-in; Gene framed closer; "Her brother, Tim," at the
   first mention; "Tim went on"; "At the same hearing sat Nelson Wells Junior's parents."
8. Sound (audio/tools/mix_v3.py, sound.v35): room loops crossfaded at their seam (the 13:37 dip), the room kept at full
   level under the designed silences (the 7:35 hole), the rooms 12 ms wide, a 2.5 s fade to silence at the end, the true
   peak under -2 dBTP (the AAC copy stays under -1).
9. 00-14c reframed so Dawn's hand is fully in frame (Codex's new grip, C57).
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cut = json.load(open(ROOT / "design/edit/cut_v3_5.json"))
cut["paths"] = {"edl_json": "design/edit/EDL_v3_6.json", "edl_md": "design/edit/EDL_v3_6.md",
                "film": "out/film/animatic_v3_6.mp4", "srt": "out/film/animatic_v3_6.srt", "shots": "out/film/shots_v3_6",
                "sheets": "out/film/sheets_v3_6", "lines": "audio/vo/scratch_v3/lines.json", "mix": "out/audio/mix_v3_6.wav"}
cut["note_v3_6"] = __doc__
chs = {ch["n"]: ch for ch in cut["chapters"]}
KEEP = ("id", "at", "card", "type", "sfx", "row", "sound", "note", "room", "deviation")


def shots():
    return {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}


def replace(sid, new):
    for ch in cut["chapters"]:
        for i, s in enumerate(ch["shots"]):
            if s["id"] == sid:
                ch["shots"][i] = new
                return
    raise KeyError(sid)


def drop(*sids):
    for ch in cut["chapters"]:
        ch["shots"] = [s for s in ch["shots"] if s["id"] not in sids]


def as_plate(s, plate, move="push_in", speed=2.0, pace="hold", **kw):
    keep = {k: v for k, v in s.items() if k in KEEP}
    return {**keep, "plate": plate, "move": move, "speed": speed, "pace": pace, "parallax": False, **kw}


def move_to_next_chapter(src, dst, vids):
    """lines `vids` (and every shot anchored on them) from the end of chapter src to just after dst's card"""
    a, b = chs[src], chs[dst]
    lines = [v for v in a["voice"] if v["id"] in vids]
    a["voice"] = [v for v in a["voice"] if v["id"] not in vids]
    pat = re.compile(r"^(%s)(?![0-9A-Za-z])" % "|".join(re.escape(v) for v in vids))
    moved = [s for s in a["shots"] if pat.match(s["at"])]
    a["shots"] = [s for s in a["shots"] if not pat.match(s["at"])]
    k = next(i for i, v in enumerate(b["voice"]) if v["id"].endswith(".h00")) + 1
    b["voice"][k:k] = lines
    k = next(i for i, s in enumerate(b["shots"]) if s["at"].endswith(".h00")) + 1
    b["shots"][k:k] = moved
    return [s["id"] for s in moved]


# --- 1. chapter cards
for ch in cut["chapters"]:
    for s in ch["shots"]:
        for t in s.get("type", []):
            if t.get("mode") == "chapter" and "layout=c" not in t.get("hash", ""):
                t["hash"] = t["hash"] + "&layout=c"

# --- 2. chapter breaks between thoughts
moved2 = move_to_next_chapter("01", "02", ["01.08", "01.09", "01.T3", "01.h1"])
moved4 = move_to_next_chapter("03", "04", ["03.T2", "03.h2"])
moved7 = move_to_next_chapter("06", "07", ["06.07"])

# --- 3. no narrated quote over Tim's still face
S = shots()
replace("01-01", as_plate(S["01-01"], "hearing_room/wide", "push_in", 2.0, "hold"))
replace("05-10", as_plate(S["05-10"], "hearing_room/dais", "push_in", 2.0, "hold"))
replace("06-03", as_plate(S["06-03"], "hearing_room/witness", "push_in", 2.0, "hold"))
replace("06-05", as_plate(S["06-05"], "hearing_room/hands", "push_in", 2.0, "hold"))
replace("07-15", as_plate(S["07-15"], "hearing_room/wide", "push_in", 2.0, "hold"))
S = shots()
S["07-13b"]["at"] = S["07-13"]["at"]           # the page takes the still's place
drop("07-13", "07-21")

# --- 4. clip ends
S["08-17"]["at"] = "08.08-0.12"                # 08-16c (Reuters) ends before the jump in its source at about 196 s
for v in chs["09"]["voice"]:
    if v["id"] == "09.R3":
        v.update(out=46.25, say=v["say"].replace(" Thank you so much.", ""),
                 who=v["who"].replace("35.66-47.30", "35.66-46.25"))
    if v["id"] == "09.h3c":
        v.update(hold=2.0, note="a breath after his last word, his last frame held")
S["09-19c"]["freeze"] = "09.R3$+0.03"

# --- 5. breath after the turns
for ch in cut["chapters"]:
    for v in ch["voice"]:
        if v["id"] == "04.h3":
            v["hold"] = 2.5
        if v["id"] == "08.h1":
            v["hold"] = 3.0

# --- 6. fewer statement pages; no void against a white page
S = shots()
replace("01-13", as_plate(S["01-13"], "home/chair_gene", "push_in", 2.0, "hold"))
replace("01-26b", as_plate(S["01-26b"], "evidence_table/passport", "push_in", 3.2, "story"))
replace("03-04", as_plate(S["03-04"], "leather_market/wide", "push_in", 3.2, "story"))
replace("05-03", as_plate(S["05-03"], "detention_corridor/chair", "push_in", 2.0, "hold"))
replace("07-05", as_plate(S["07-05"], "detention_corridor/corridor", "push_in", 2.0, "hold"))
replace("07-06", as_plate(S["07-06"], "detention_corridor/door", "push_in", 2.0, "hold"))

# --- 7. captions and clarity
S = shots()
for sid in ("09-03", "09-19c"):
    S[sid]["card"] = {**(S[sid]["card"] if isinstance(S[sid].get("card"), dict) else {}), "maxw": 420}
S["03-01"]["card"] = {**(S["03-01"]["card"] if isinstance(S["03-01"].get("card"), dict) else {}), "ya": 800}
t2014 = [t for t in S["00-05"].get("type", []) if t.get("mode") == "place_2014"]
S["00-05"]["type"] = [t for t in S["00-05"].get("type", []) if t.get("mode") != "place_2014"]
if not S["00-05"]["type"]:
    S["00-05"].pop("type")
S["00-02"]["type"] = S["00-02"].get("type", []) + t2014
S["07-09"].update(crop=[240, 170, 760], crop1=[270, 190, 700], freeze=S["07-09"]["freeze"].replace("+3.85", "+3.3"))
for ch in cut["chapters"]:
    for v in ch["voice"]:
        if v["id"] == "00.05":
            v.update(id="00.15", text="Her brother, Tim, told lawmakers what she told him.")
        if v["id"] == "09.12":
            v.update(id="09.13", text="At the same hearing sat Nelson Wells Junior's parents.")
        if v["id"] == "03.T1":                   # the read that opens chapter 03: "Tim went on:" (audio/vo/scratch_v3/t24b)
            r = json.load(open(ROOT / "audio/vo/scratch_v3/t24b/reads.json"))["03.T1"]
            step = (r["duration"] + 0.05 - v["dur"]) * 24
            v.update(read_lead="Tim went on:", read="audio/vo/scratch_v3/t24b/03_T1.wav", read_dur=r["duration"],
                     dur_read=round(v["dur"] + math.ceil(step) / 24, 6), words_t=r["words"])
def rename(o):                                # anchors on the renamed lines, wherever they are (shots, effects, type, cues)
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("at", "to", "freeze") and isinstance(v, str):
                v = re.sub(r"^00\.05(?![0-9A-Za-z])", "00.15", v)
                o[k] = re.sub(r"^09\.12(?![0-9A-Za-z])", "09.13", v)
            else:
                rename(v)
    elif isinstance(o, list):
        for v in o:
            rename(v)
rename(cut["chapters"]); rename(cut["sound"])

# renders the new pauses outlast: hold their last frame (anchor + offset, within the render's length)
def plus(at, sec):
    m = re.match(r"^(.*?)([+-][0-9.]+)?$", at)
    base, off = m.group(1), float(m.group(2) or 0)
    return f"{base}{off + sec:+.2f}"
S = shots()
S["04-08"]["freeze"] = plus(S["04-08"]["at"], 5.33 - S["04-08"].get("src", 0.0) - 0.1)    # R-B6 is 5.33 s
S["08-17"]["freeze"] = plus(S["08-17"]["at"], 10.83 - S["08-17"].get("src", 0.0) - 0.1)   # R-M6 is 10.83 s

# the author, 30 Nov: "fix the hand of timestamp 00:04". The insert (00-04) enlarges Dawn's hand on the check-in ledge
# 1.75-1.95x, and its pose is a splayed, lifted glove: out until Codex's re-posed plate lands (L5); the profile (00-03)
# carries "There's a small fee. She pays it." on its own
drop("00-04")

# --- 9. Codex's new grip in full
shots()["00-14c"]["c"] = [0.45, 0.38]

# --- 10. hands that read as appearing from nowhere at the cut's framing (hands audit after the author's note on 00:04)
S = shots()
# the officer's fist on the tote's handles: the centred push (1.10-1.28) cropped his sleeve off the right edge, leaving a
# fist in the corner; framed right and pushed slower (1.10-1.18), his arm runs in from the edge to the handles
S["00-14b"].update(c=[0.545, 0.47], speed=2.5)
# Dawn packing: in hotel_room/pack her hands render white against her skin-toned arm and the hand on the duffel has no
# forearm (L5 addendum to Codex); framed low on the purse going into the duffel, no hand in frame start to end
S["03-14"].update(c=[0.6, 0.685], z=1.6)

# --- 11. the third fresh review (6/10, of the first v3.6 build)
S = shots()
# the father's line at 10:26: NBC's report comes back to his face at 139.46 s (a family photograph before it), so the
# real man carries "as I'm talking to you. She will return", not one word; the cut away before "to me" stays (photo 05)
S["08-07"]["at"] = "08.R1+3.74"
# NTD's stream damage on Tim's face (blocks from 125.00 s and 166.67 s, about a second each with their recovery): cut
# to Dawn at the glass on "huge" (src 124.93), and to her photograph, before, on "much grayer than it was two years ago"
S["09-03a"]["at"] = "09.02+13.47"
for ch in cut["chapters"]:
    for i, s in enumerate(ch["shots"]):
        if s["id"] == "09-04b":
            ch["shots"].insert(i + 1, {"id": "09-04c", "at": "09.03+28.83", "photo": "02_dawn_indoor_portrait.jpg",
                                        "zoom": [1.0, 1.06], "c": [0.5, 0.38], "parallax": False, "card": {"maxw": 520},
                                        "row": "'Her hair is much grayer than it was two years ago': her photograph, before (src 166.63 on)"})
            break
# "because my dad is 91": the wide two-shot enlarged 2.5x showed NBC's sharpening as halos, and his lips moving under
# the narrator; a still from the close-up at 77.2 s (silent, mouth closed), the framing of his own line at 10:30
S = shots()
replace("07-09", {"id": "07-09", "at": "07.T2", "photo": "12_gene_nbc2024_close_77s.jpg", "zoom": [1.0, 1.07],
                  "c": [0.55, 0.45], "parallax": False, "card": {"maxw": 520},
                  "row": "'because my dad is 91': Gene, a still from NBC 5 Chicago's close-up (IN-14 77.2 s, above the banner)"})
# the letter's typed quote ran across Tim's hands and cuff: framed so the hands sit right, the column narrower
S["07-14b"].update(c=[0.41, 0.5], z=1.25, card={"x": 140, "ya": 760, "maxw": 700})

# --- 8. sound
cut["sound"]["v35"].update({"card_boost_db": 14.0, "loop_xfade": 1.0, "silence_keep_room": True, "bed_haas_ms": 12,
                            "end_fade": 2.5, "tp_max": -2.0,
                            # measured on the first v3.6 build: a de-esser on the archive clips (the Reuters clip's "s"
                            # sounds sent the AAC copy to +2 dBTP), and cards 05, 07 and 08 lifted to the others' level
                            # (they measured -22 to -27 LUFS short-term against -17 to -21)
                            "real_deess": "i=0.6:m=0.5:f=0.5",
                            "card_boost_extra": {"05.h00": 3.0, "07.h00": 4.5, "08.h00": 3.0},
                            # the third review: the archive voices 10-20 dB duller than the narrator above 4 kHz
                            "real_eq": "equalizer=f=3500:t=q:w=1.2:g=3"})
cut["sound"]["v35"]["card_boost_db"] = 17.0      # the third review: the cards still read as dips (-19 to -22 LUFS)
for q in cut["sound"]["score"]:                  # the last WHEN?: its one warm note is heard, then the silence
    if q["id"] == "SC09c":
        q["lufs"] = -28
    if q["id"] == "SC09c_drone":
        q["lufs"] = -35

# anchors that still point at renamed or removed lines
gone = {"00.05", "09.12"}
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in ("text", "say", "who", "note", "row", "was", "about", "why"):
                yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)
    elif isinstance(o, str):
        yield o
bad = [x for x in walk({"c": cut["chapters"], "s": cut["sound"]}) if any(re.match(re.escape(g) + r"(?![0-9A-Za-z])", x) for g in gone)]
if bad:
    raise SystemExit(f"anchors on renamed lines: {bad[:6]}")
(ROOT / "design/edit/cut_v3_6.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("cut_v3_6.json:", sum(len(c["shots"]) for c in cut["chapters"]), "shots; moved to 02:", moved2, "to 04:", moved4,
      "to 07:", moved7)
