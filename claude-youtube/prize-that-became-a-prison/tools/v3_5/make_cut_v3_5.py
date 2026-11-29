#!/usr/bin/env python3
"""Animatic v3.5, from design/edit/cut_v3_4.json. Writes design/edit/cut_v3_5.json.

On the fresh review of v3.4 (6/10 against fern) and the author's choices of 29 Nov 2026 ("trim chapter 4's replay",
"shorten the ending", "fix chapter 6's timeline", "retitle chapters 2-3"), with the GPU camera moves of package 3.

1. Real camera moves: the 17 option-B shots play their Cycles renders (out/gpu_pkg3_results/mp4, 6-frame handles each
   end), clips R-3-<id>, graded A at encode.
2. No caption on an empty frame: the eleven "ground" shots (Tim's 2024 testimony as words on the dark board, 43 s,
   36 of them in chapter 07) get a picture each, cut against the line (the Kuleshov rule): the hands at the witness
   table read her letter; "Gentlemen" is the dais; "my dad is 91" is Gene himself (NBC, 2024); "locked up as well" the
   blinds' bars; "advisable to visit my sister again" the empty booth; "could happen to a lot of people" a cabin aisle.
3. Sound: no hole of digital silence (a hold keeps its room, 6 dB down); photographs, real clips and renders each
   carry a room; the score lifts 8 dB under each chapter card (audio/tools/mix_v3.py, sound.v35).
4. Fixes: 09-03b ends before NTD's damaged group at 150 s; captions on face shots kept to a narrow column; 09-12 starts
   on his sentence (the darkening caption ground no longer reads as a jump); the death sentence said once (06-02's
   super out); the laptop shows its email (01-18b); captions off the white bear (08-02); the date inside title-safe
   (01-01); Dawn's photographs held longer and less enlarged (chapter 01); Dawn no longer vanishes from her bunk (07-06).
5. The author's structure choices: chapter 04 shows only what the cold open did not (one YES there, one at the start,
   one at the end); the ending is one Wells beat and Tim's plea, which he now finishes ("Thank you so much"), a breath,
   then WHEN?; chapter 05 moves forward only (the calendar under "three years in detention"; the State Department advice
   and the trip recap out); chapters 02 and 03 are retitled so their cards are not the next line.
"""
import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cut = json.load(open(ROOT / "design/edit/cut_v3_4.json"))
cut["paths"] = {"edl_json": "design/edit/EDL_v3_5.json", "edl_md": "design/edit/EDL_v3_5.md",
                "film": "out/film/animatic_v3_5.mp4", "srt": "out/film/animatic_v3_5.srt", "shots": "out/film/shots_v3_5",
                "sheets": "out/film/sheets_v3_5", "lines": "audio/vo/scratch_v3/lines.json", "mix": "out/audio/mix_v3_5.wav"}
cut["note_v3_5"] = __doc__
chs = {ch["n"]: ch for ch in cut["chapters"]}
allshots = {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}

KEEP = ("id", "at", "card", "type", "sfx", "row", "sound", "note", "room", "angle", "deviation")


def as_plate(s, plate, move="push_in", speed=2.0, pace="hold", **kw):
    keep = {k: v for k, v in s.items() if k in KEEP}
    keep.pop("angle", None)
    return {**keep, "plate": plate, "move": move, "speed": speed, "pace": pace, "parallax": False, **kw}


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


def narrow(card):
    """a caption column that keeps clear of a face at the centre or right of the frame"""
    if card is True or not card:
        return {"maxw": 520}
    return {**card, "maxw": min(card.get("maxw", 520), 520)}


# --- 1. the 17 GPU camera moves (package 3, option B)
OPTION_B = ["01-00", "02-00", "02-03", "03-01", "03-18", "04-00", "05-00", "05-04", "06-09", "06-13", "07-00", "07-01",
            "08-00", "08-10", "09-00", "09-03"]
# 09-13 was rendered too, but stays a plate: 09-14 continues its push through the exact match cut to the bags
# (YES -> WHEN?, which the review asks to keep as it is), and the render's 3D arc would break the match
render_stage = {"R-M1": "visiting_room", "R-M2": "home", "R-M3": "home", "R-M4": "void_stage", "R-M5": "void_stage",
                "R-M6": "prison_exterior", "R-M7": "void_stage", "R-M8": "void_stage", "R-B1": "evidence_table",
                "R-B2": "checkin_hall", "R-B3": "detention_corridor", "R-B4": "hongkong_street", "R-B5a": "baggage_belt",
                "R-B5b": "baggage_belt", "R-B6": "inspection_room", "R-B7": "detention_corridor"}
