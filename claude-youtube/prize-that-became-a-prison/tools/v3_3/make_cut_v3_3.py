#!/usr/bin/env python3
"""Animatic v3.3, from design/edit/cut_v3_2.json, on the author's notes of 29 Nov 2026 ("the visuals feel rushed",
"stop stretching the Blender scenes", "give each chapter a title card", "let the title music fit the title").
Writes design/edit/cut_v3_3.json.

1. No depth warp: every plate shot is a plain push or drift of the still (the 2.5D parallax stretched faces and doubled
   edges). Real camera moves stay only where a GPU render exists (the R-* clips).
2. The title: the freeze after his line is cut to 1.5 s, the title holds 6.5 s, and the title music (G2) enters on the
   cut to the title and resolves over chapter 01's card, so the picture and its music begin and end together and Tim
   comes in after a breath.
3. Chapter cards, as fern and the other films about this case do it: every chapter opens on its own picture with its
   number and title and no voice (6.0 s; chapter 01's is 4.5 s and is also the breath after the title), with the score
   running or entering under it. The chapter super leaves the shot it sat on.
4. Minutes 1 to 5 re-cut to the voice: repeated angles out, near-empty testimony cards on the dark ground out (the card
   rides on a picture instead), the renders given their full length where the voice allows.
10. Tim's own voice (Fox, May 2026) in place of the narrator's stand-in reads of his story in chapters 01-02.
9. The Wells family: the narrator over his parents' photograph, then his father's own last line, before Tim's appeal.
8. Chapter 09 opens in the real hearing room (the commission's wide shot).
7. The ending: Tim's own appeal from his video after the 2026 hearing, before WHEN?.
6. The family's photographs where the voice names the people (see PHOTO below); no photo is ever warped.
5. Fixes: the cold open's 1.2 s slice of the check-in walk goes back to the scale; the walk plays at the check-in desk
   (03.03). The reversed belt (03-18) goes back to the plate. The typing close-up (B1) now follows the evidence-table
   laptop it was built on.
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cut = json.load(open(ROOT / "design/edit/cut_v3_2.json"))
orig = {s["id"]: s for ch in json.load(open(ROOT / "design/edit/cut_v3.json"))["chapters"] for s in ch["shots"]}

# --- 3. chapter cards: (picture, card length); the chapter super moves from its old shot to the card
CARDS = {"01": ("chicago_night/wide", 4.5), "02": ("hongkong_street/wide", 6.0), "03": ("hotel_room/overhead_pre", 6.0),
         "04": ("departure_gate/wide", 6.0), "05": ("detention_corridor/corridor", 6.0), "06": ("courtroom/bench", 6.0),
         "07": ("prison_exterior/tower", 6.0), "08": ("home/blinds", 6.0), "09": ("visiting_room/wide", 6.0)}

# --- 4./5. the re-cut of chapters 01-04: shots out, anchors moved, sources changed
DROP = {"01-02", "01-04", "01-07", "01-09", "01-11", "01-12b", "01-15", "01-16", "01-18", "01-18c", "01-19", "01-26",
        "01-29", "01-31", "02-02", "02-02b", "02-14", "02-16", "03-02", "03-03", "03-05", "03-06", "03-10", "03-17b", "02-08", "04-07", "04-12",
        "04-03"}
AT = {"01-17": "01.05", "01-18b": "01.T2", "01-20": "01.06-4.6", "01-26b": "01.08", "01-28": "01.09", "02-16b": "02.T5",
      "03-04": "03.01", "03-07": "03.02", "03-18": "03.T2"}
PLATE = {"02-01": "hongkong_street/window", "02-04": "hotel_room/overhead", "03-01": "hotel_room/pack"}

def plate_shot(s, plate, move="push_in", speed=2.0):
    keep = {k: v for k, v in s.items() if k in ("id", "at", "card", "type", "sound", "sfx", "row", "note", "angle")}
    return {**keep, "plate": plate, "move": move, "speed": speed, "pace": "hold"}

sfx_carry, dropped_sup = {}, {}
for ch in cut["chapters"]:
    n = ch["n"]
    shots = []
    for s in ch["shots"]:
        s = copy.deepcopy(s)
        if s["id"] in DROP:
            ty = [t for t in s.get("type", []) if t.get("mode") == "chapter"]
            if ty:                                   # a dropped shot's chapter super still goes to the card
                dropped_sup[n] = dict(ty[0])
            if s.get("sfx"):
                sfx_carry[s["id"]] = s["sfx"]
            continue
        if s["id"] in AT:
            s["at"] = AT[s["id"]]
        if s["id"] in PLATE:
            s = plate_shot(s, PLATE[s["id"]])
        if s["id"] == "00-02":                       # back to the scale: the walk was a 1.2 s slice of a 4.8 s render
            s = copy.deepcopy(orig["00-02"])
        if s["id"] == "01-20":
            s["src"] = 0.1
        if s["id"] == "03-08":                       # the walk to the check-in desk, where the voice says so
            s = {k: v for k, v in s.items() if k not in ("plate", "move", "speed", "pace", "gain", "z", "c", "parallax")}
            s.update({"clip": "R-B2", "src": 2.0, "crop": [0, 0, 1920], "grade": "none", "was": "checkin_hall/wide"})
        if s["id"] == "03-18":                       # the reversed belt goes; the plate of the bags riding into the dark
            o = copy.deepcopy(orig["03-18"]); o["at"] = AT["03-18"]; s = o
        if s["id"] == "03-07" and "03-06" in sfx_carry:
            s["sfx"] = sfx_carry["03-06"] + s.get("sfx", [])
        shots.append(s)
    if n in CARDS:
        pic, secs = CARDS[n]
        sup = dropped_sup.get(n)
        for s in shots:                              # the chapter super leaves its old shot
            ty = [t for t in s.get("type", []) if t.get("mode") == "chapter"]
            if ty:
                sup = dict(ty[0])
                s["type"] = [t for t in s["type"] if t.get("mode") != "chapter"]
                if not s["type"]:
                    del s["type"]
        sup = {**sup, "t0": 0.6}
        sup.pop("at", None)
        card = {"id": f"{n}-00", "at": f"{n}.h00", "plate": pic, "move": "push_in", "speed": 1.6, "pace": "hold",
                "type": [sup], "row": f"chapter card: {ch['title']}, no voice"}
        shots.insert(0, card)
        ch["voice"].insert(0, {"id": f"{n}.h00", "hold": secs, "note": f"chapter card {n}: the number and title, no voice"})
    ch["shots"] = shots

# --- 6. the family's photographs (archive/media/photos, the author's Drive folder "Photos and Case References"):
# the real faces where the voice names the people. Photo 10 (Nelson Wells Jr.) stays out: a separate case. The man in
# photo 05 is never named. Publication needs the family's permission (the standing rule); the animatic uses them.
PHOTO = {  # id: (photo, zoom [z0, z1], centre) -- a slow push on the face, never a depth warp
    "00-05": ("01_dawn_candid_portrait.jpg", [1.05, 1.15], [0.4, 0.42]),    # "Dawn Michelle Hunt, from Chicago"
    "01-08": ("07_dawn_travel_photo.jpg", [1.0, 1.1], [0.5, 0.62]),          # "an artist who loved fashion, and travel"
    "01-09b": ("02_dawn_indoor_portrait.jpg", [1.0, 1.08], [0.45, 0.3]),     # "intelligent, and trusting"
    "01-14": ("05_dawn_family_outdoors.jpg", [1.0, 1.08], [0.55, 0.45]),     # the family
    "08-02": ("08_gene_and_dawn_nbc_composite.png", [1.0, 1.08], [0.5, 0.4]),  # "Gene Hunt ... an American of Americans"
    "08-05": ("03_dawn_outdoor_portrait_rfa.jpg", [1.0, 1.1], [0.55, 0.5]),  # "one person Gene could not bring home"
}
for ch in cut["chapters"]:
    out = []
    for s in ch["shots"]:
        if s["id"] in PHOTO:
            ph, z, c = PHOTO[s["id"]]
            keep = {k: v for k, v in s.items() if k in ("id", "at", "card", "type", "sound", "sfx", "row", "note")}
            s = {**keep, "photo": ph, "zoom": z, "c": c, "parallax": False, "was": s.get("plate") or s.get("clip")}
        out.append(s)
        if s["id"] == "09-16":                       # "Her family ... still calling for her release": the campaign
            out.append({"id": "09-16b", "at": "09.10@0.55", "photo": "09_campaign_capitol_hill_group.jpg",
                        "zoom": [1.0, 1.06], "c": [0.5, 0.35], "parallax": False})
    ch["shots"] = out

# --- 7. the ending: Tim's own appeal (IN-17, his video message after the September 2026 hearing, the author's
# upload of 29 Nov), after "It has been 12 years" and before WHEN?. The picture is a 16:9 window under the clip's
# burned-in captions (they sit above y 200 of its 1280); the words are our card, timed to his voice.
for ch in cut["chapters"]:
    if ch["n"] != "09":
        continue
    vi = [v["id"] for v in ch["voice"]].index("09.R2") + 1
    ch["voice"].insert(vi, {"id": "09.R3", "real": "IN-17", "in": 35.66, "out": 46.25,
                            "say": "I would like to ask everyone to continue your support, continue your prayers, and please "
                                   "write letters, write everyone, push for President Trump to ask President Xi to bring "
                                   "both Dawn and Nelson home.",
                            "who": "Tim Hunt, video message after the CECC hearing, September 2026 (IN-17 35.66-46.25)",
                            "card": {"keys": ["write letters,", "bring both Dawn and Nelson home."]}})
    si = [s["id"] for s in ch["shots"]].index("09-19") + 1
    ch["shots"].insert(si, {"id": "09-19c", "at": "09.R3", "clip": "IN-17", "sync": "09.R3", "crop": [0, 250, 720],
                            "crop1": [40, 268, 640], "grade": "archive", "card": {"maxw": 720},
                            "row": "his appeal after the 2026 hearing, framed under the clip's own captions"})

# --- 8. "In September, he sat before the commission again." over the real room: the wide of the September 2026
# hearing from the commission's feed (IN-19, the author's upload), in place of Tim's close shot (he follows at 09-08)
for ch in cut["chapters"]:
    for k, s in enumerate(ch["shots"]):
        if s["id"] == "09-01":
            ch["shots"][k] = {"id": "09-01", "at": s["at"], "clip": "IN-19", "src": 0.3, "crop": [0, 0, 1280],
                              "crop1": [48, 27, 1184], "grade": "archive", "was": "IN-1 (Tim, close)",
                              "row": "the real hearing room, wide (CECC feed), a slow push"}

# --- 9. the Wells family (the author, 29 Nov: "Yes, add the Wells family beat"): before Tim's appeal, the narrator
# over the photograph of Nelson Wells Jr.'s parents holding his picture (P11; the LSU pillow is cropped out), then his
# father's own last line at the same hearing (IN-18, C-SPAN, cropped above the bug and the name plate). The narration's
# facts are his testimony's ("Nelson has been in prison for more than 12 years", "father to father") and Tim's message
# (IN-17: "Myself and Mr. Wells were able to tell our stories").
for ch in cut["chapters"]:
    if ch["n"] != "09":
        continue
    vi = [v["id"] for v in ch["voice"]].index("09.R3")
    ch["voice"][vi:vi] = [
        {"id": "09.11", "text": "At the same hearing sat another father. His son, Nelson Wells Junior, has been in a "
                                "Chinese prison for more than twelve years."},
        {"id": "09.RW", "real": "IN-18", "in": 87.5, "out": 98.4,
         "say": "Our deepest hope is simply: bring Nelson home, bring Dawn home, bring them home alive, and bring them "
                "home this year.",
         "who": "Nelson Wells Sr., CECC hearing, September 2026, C-SPAN (IN-18 87.5-98.4)",
         "card": {"keys": ["bring Dawn home,", "this year."]}}]
    si = [s["id"] for s in ch["shots"]].index("09-19c")
    ch["shots"][si:si] = [
        {"id": "09-19w1", "at": "09.11", "photo": "11_wells_parents_phone_372209.jpg", "zoom": [1.3, 1.38],
         "c": [0.42, 0.38], "parallax": False, "row": "the Wells parents with their son's picture (P11)"},
        {"id": "09-19w1b", "at": "09.11@0.42", "clip": "IN-20", "src": 14.5, "crop": [0, 300, 720],
         "crop1": [24, 314, 672], "grade": "archive",
         "row": "'His son, Nelson Wells Junior': his photograph, then the family's, from NewsNation's report (IN-20, "
                "14.35-21.23 s), framed under the credit and the logo"},
        {"id": "09-19w2", "at": "09.RW", "clip": "IN-18", "sync": "09.RW", "crop": [180, 20, 780],
         "crop1": [200, 30, 740], "grade": "archive", "card": {"maxw": 720},
         "row": "Nelson Wells Sr. at the hearing (C-SPAN), cropped above the bug and the name plate"}]

# --- 10. Tim's own voice for his story (IN-21, Fox & Friends First, May 2026; the author: "pick only Michelle Hunt
# part"): the narrator's stand-in reads of his 2024 written testimony give way to Tim telling the same beats himself,
# where he says them on Fox. 01.T1 (the 2024 hearing line), 02.T3 (the nine days on the mainland) and 02.T4 ("Once
# again, she agreed") he does not say there: they stay as read. "His written statement calls the prize cash" (01.06)
# goes: he says "a cash prize" himself. His face plays on the family's TV (the Fox split screen's left box, framed
# under its banners), real media inside the set.
FOX = "Tim Hunt, Fox & Friends First, May 2026 (IN-21 %s)"
REAL = {
    "01.T2": (105.85, 117.6, "She thought she won an all-expenses paid trip and a cash prize. She was really excited about "
                             "it. She researched the company because, you know, she thought that it was a fake.",
              {"keys": ["a cash prize.", "a fake."]}),
    "01.T2b": (119.05, 127.25, "But when she researched the company, the scammers, they put all the information online "
                               "that she needed to, you know, set her mind at ease.", {"keys": ["set her mind at ease."]}),
    "01.T3": (127.5, 135.7, "She went and she was treated very well, she said, and she was in Hong Kong first. She was "
                            "there for nine days.", {"keys": ["nine days."]}),
    "02.T1": (135.95, 140.6, "And then, you know, she went around and she, you know, went on sightseeing trips.",
              {"keys": ["sightseeing"]}),
    "02.T2": (140.85, 147.2, "And then the scammers told her, hey, look, do you want to fly to mainland China? And she did.",
              {"keys": ["mainland China?", "And she did."]}),
    "02.T5": (147.45, 154.3, "And they're like, oh, yeah, you also want some purses and we're going to fly you to "
                             "Australia for the next part of the trip.", {"keys": ["some purses"]}),
}
for ch in cut["chapters"]:
    if ch["n"] not in ("01", "02"):
        continue
    voice = []
    for v in ch["voice"]:
        if v["id"] == "01.06":
            continue
        if v["id"] in REAL:
            a, b, say, card = REAL[v["id"]]
            voice.append({"id": v["id"], "real": "IN-21", "in": a, "out": b, "say": say, "who": FOX % f"{a}-{b}",
                          "card": card, "was": "t24 read: " + v.get("say", "")[:60]})
            if v["id"] == "01.T2":
                a, b, say, card = REAL["01.T2b"]
                voice.append({"id": "01.T2b", "real": "IN-21", "in": a, "out": b, "say": say,
                              "who": FOX % f"{a}-{b}", "card": card})
            continue
        voice.append(v)
    ch["voice"] = voice
    shots = []
    for s in ch["shots"]:
        if s["id"] in ("01-21", "02-04"):              # the cash document (he says it); the overhead now 0.2 s long
            continue
        if s["id"] == "01-20":                         # the typing, on "when she researched the company"
            s = {**s, "at": "01.T2b", "src": 0.1}
        if s["id"] == "01-30b":                        # the rain walk inside its 4.0 s render
            s = {**s, "at": "01.T3@0.68"}
        shots.append(s)
        if s["id"] == "01-18b":                        # Tim himself, on the family's TV, as he says it
            shots.append({"id": "01-18t", "at": "01.T2@0.6", "screen": "home/tv",
                          "tex": {"clip": "IN-21", "sync": "01.T2", "crop": [40, 140, 340, 191]},
                          "zoom": [1.0, 1.12], "focus_uv": [0.62, 0.4], "sound": "the domestic tick",
                          "row": "Tim on Fox (May 2026), his box of the split screen, on the TV in the family home"})
        if s["id"] == "01-20":                         # after the typing: the kitchen, where the email came
            shots.append({"id": "01-20k", "at": "01.T2b@0.55", "plate": "home/kitchen", "move": "push_in",
                          "speed": 2.0, "pace": "hold", "card": True})
    ch["shots"] = shots

# --- 1. no depth warp anywhere
cut["parallax"] = False
for ch in cut["chapters"]:
    for s in ch["shots"]:
        if "plate" in s or "photo" in s:              # the photographs too: a warp on a real face is the worst of it
            s["parallax"] = False

# --- 2. the title, its music and the breath after it
for ch in cut["chapters"]:
    for v in ch["voice"]:
        if v["id"] == "00.h4":
            v["hold"] = 1.5
        if v["id"] == "00.h5":
            v["hold"] = 6.5
            v["note"] = "the title, with its music"
    for s in ch["shots"]:
        if s["id"] == "00-30":
            s["row"] = "the title, 6.5 s, the music under it"
cut["pieces"]["title"]["len"] = 6.6
score = {sc["id"]: sc for sc in cut["sound"]["score"]}
score["SC00d"].update({"at": "00.h5", "from": 43.2, "to": "01.h00$", "fade_in": 0.3, "fade_out": 3.0,
                       "why": "the title's music: enters on the cut to the title (G2 after its peak), holds through the "
                              "title and resolves through its own decay over chapter 01's card; then Tim"})
# the chapter cards' music: cues that began at a chapter's first line now begin on its card; chapter 05 is carried by
# chapter 04's cue ringing out over the card
for sid, at in (("SC06", "06.h00"), ("SC07", "07.h00"), ("SC08", "08.h00")):
    score[sid]["at"] = at
    score[sid]["fade_in"] = 1.5
score["SC04b"].update({"to": "05.h00$", "fade_out": 3.0})

cut["paths"] = {**cut["paths"], "edl_json": "design/edit/EDL_v3_3.json", "edl_md": "design/edit/EDL_v3_3.md",
                "film": "out/film/animatic_v3_3.mp4", "srt": "out/film/animatic_v3_3.srt", "sheets": "out/film/sheets_v3_3",
                "mix": "out/audio/mix_v3_3.wav"}
cut["version"] = "animatic_v3"
cut["note_v3_3"] = __doc__
(ROOT / "design/edit/cut_v3_3.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("cut_v3_3.json:", sum(len(ch["shots"]) for ch in cut["chapters"]), "shots;", len(DROP), "dropped;", len(CARDS), "chapter cards")
