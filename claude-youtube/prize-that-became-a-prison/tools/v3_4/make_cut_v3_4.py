#!/usr/bin/env python3
"""Animatic v3.4, from design/edit/cut_v3_3.json. Writes design/edit/cut_v3_4.json.

1. Tim's own voice for his September 2026 statement. The author recovered the whole statement (NTD's 1080p replay of
   the hearing, IN-23, 29 Nov 2026), so the narrator's stand-ins for his written statement give way to him saying it:
   - the cold open: "She keeps asking me the same question." over the frozen frame, before the title (was the narrator:
     "His written statement says she keeps asking him the same question");
   - chapter 08: "I want to tell you about my father ... He served there for 32 years" (the commission's own feed,
     IN-1, clean sound); "Our government has requested a humanitarian release for Dawn in May of 2025" (IN-23), the
     narrator keeping only the bill; "Our father died knowing that his little girl was incarcerated" (IN-1) in place
     of "He never saw Dawn come home";
   - chapter 09: the visits and the books, "Dawn has deteriorated ... I did not recognize her ... Her hair is much
     grayer than it was two years ago", and the whole "When?" passage ("She keeps asking me the same question. When?
     She wants a date ... false hopes"), which the film had typed on as his written lines.
   The hearing now has two real cameras: the commission's feed (IN-1, his front left, wider) and NTD's (IN-23, his
   right, Nelson Wells Sr. beside him). NTD's LIVE bug (x 1540-1880, y 860-1050) is never in frame: every crop ends left
   of x 1480 and above y 760.
2. The 30-degree rule (the author's references of 29 Nov: 60 Second Film School, ep. 6, "every cut = a new angle, or
   change the shot size"; tools/v3_4/angle_audit.py). v3.3 had six cuts between two shots of the same camera at about
   the same size; each now changes the camera:
   00-03 the check-in in profile (was the shoulder shot the insert is cut from); 06-09 the tower (was the wall again);
   06-14 the visiting room (was the tower, which the chapter 07 card holds next); 07-16 out (NBC's frame twice: 07-15
   plays on in one shot); 08-16 Tim at the hearing (was the void-stage chair, which its own render follows); 09-04 the
   void stage (was the visiting-room reverse twice).
3. The Kuleshov effect (the same references, ep. 2: "a shot is a word, the cut makes the sentence"): his face is cut
   against what he describes: "to Dawn, they are huge" on her bunk; "I did not recognize her" on him at the glass;
   "she is slumped over, she is frail" on her alone in the light; "she becomes angry" on him, Wells Sr. beside him.
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cut = json.load(open(ROOT / "design/edit/cut_v3_3.json"))
cut["paths"] = {"edl_json": "design/edit/EDL_v3_4.json", "edl_md": "design/edit/EDL_v3_4.md",
                "film": "out/film/animatic_v3_4.mp4", "srt": "out/film/animatic_v3_4.srt", "shots": "out/film/shots_v3_4",
                "sheets": "out/film/sheets_v3_4", "lines": "audio/vo/scratch_v3/lines.json", "mix": "out/audio/mix_v3_4.wav"}
cut["note_v3_4"] = __doc__

NTD = "Tim Hunt, CECC hearing, September 2026, NTD's replay (IN-23 %s)"
FEED = "Tim Hunt, CECC hearing, September 2026, official feed (IN-1 %s)"


def real(sid, clip, a, b, say, keys, was):
    who = (NTD if clip == "IN-23" else FEED) % f"{a:.2f}-{b:.2f}"
    return {"id": sid, "real": clip, "in": a, "out": b, "say": say, "who": who, "card": {"keys": keys}, "was": was}


# NTD crops, 1920x1080 source: W = Tim with Wells Sr. beside him; T = a little closer on the two of them. NTD's camera
# is behind his right shoulder, so a crop on Tim alone shows the back of his head (checked on the first render): his
# face reads only with Wells Sr. in frame. NTD shots are never cut next to each other, so the rule still holds.
W, W1 = [140, 0, 1340], [180, 10, 1280]
T, T1 = [220, 0, 1220], [260, 12, 1140]


def ntd(sid, at, sync, crop, crop1, row):
    return {"id": sid, "at": at, "clip": "IN-23", "sync": sync, "crop": crop, "crop1": crop1, "card": {"maxw": 720},
            "row": row}


def plate(sid, at, p, move="push_in", speed=2.0, **kw):
    return {"id": sid, "at": at, "plate": p, "move": move, "speed": speed, "pace": "hold", "parallax": False, **kw}


chs = {ch["n"]: ch for ch in cut["chapters"]}

# --- 1a. the cold open
ch = chs["00"]
for i, v in enumerate(ch["voice"]):
    if v["id"] == "00.14":
        ch["voice"][i] = real("00.14", "IN-23", 199.0, 202.3, "She keeps asking me the same question.",
                              ["the same question."], "narrator: " + v["text"])
for s in ch["shots"]:
    if s["id"] == "00-03":                    # 2. the profile, so the insert (00-04, from the shoulder) is a new angle
        s["plate"] = "checkin_hall/profile"
        s.pop("gain", None)

# --- 2. chapters 06 and 07
for s in chs["06"]["shots"]:
    if s["id"] == "06-09":
        for k in ("c", "z", "angle", "gain"):
            s.pop(k, None)
        s.update(plate="prison_exterior/tower", move="crane_down")
    if s["id"] == "06-14":                    # "her brother was let in to see her": the room he was let into
        s.pop("gain", None)
        s.update(plate="visiting_room/wide", move="push_in", speed=2.0, pace="hold")
ch = chs["07"]
ch["shots"] = [s for s in ch["shots"] if s["id"] != "07-16"]
for s in ch["shots"]:
    if s["id"] == "07-15":
        s["crop1"] = [520, 60, 880]

# --- 1b. chapter 08
ch = chs["08"]
voice = []
for v in ch["voice"]:
    if v["id"] == "08.01":
        voice.append(real("08.01", "IN-1", 76.75, 95.45,
                          "I want to tell you about my father. His name was Gene Hunt. He was an American of Americans. "
                          "He served in the Army. He worked as a skimmer in the steel mills. He drove a bus for the "
                          "Chicago Transit Authority. Then he joined the Chicago Police Department. He served there for "
                          "32 years.", ["an American of Americans."], "narrator: " + v["text"]))
    elif v["id"] == "08.04":
        voice.append(real("08.04", "IN-23", 473.95, 482.45,
                          "Our government has requested a humanitarian release for Dawn in May of 2025. For that, Dawn "
                          "and my family are grateful.", ["May of 2025."], "narrator: " + v["text"]))
        voice.append({"id": "08.09", "text": "That September, a bipartisan bill was introduced in Congress, named for "
                                             "her and for Nelson Wells Junior, another American held in China."})
    elif v["id"] == "08.07":
        voice.append(real("08.07", "IN-1", 36.2, 39.5, "Our father died knowing that his little girl was incarcerated.",
                          ["his little girl"], "narrator: " + v["text"]))
    else:
        voice.append(v)
ch["voice"] = voice
for s in ch["shots"]:
    if s["id"] in ("08-01", "08-02", "08-09"):
        s["card"] = True
    if s["id"] == "08-09":                    # his caption carries "May of 2025": the MAY 2025 super would say it twice
        s.pop("type", None)
    if s["id"] == "08-01":                    # M2 is 7.8 s; the shot is now 7.5
        s["src"] = 0.3
    if s["id"] == "08-03":                    # M3 is 5.8 s: it takes the police years, not the whole second half
        s.update(at="08.01+13.3", card=True)
    if s["id"] == "08-10":
        s["at"] = "08.09"
    if s["id"] == "08-11":
        s["at"] = "08.09@0.5"
    if s["id"] == "08-16":                    # his face, the commission's angle, between the empty chair and its render
        sfx = s.get("sfx")
        s.clear()
        s.update({"id": "08-16", "at": "08.07", "clip": "IN-1", "sync": "08.07", "crop": [230, 45, 720],
                  "crop1": [250, 55, 680], "card": {"maxw": 700}, "freeze": "08.07$+0.25",
                  "row": "Tim at the 2026 hearing (the commission's feed): 'Our father died knowing that his little "
                         "girl was incarcerated.' The frame holds on his full stop (he speaks again 1.4 s later)"})
        if sfx:
            s["sfx"] = sfx

# --- 1c. chapter 09
ch = chs["09"]
voice = []
for v in ch["voice"]:
    if v["id"] == "09.02":
        voice.append(real("09.02", "IN-23", 111.45, 127.35,
                          "Dawn has received more visits. Those visits have lifted her spirits. She is now able to have "
                          "a few books. To some people, those things may seem small, but to Dawn, they are huge. They "
                          "matter.", ["a few books.", "huge."], "narrator: " + v["text"]))
        voice.append({"id": "09.h2a", "hold": 0.5, "note": "a breath between his two passages"})
    elif v["id"] == "09.03":
        voice.append(real("09.03", "IN-23", 137.8, 169.55,
                          "Dawn has deteriorated. There is really no other way to say it. I visited her in July of this "
                          "year and I did not recognize her. Not the sister I remember from my visit in 2024. She has "
                          "aged dramatically. Her posture is that of someone much older. She is slumped over. She is "
                          "frail. Her teeth have yellowed and shifted. Her hair is much grayer than it was two years ago.",
                          ["deteriorated.", "I did not recognize her.", "frail."], "narrator: " + v["text"]))
    elif v["id"] == "09.05":
        voice.append(real("09.Q", "IN-23", 199.0, 223.3,
                          "She keeps asking me the same question. When? She wants a date. A date when she will be "
                          "released. And I have to tell her, I don't know. I don't have a date. I can't give you a date. "
                          "And when I tell her that, she becomes angry. She tells me that all this has done is fill her "
                          "head with false hopes.", ["When?", "false hopes."],
                          "narrator, holds and typed lines: 09.05 'But there was one thing she kept coming back to.', "
                          "09.h1 'When?' typed, 09.06 'She wants a date.', 09.h1b his written lines typed, 09.h2, 09.07"))
    elif v["id"] in ("09.h1", "09.06", "09.h1b", "09.h2", "09.07"):
        continue
    else:
        voice.append(v)
ch["voice"] = voice

old = {s["id"]: s for s in ch["shots"]}
shots = []
for s in ch["shots"]:
    sid = s["id"]
    if sid == "09-02":
        shots += [ntd("09-02a", "09.02", "09.02", W, W1, "Tim at the 2026 hearing, NTD's angle, Nelson Wells Sr. beside "
                                                         "him: the visits"),
                  {"id": "09-02b", "at": "09.02+4.6", "clip": "R-M7", "src": 0.0, "crop": [0.0, 0.0, 1920.0],
                   "grade": "none", "card": True, "row": "'She is now able to have a few books': Dawn on her bunk"},
                  ntd("09-02c", "09.02+10.3", "09.02", T, T1, "'but to Dawn, they are huge. They matter.'")]
    elif sid == "09-03":
        shots += [plate("09-03a", "09.03", "visiting_room/glass", card=True,
                        row="'Dawn has deteriorated': her side of the glass"),
                  {**s, "at": "09.03+5.1", "card": True, "row": "'I did not recognize her': him at the glass"},
                  ntd("09-03b", "09.03+10.3", "09.03", T, T1, "'Not the sister I remember from my visit in 2024'")]
    elif sid == "09-04":
        shots += [plate("09-04", "09.03+14.3", "void_stage/dawn_close", move="drift", card=True,
                        row="'She has aged dramatically. Her posture is that of someone much older.'"),
                  plate("09-04a", "09.03+20.6", "void_stage/dawn_high", card=True,
                        row="'She is slumped over. She is frail.'"),
                  ntd("09-04b", "09.03+25.7", "09.03", W, W1, "'Her hair is much grayer than it was two years ago'")]
    elif sid == "09-07":
        shots.append({**s, "at": "09.Q", "card": True})
    elif sid == "09-08":
        shots.append(ntd("09-08", "09.Q+3.3", "09.Q", T, T1, "'When?' His face as he says it; Wells Sr. beside him "
                                                             "wipes his eyes"))
    elif sid == "09-09":
        continue
    elif sid == "09-10":
        shots.append({**s, "at": "09.Q+8.7", "src": 2.7, "card": True})       # M1 is 8.8 s
        shots.append(ntd("09-11b", "09.Q+14.8", "09.Q", W, W1, "'And when I tell her that, she becomes angry'"))
    elif sid == "09-11":
        shots.append({**s, "at": "09.Q+17.55", "card": True})   # 09-11b ends before NTD's damaged group at 216.63 s
    else:
        shots.append(s)
ch["shots"] = shots

# the score: SC09a now ends hard on the narrator's last line before the passage, so his voice comes in on the room
for cue in cut["sound"]["score"]:
    if cue["id"] == "SC09a":
        cue["to"] = "09.04$"
        cue["why"] = "Tim goes back; September; hard out before 'She keeps asking me the same question'"
cut["sound"]["tick_inst_shots"] = [x for x in cut["sound"]["tick_inst_shots"] if x not in ("09-08", "09-09")]

(ROOT / "design/edit/cut_v3_4.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("cut_v3_4.json:", sum(len(c["shots"]) for c in cut["chapters"]), "shots")