for sid in OPTION_B:
    s = allshots[sid]
    stage = s["plate"].split("/")[0]
    keep = {k: v for k, v in s.items() if k in KEEP}
    keep.pop("angle", None)
    replace(sid, {**keep, "clip": f"R-3-{sid}", "src": 0.25, "crop": [0.0, 0.0, 1920.0], "grade": "none",
                  "was": f"{s['plate']} {s.get('move', '')}".strip()})
    render_stage[f"R-3-{sid}"] = stage

# --- 2. a picture under every line of testimony (the eleven ground shots)
G = {"00-14b": ("inspection_room/handbags_touch", "drift", 5.5, "fast"),   # 'the lining of the purses'
     "02-12": ("hotel_room/accept", "push_in", 3.2, "story"),
     "05-11": ("aircraft_cabin/aisle", "push_in", 2.0, "hold"),
     "06-04": ("void_stage/dawn", "push_in", 2.0, "hold"),
     "07-07b": ("visiting_room/reverse", "drift", 2.0, "hold"),
     "07-11": ("home/blinds", "push_in", 2.0, "hold"),
     "07-13b": ("evidence_table/page", "push_in", 2.0, "hold"),
     "07-14b": ("hearing_room/hands", "push_in", 2.0, "hold"),
     "07-17": ("hearing_room/dais", "push_in", 2.0, "hold"),
     "07-20": ("visiting_room/empty", "push_in", 2.0, "hold")}
for sid, (plate, move, speed, pace) in G.items():
    s = allshots[sid]
    card = s.get("card", True)
    new = as_plate(s, plate, move, speed, pace)
    new["card"] = narrow(card) if plate in ("visiting_room/reverse",) else card
    replace(sid, new)
s = allshots["07-09"]                         # "because my dad is 91": Gene himself, NBC's 2024 interview, muted
at = s["at"]
replace("07-09", {"id": "07-09", "at": at, "clip": "IN-14", "src": 123.95, "crop": [200, 60, 1080], "crop1": [250, 90, 980],
                  "grade": "archive", "card": {"maxw": 520}, "freeze": f"{at}+3.85",
                  "row": "'because my dad is 91': Gene at home, NBC 5 Chicago 2024 (123.95-127.9 s, above the banner)"})

# --- 4. fixes
allshots = {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}
allshots["09-04"]["at"] = "09.03+12.1"        # 09-03b ends at 149.9 s, before NTD's damaged group at 150.0 s
allshots["09-12"]["at"] = "09.R1-0.1"
FACE_CLIPS = {"IN-1", "IN-13", "IN-14", "IN-15", "IN-16", "IN-17", "IN-18", "IN-23"}
for s in allshots.values():
    if s.get("clip") in FACE_CLIPS and s.get("card"):
        s["card"] = narrow(s["card"])
for sid in ("09-03", "09-03a", "09-07"):      # the 3D faces at the glass
    if allshots[sid].get("card"):
        allshots[sid]["card"] = narrow(allshots[sid]["card"])
allshots["08-02"].pop("card", None)           # the white bear: Tim's words go on on the next shot
for t in allshots["01-01"].get("type", []):   # the date inside title-safe
    if t.get("mode") == "place":
        t["hash"] = t["hash"].replace("y=0.13", "y=0.2")
allshots["06-02"].pop("type", None)           # the death sentence once (the narration and the case file say it)
s = allshots["01-18b"]                        # the laptop shows the email
replace("01-18b", {k: v for k, v in s.items() if k in ("id", "at", "card", "sfx", "row")} |
        {"screen": "evidence_table/screen", "tex": {"file": "out/gfx/screen/email.mp4", "src": 0.4, "crop": [0, 30, 1500, 937]},
         "zoom": [1.0, 1.15], "focus_uv": [0.5, 0.42]})
replace("07-06", as_plate(allshots["07-06"], "void_stage/cell_far", "push_in", 2.0, "hold"))
allshots = {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}

# chapter 01: her photographs held longer, less enlarged
ch = chs["01"]
voice = []
for v in ch["voice"]:
    voice.append(v)
    if v["id"] == "01.02":
        voice.append({"id": "01.h2a", "hold": 2.0, "note": "her photographs hold"})
    if v["id"] == "01.03":
        voice.append({"id": "01.h3a", "hold": 1.5, "note": "her photographs hold"})
ch["voice"] = voice
allshots["01-05"]["zoom"] = [1.4, 1.12]
allshots["01-06"].update(at="01.02@0.4", zoom=[1.0, 1.06])
allshots["01-08"]["at"] = "01.02@0.8"
allshots["01-10"]["at"] = "01.03@0.6"

# --- 5a. chapter 04 shows only what the cold open did not; YES three times in the film
replace("00-06b", as_plate(allshots["00-06b"], "departure_gate/seated", "drift", 5.5, "fast"))
replace("03-13", as_plate(allshots["03-13"], "inspection_room/dawn_close", "drift", 5.5, "fast"))
# the officers and Dawn (the handbag table is B6's camera, three shots later)
replace("04-02", as_plate(allshots["04-02"], "inspection_room/two_shot", "push_in", 3.2, "story"))
drop("04-04")
allshots = {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}
allshots["04-11"].pop("type", None)
replace("04-13", as_plate(allshots["04-13"], "evidence_table/overhead", "push_in", 3.2, "story"))

# --- 5b. the ending: one Wells beat, then Tim's plea to his thanks, a breath, WHEN?
ch = chs["09"]
voice = []
for v in ch["voice"]:
    if v["id"] == "09.11":
        voice.append({"id": "09.12", "text": "At the same hearing sat another father."})
        continue
    if v["id"] == "09.R3":
        v = {**v, "out": 47.3, "say": v["say"] + " Thank you so much.",
             "who": v["who"].replace("35.66-46.25", "35.66-47.30")}
        voice.append(v)
        voice.append({"id": "09.h3c", "hold": 0.6, "note": "a breath after his thanks, his last frame held"})
        continue
    voice.append(v)
ch["voice"] = voice
drop("09-19w1b")
allshots = {s["id"]: s for ch in cut["chapters"] for s in ch["shots"]}
allshots["09-19w1"]["at"] = "09.12"
allshots["09-19c"]["freeze"] = "09.R3$+0.1"

# --- 5c. chapter 05 forward only
ch = chs["05"]
vid = {v["id"]: v for v in ch["voice"]}
order = ["05.h00", "05.01", "05.h3", "05.02", "05.h1", "05.h2", "05.03", "05.T1", "05.h4"]
ch["voice"] = [vid[i] for i in order]
vid["05.h3"]["note"] = "the calendar runs 2014 to 2017 under 'three years in detention', the institutional tick alone"
allshots["05-07"]["at"] = "05.01"
allshots["05-01"]["at"] = "05.02"
drop("05-02", "05-08", "05-09")
ch["shots"].sort(key=lambda s: 0 if s["id"] == "05-00" else (1 if s["id"] == "05-07" else 2))   # the calendar follows the card

# --- 5d. chapters 02 and 03 retitled
RETITLE = {"02": ("Once again, she agreed", "The itinerary"), "03": ("Trusting the organizers", "Two bags")}
for n, (old, new) in RETITLE.items():
    chs[n]["title"] = new
    for s in chs[n]["shots"]:
        for t in s.get("type", []):
            if t.get("mode") == "chapter":
                t["hash"] = t["hash"].replace("title=" + old.replace(" ", "+"), "title=" + new.replace(" ", "+"))
        if "row" in s:
            s["row"] = s["row"].replace(old, new)

# --- 3. sound
cut["sound"]["v35"] = {
    "no_digital": True, "card_boost_db": 8.0, "photo_room": "amb_home_room", "clip_room_default": "amb_void_air",
    "clip_rooms": {"IN-1": "amb_hearing_room", "IN-13": "amb_hearing_room", "IN-18": "amb_hearing_room",
                   "IN-19": "amb_hearing_room", "IN-23": "amb_hearing_room", "IN-14": "amb_home_room",
                   "IN-15": "amb_home_room", "IN-20": "amb_home_room", "IN-21": "amb_home_room",
                   "IN-16": "amb_void_air", "IN-17": "amb_void_air"},
    "render_stage": render_stage}

# anchors that point at lines this version removed
gone = {"05.04", "05.05", "09.11"}
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)
    elif isinstance(o, str):
        yield o
bad = [x for x in walk({"c": cut["chapters"], "s": cut["sound"]}) if any(re.search(re.escape(g) + r"(?![0-9A-Za-z])", x) for g in gone)
       and not x.startswith(("narrator", "Animatic"))]
if bad:
    raise SystemExit(f"anchors on removed lines: {bad[:6]}")

(ROOT / "design/edit/cut_v3_5.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("cut_v3_5.json:", sum(len(c["shots"]) for c in cut["chapters"]), "shots")
