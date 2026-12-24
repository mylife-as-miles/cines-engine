"""Builds design/shotplan_v2.json and design/SHOTPLAN_V2.md for 521 Days Missing V2 from one shot list.

    python3 gen.py ROOT WORDS.json

Timing: the measured V2 voice (audio/vo/scratch/v2/lines.json: speech and pause per line). Cuts land on words, found in
WORDS.json (faster-whisper word starts, analysis only); a cut sits 0.04 s before its word. If a word is not found, the
cut falls back to the word's character offset in the line (reported). Where lines.json is missing, durations come from
2.6 words/s.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
WORDS = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and Path(sys.argv[2]).exists() else {}
VOICE = "audio/vo/scratch/v2/lines.json"
HEAD, TAIL = 1.0, 0.2
HOLDS = {"01.04": 1.2, "06.04": 1.0}
LEAD = 0.04

# ------------------------------------------------------------------------------------------------ the voice
# the current text and pauses (the author's approved wordings) are in lines_in.json; a recorded take counts only while
# its text is the current text. A line whose take is missing or out of date is timed from the voice's own measured rate
# (characters per second over the lines whose take is current) and its cuts fall by character offset.
LIN = {f"{l['chapter']}.{int(l['index']):02d}": l for l in json.load(open(ROOT / "design/script/v2/lines_in.json"))}
vpath = ROOT / VOICE
TAKES = {}
if vpath.exists():
    TAKES = {f"{l['chapter']}.{int(l['index']):02d}": l for l in json.load(open(vpath))}
cur = [k for k in LIN if k in TAKES and TAKES[k]["text"] == LIN[k]["text"]]
CPS = (sum(len(LIN[k]["text"]) for k in cur) / sum(float(TAKES[k]["duration"]) for k in cur)) if cur else None
LINES, TIMING = {}, {}
for k, l in LIN.items():
    if k in cur:
        sp, how = float(TAKES[k]["duration"]), "measured"
    elif CPS:
        sp, how = round(len(l["text"]) / CPS, 2), "estimated (re-record pending)"
        WORDS.pop(k, None)
    else:
        sp, how = round(len(l["text"].split()) / 2.6, 2), "2.6 words/s"
        WORDS.pop(k, None)
    LINES[k] = {"text": l["text"], "speech": sp, "pause": float(l.get("pause_after", 0.45)), "words": len(l["text"].split())}
    TIMING[k] = how
ORDER = sorted(LINES)
CLOCK, t = {}, HEAD
for k in ORDER:
    L = LINES[k]
    CLOCK[k] = t
    t += L["speech"] + L["pause"] + HOLDS.get(k, 0.0)
RUNTIME = t + TAIL


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


FALLBACK = []


def word_time(line, phrase):
    """Seconds into the line where `phrase` (its first word; "word#2" for the second occurrence) starts."""
    first, _, occ = phrase.split()[0].partition("#")
    occ = int(occ or 1)
    ws = WORDS.get(line, {}).get("words", [])
    n = 0
    for w, a, b in ws:
        if norm(w) == norm(first):
            n += 1
            if n == occ:
                return max(0.0, a - LEAD)
    # fallback: character offset of the phrase in the script text
    text = LINES[line]["text"]
    m = re.search(r"\b" + re.escape(first.lower()) + r"\b", text.lower())
    i = m.start() if m else -1
    FALLBACK.append(f"{line}: '{phrase}' by character offset")
    return max(0.0, (i / max(1, len(text))) * LINES[line]["speech"] - LEAD) if i >= 0 else 0.0


def resolve_at(line, at):
    sp = LINES[line]["speech"]
    if at is None:
        return 0.0
    if isinstance(at, (int, float)):
        return float(at) * sp
    if isinstance(at, str) and at.startswith("end"):
        return sp + float(at[3:] or 0)
    return word_time(line, at)


# ------------------------------------------------------------------------------------------------ the shot list
SHOTS = []


def S(line, at, kind, stage=None, cam=None, dial=None, gfx=None, over=None, see="", move="static", words=None,
      hero=False, note=None, motif=None):
    SHOTS.append(dict(line=line, at=at, kind=kind, stage=stage, cam=cam, dial=dial or {}, gfx=gfx, over=over, see=see,
                      move=move, words=words, hero=hero, note=note))


def V(line, phrase):
    """A type parameter on the voice clock: the start of `phrase` in `line`."""
    return {"at": f"{line}@{resolve_at(line, phrase) / LINES[line]['speech']:.4f}"}


NIGHT0 = {"TIME": "night", "AMBER": "0"}
NIGHT1 = {"TIME": "night", "AMBER": "1"}

# ---- 01 The Call --------------------------------------------------------------------------------------------------
S("01.01", -HEAD, "3d", "lake_town", "porch", {"TIME": "night"}, "counter", "frame",
  "The family's porch in Utah at night from the front walk: the porch lamp on, cold white; the door shut; nobody. "
  "521 DAYS rises in the dark sky above the roofline as the voice starts.",
  "push 3%", {"mode": "counter", "to": 521, "unit": "DAYS", "enter": "rise", "t0": V("01.01", "A"), "pos": "c"},
  True, "The film's first image. 521 DAYS rises with the first words (V2's producer note) and holds through 'for 521 "
  "days'. It sits over Utah, the place she was missing from, not over the Oregon house, so the number reads as time "
  "missing and never as a length of confinement (V2's publication check).")
S("01.01", "She", "3d", "game_table", "pair", None, None, None,
  "Two plain pawns face each other across the table's edge in a pool of cold light; one pawn's rim catches the "
  "amber of the signal.", "push 2%", None, False,
  "The promise ('found help ... playing Among Us') is paid by 8.6 s. No game art: the original table and pawns.")
S("01.02", None, "3d", "call_room", "wide", None, "supers", "frame",
  "The dark federal meeting room: one lit island at an open laptop, three statue agents as rim-lit shapes.",
  "push 3%", "NOVEMBER 1, 2026", False, "The date rises on the dark wall.")
S("01.02", "listened", "3d", "call_room", "listen", None, None, None,
  "Closer: two agents leaning in at the laptop, one by the blinds; the laptop's face a plain soft glow.",
  "push 2%", None, False, "No call window and no FBI interface (V2's producer note).")
S("01.02", "The#2", "3d", "basement_room", "call", None, None, None,
  "Her end of the call: a small hooded figure seen from behind, sitting on a concrete floor, the phone propped "
  "against a low crate with its back to the camera; its amber glow on the rim of the hood. Nothing of the screen is seen.",
  "push 2%", None, False, "The survivor from behind only. No screen content, no chat, no interface.")
S("01.02", "mother", "3d", "gamer_room", "parent_call", None, None, None,
  "The other end: the other player's mother at a kitchen table, from behind, holding a phone up in both hands; "
  "the phone hidden by her head; its amber spill on the edge of her hair.",
  "drift left 2%", None, False, "The other player is never shown.")
S("01.03", None, "3d", "game_table", "two", None, None, None,
  "The two pawns at their two places on the long table, far apart in the dark.", "push 3%")
S("01.03", "get", "3d", "relay_void", "line_1101", None, None, None,
  "The void: the slab phone, the headset and the laptop lit in their pools, the third pool (the household phone) "
  "dark, the amber floor line broken after it.", "drift left 2%", None, False,
  "Holds through 'To follow it, you need to know'. The missing middle link is the question.")
S("01.04", "her", "3d", "relay_void", "phones", {"PHONES": "00"}, None, None,
  "Two phones stand upright side by side, backlit by one column of haze: two black silhouettes with thin cold rims.",
  "static", None, True, "Cut on 'her phones'. Locked off so the next shot registers.")
S("01.04", "end+0.75", "3d", "relay_void", "phones", {"PHONES": "01"}, None, None,
  "The same frame: the second phone's screen lights amber; the first stays dark.", "static", None, True,
  "A straight cut between two registered renders inside the pause (V2: 'keep the first dark when the second lights "
  "up'). The 1.2 s hold after the line lets it sit. No sound on the light.")

# ---- 02 Goodnight -------------------------------------------------------------------------------------------------
S("02.01", None, "3d", "lake_town", "street", {"TIME": "night"}, None, None,
  "A quiet residential street in a small Utah town at night, porch lights, mountains as a dark line; no lake, "
  "no sign, no house number; the dark sky at top left kept plain for the chapter block.", "drift left 2%",
  None, False, "Chapter 2's title block (GOODNIGHT / MAY 29, 2025 / UTAH) rises here. No town is named (V2 names "
  "none).")
S("02.01", "sent", "3d", "lake_town", "window", {"TIME": "night"}, None, None,
  "The family house from the street: one upstairs window lit, the porch lamp cold white.", "push 3%")
S("02.02", None, "3d", "girl_room", "wide", {"TIME": "dusk", "JACKET": "0"}, None, None,
  "Her room at the end of dusk: the desk lamp on, the bed, the chair with nothing on it; nobody.", "push 2%",
  None, False, "The quote is heard in the narrator's voice only and never typed (typed, it would read as a "
  "recreated message). Source note: verify it against Dateline or paraphrase.")
S("02.03", None, "3d", "relay_void", "phone_one", {"PHONE1": "on"}, "story_type", "frame",
  "The first phone alone in its pool, upright, edge-on to us, its glow amber; nothing on its face can be read.",
  "push 2%", {"mode": "story", "w": "9:44 PM", "t0": V("02.03", "944"), "pos": "c"}, False,
  "9:44 PM rises on 'Nine forty-four'. Holds into 02.04 until 'shut off'.")
S("02.04", "shut", "3d", "relay_void", "phone_one", {"PHONE1": "off"}, "story_type", "frame",
  "The same frame: the phone is dark.", "push 2%",
  {"mode": "story", "w": "10:37 PM", "t0": V("02.04", "10"), "pos": "c"}, False,
  "A straight cut on 'shut off' between registered renders (the light goes out on the cut). 10:37 PM rises on "
  "'ten thirty-seven'.")
S("02.04", "data", "3d", "girl_room", "cable", {"TIME": "dusk", "JACKET": "0"}, None, None,
  "A charging cable on the desk beside two books, its end lying loose; no phone.", "push 2%", None, False,
  "'data was used on that line': the line is in use somewhere; the phone is not here. The existing final is used.")
S("02.05", None, "3d", "girl_room", "doorway", {"TIME": "dawn", "PACKED": "1", "JACKET": "0"}, None, None,
  "The room from the doorway in cold first light: the bed made, the lamp off, nobody; the closet stands ajar on "
  "empty hangers, a drawer half open and half empty.", "push 2%", None, False,
  "Holds into 02.06 through 'Some of her things were packed'.")
S("02.06", "Her#2", "3d", "girl_room", "console", {"TIME": "dawn", "JACKET": "0"}, None, None,
  "The low shelf under the screen: a clean rectangle in the dust where a console stood, its cables loose; no brand.",
  "static", None, False, "Xbox is said, never shown.")
S("02.06", "Her#3", "3d", "lake_town", "driveway", {"TIME": "dawn", "CAR": "0"}, None, None,
  "The family driveway at dawn: a dark jacket lying on the concrete; nobody; the street empty.", "static", None, True,
  "Locked off so the next shot registers.")
S("02.07", None, "3d", "lake_town", "driveway", {"TIME": "dawn", "CAR": "1"}, None, None,
  "The same frame: a plain unmarked sheriff's SUV now at the kerb, its light bar dark, nobody in sight.", "static",
  None, False, "A straight cut between registered renders: 'A deputy went straight to the house'.")
S("02.07", "His", "3d", "lake_town", "drone", {"TIME": "dawn"}, None, None,
  "High over the town's roofs and the canyon mouth at dawn: a small plain quadcopter crosses the frame, one cold white "
  "strobe; the lake out of frame.", "drift left 3%")
S("02.08", None, "3d", "relay_void", "phone_one", {"PHONE1": "off"}, None, None,
  "The first phone dark in its pool.", "push 3%")
S("02.08", "girl", "3d", "girl_room", "window", {"TIME": "dawn", "JACKET": "0"}, None, None,
  "Her window from inside at dawn: the cold light coming in over the empty desk.", "push 2%", None, False,
  "Holds through the 1.2 s pause; the chapter ends on the empty room.")

# ---- 03 Beyond Utah -----------------------------------------------------------------------------------------------
S("03.01", None, "doc", "evidence_table", "page", None, "records:doj_intro", "page",
  "The Justice Department release typeset on the evidence table under a cold lamp; its first paragraph legible, "
  "nothing marked.", "push 2%", None, False, "Soft until the page text is verified. Never a mark under the name.")
S("03.01", "His", "3d", "house_exterior", "road_far", NIGHT0, None, None,
  "The house in Huntington far off down an empty road at night; every window dark.", "push 2%", None, False,
  "He is never a figure: the house stands for him.")
S("03.01", "He#1", "map", None, None, None, "map:broad", "full",
  "The broad map: Utah and eastern Oregon (Idaho between), thin cold borders, UTAH and OREGON in light capitals; "
  "a cold point appears in eastern Oregon with HUNTINGTON beside it.", "push 2%", None, False,
  "V2: 'Show Utah and eastern Oregon on a broad map.' No Utah town, no street, no route.")
S("03.02", None, "map", None, None, None, "map:broad_wide", "full",
  "The map pulls back to hold both states whole; Utah's fill brightens slightly on 'to Utah'. No line is drawn.",
  "pull back 4%", None, False, "'Omit ... any speculative route': nothing joins the two places.")
S("03.02", "On", "3d", "canyon_river", "road", None, None, None,
  "A canyon road along a river at night, no vehicle, the water a dark sheen below the guardrail.", "drift left 2%")
S("03.02", "he#1", "3d", "canyon_river", "water_close", None, None, None,
  "Close under the moving surface: a dark phone resting among stones, its screen black.", "push 2%", None, True,
  "The first phone, dark: the end of its story.")
S("03.03", None, "3d", "house_exterior", "wide", NIGHT0, None, None,
  "The house in Huntington at night, wide: the long low house, the gravel pad, every window dark.", "push 2%")
S("03.03", "Harmel", "3d", "house_exterior", "door", {"TIME": "night"}, None, None,
  "The front door, shut, under a dead porch light.", "push 2%")
S("03.04", None, "3d", "house_exterior", "window", NIGHT0, None, None,
  "The small basement window at ground level, dark, frost on the sill.", "static", None, False,
  "Hard line. Locked off; nothing changes on the words; room tone only.")
S("03.04", "She", "3d", "basement_room", "wall", None, None, None,
  "An empty basement corner: a thin blanket on the concrete floor against a bare wall; cold light from the high "
  "window; no figure, no other object.", "static", None, False,
  "V2's 'sleeping up against a wall' shown only as an empty place (task rule). Holds through the 1.2 s pause.")

# ---- 04 A Year ----------------------------------------------------------------------------------------------------
S("04.01", None, "gfx", None, None, None, "calendar:aug", "full",
  "A plain paper wall-calendar page, AUGUST 2025, the days so far crossed in thin pencil.", "push 2%")
S("04.01", "the#1", "doc", "evidence_table", "page", None, "records:fbi_aug", "page",
  "The release's line about the FBI's Salt Lake City office; a pale cold line draws under it as it is spoken.",
  "push 2%")
S("04.02", None, "gfx", None, None, None, "calendar:flip", "full",
  "The pages turn, September to December 2025, and settle on DECEMBER.", "static", None, False,
  "PLAN from 2025-09 to 2025-12.")
S("04.03", None, "gfx", None, None, None, "calendar:flip2", "full",
  "The pages turn faster, January to May 2026, and land on MAY 2026.", "static", None, False,
  "PLAN from 2026-01 to 2026-05, quicker per page.")
S("04.04", None, "3d", "lake_town", "vigil", {"TIME": "night"}, None, None,
  "Night: candles in glass jars and laid flowers along a low wall and on the ground; the flames pale, near white; "
  "no people, no photograph, no poster, no name.", "push 2%", None, False,
  "The candle flames are not amber (amber is the signal only).")
S("04.04", "A#2", "3d", "girl_room", "wide", {"TIME": "dusk", "JACKET": "0"}, None, None,
  "Her room again at dusk, the desk lamp on, exactly as on the night of the text.", "push 2%", None, False,
  "The same frame as 02.02: a year on, nothing has moved.")
S("04.04", "Every", "3d", "lake_town", "porch", {"TIME": "night"}, None, None,
  "The family's porch at night, the first image of the film: the lamp still on, the door shut, nobody.", "static",
  None, False, "A return to the film's first frame, locked off: a year of the light left on.")
S("04.05", None, "gfx", None, None, None, "articles:coverage", "full",
  "News coverage of her disappearance as plain typeset article text on the dark ground, several articles overlapping: "
  "no masthead, logo or byline; names, photos and the town masked by soft in-place blur.", "drift left 2%",
  None, False, "Text from real coverage published before October 2026, shown with its real date.")
S("04.05", "Right", "gfx", None, None, None, "articles:minute", "full",
  "Closer on one article: a pale cold line draws under the time, 9:44 p.m., in its text.", "push 3%", None, False,
  "Holds through the 1.2 s pause.")

# ---- 05 The Second Phone ------------------------------------------------------------------------------------------
S("05.01", None, "3d", "house_exterior", "wide", NIGHT0, None, None,
  "The Huntington house at night, every window dark, the sky above the roof plain.", "push 2%", None, False,
  "Chapter 3's title (THE ARTICLES) rises here.")
S("05.01", "Harmel", "3d", "relay_void", "phones", {"PHONES": "00"}, None, None,
  "The two phone silhouettes from the open, both dark.", "static", None, False, "The second phone arrives.")
S("05.02", None, "gfx", "basement_room", "phone", {"PHONE": "on"}, "phone_status:noservice", "screen",
  "A plain slab phone on a blanket on the concrete; its screen shows only a no-service glyph with empty bars.",
  "push 2%", None, False, "Glyph only, no words, no brand, no clock.")
S("05.02", "To", "gfx", "basement_room", "phone", {"PHONE": "on"}, "phone_status:connected", "screen",
  "The same phone: the Wi-Fi mark lights amber; the spill warms the blanket.", "push 2%")
S("05.03", None, "gfx", None, None, None, "phone_status:paths", "full",
  "Wordless: a grey dashed line toward a tower glyph stops short; amber arcs rise off the phone and leave the frame.",
  "static")
S("05.03", "We", "3d", "basement_room", "phone", {"PHONE": "dark"}, None, None,
  "The phone on the blanket, its screen black; nobody's hand near it.", "static")
S("05.04", None, "3d", "house_exterior", "window", NIGHT1, "supers", "frame",
  "The Huntington house's basement window at ground level at night, now with a faint amber glow behind the glass.",
  "push 2%", "OCTOBER 2026", False, "She is online. The glow is the connection, not a phone: the game is never tied "
  "to the phone on screen (the author's 05.04 wording).")
S("05.04", "playing", "gfx", None, None, None, "lobby:turn", "full",
  "The original plain lobby: ten grey rows of a dot and a blank bar; one dot turns amber.", "static", None, False,
  "No real game art. Holds into 05.05 until 'who's secretly'.")
S("05.05", "who's", "3d", "game_table", "shadow", None, None, None,
  "Pawns around the ring; a long wrong shadow falls from one of them.", "push 2%")
S("05.05", "To#2", "3d", "game_table", "top", None, None, None,
  "The table from above: the ring of pawns, the gaps between them.", "drift left 2%")
S("05.05", "even", "3d", "game_table", "pair", None, None, None,
  "Two pawns face each other across the table's edge.", "push 2%")
S("05.06", None, "3d", "game_table", "two", None, "table_thread:draw", "frame",
  "The two pawns at their two places; a thin amber thread draws between them in 20 frames.", "static")
S("05.07", None, "gfx", None, None, None, "platform_panel:arrive", "full",
  "The blank unbranded panel of another app: an amber line leaves her lobby row and lands on her entry's dot; nothing "
  "has been written anywhere.", "static", None, False, "Holds through the 1.2 s pause.")

# ---- 06 The Articles ----------------------------------------------------------------------------------------------
S("06.01", None, "gfx", "gamer_room", "screen", None, "platform_panel:held", "screen",
  "A monitor in a dark room (the other family's home, never placed): the blank panel on it, her dot amber.",
  "push 2%", None, False, "'Local reporting on the federal complaint' carries the attribution. Nothing written.")
S("06.01", "She#2", "3d", "house_exterior", "wide", NIGHT1, None, None,
  "The Huntington house at night: now one faint amber glow at the basement window.", "push 2%")
S("06.01", "and#1", "3d", "house_exterior", "door", {"TIME": "night"}, None, None,
  "The shut front door.", "push 2%")
S("06.02", None, "3d", "gamer_room", "table", None, None, None,
  "The other family's kitchen table at night, nobody at it: a phone lying face down, a thin amber glow escaping at "
  "its edges onto the wood.", "push 2%", None, False,
  "'with the family': the articles arrive at the household, never with a child. Nothing on the phone is seen.")
S("06.03", None, "gfx", None, None, None, "articles:read", "full",
  "One article: pale marks draw under 'fifteen-year-old', 'missing' and 'Utah'; the town masked.", "push 2%")
S("06.04", None, "gfx", None, None, None, "articles:date", "full",
  "The same article held: its dateline. In the hold the date sinks and OCTOBER 2026 rises in its place.", "static",
  None, True, "V2: 'Hold for two beats' (the 1.6 s pause plus a 1.0 s hold); 'Let the date on the article give way "
  "to October 2026' (the turn starts 0.5 s after the line).")
S("06.05", None, "3d", "gamer_room", "parent", None, None, None,
  "The other player's mother standing in a hallway, from behind, a phone to her ear.", "push 2%")
S("06.05", "She", "3d", "relay_void", "line_1110", None, None, None,
  "The void: phone, headset and household phone lit, the amber line joining them; the laptop dark.", "static")
S("06.05", "the#3", "3d", "relay_void", "line_1111", None, None, None,
  "The same frame: the laptop's pool lights; the line runs to all four.", "static", None, False,
  "A straight cut between registered renders on 'the FBI'.")
S("06.05", "On", "3d", "call_room", "speaker", None, "speaker_light:turn", "frame",
  "Close on the conference speaker in the dark room; its small light turns from cold white to amber.", "push 2%",
  None, False, "No date super here: the narration says it, and chapter 4's title follows 7 s later.")
S("06.05", "about", "map", None, None, None, "map:broad_zone", "full",
  "The broad map: a soft cold zone settles over eastern Oregon; no pin, no ruler.", "push 2%", None, False,
  "V2 variant of the zone: no Utah town, no ruler. Holds through the 1.2 s pause.")

# ---- 07 On Camera -------------------------------------------------------------------------------------------------
S("07.01", None, "3d", "call_room", "wide", None, None, None,
  "The meeting room: three agents in the dark around the lit laptop; the dark wall at top left plain.", "push 2%",
  None, False, "Chapter 4's title (NOVEMBER FIRST) rises here. Holds the whole line.")
S("07.02", None, "gfx", None, None, None, "lobby:cold", "full",
  "The lobby, every row cold: any of them.", "static")
S("07.03", None, "3d", "gamer_room", "parent_call", None, None, None,
  "The other mother from behind at the kitchen table, the phone held up.", "push 2%")
S("07.03", "She", "3d", "basement_room", "call", None, None, None,
  "Her end: the small figure from behind, the propped phone's back to us, the amber on her hood.", "push 2%")
S("07.03", "while", "3d", "call_room", "listen", None, None, None,
  "Agents leaning in at the laptop, one by the blinds; the laptop face a plain soft glow.", "push 2%", None, False,
  "No call window, no interface (V2: 'No invented ... FBI interface').")
S("07.04", None, "3d", "basement_room", "call_wide", None, None, None,
  "Wider on her end: the small figure on the floor, the propped phone, the bare room around her.", "push 2%")
S("07.04", "She#1", "3d", "desert_road", "night_away", {"TIME": "night"}, None, None,
  "A desert highway at night: a pair of tail-lights far off, going away.", "static")
S("07.04", "She#2", "3d", "house_exterior", "window", NIGHT1, None, None,
  "The basement window at ground level with its faint amber glow.", "static", None, False,
  "Locked off on 'what had happened to her there'.")
S("07.05", None, "3d", "call_room", "over", None, None, None,
  "Over the agents' shoulders to the laptop: its face a soft plain glow, nothing composited.", "push 2%", None,
  False, "'According to reporting on the complaint' carries the attribution.")
S("07.06", None, "3d", "basement_room", "call", None, None, None,
  "Her end of the call again, the phone's back to us; nothing in frame changes.", "static", None, False,
  "Hard line. Locked off; no knife, nothing blade-shaped or pen-like anywhere in frame; room tone only.")
S("07.07", None, "gfx", None, None, None, "split_frame:ends", "full",
  "The two ends of the call side by side: the other mother from behind at her table, and the girl from behind on the "
  "floor; both lit; held.", "static", None, True,
  "V2: 'Hold on the two ends of the call. Do not recreate private images.' No pulse, no screen content; holds "
  "through the 1.2 s pause.")

# ---- 08 November First --------------------------------------------------------------------------------------------
S("08.01", None, "3d", "map_table", "string_low", {"STRING": "cold"}, None, None,
  "Low across a paper map on a table, no town names printed: a string between two pins, cold.", "static", None,
  True, "Locked off so the next shot registers.")
S("08.01", "police", "3d", "map_table", "string_low", {"STRING": "amber"}, None, None,
  "The same frame: the string carries the amber.", "static", None, False,
  "A straight cut between registered renders: the information crosses to Oregon.")
S("08.02", None, "3d", "desert_road", "day_response", {"TIME": "afternoon"}, None, None,
  "Afternoon on the desert highway: patrol vehicles, unmarked and generic, light bars dark, moving fast toward us.",
  "push 2%")
S("08.03", None, "3d", "house_exterior", "door", {"TIME": "afternoon"}, None, None,
  "The same front door by afternoon: standing open on a dim hall; nobody.", "static", None, True,
  "V2: 'Let the room go quiet.' Held through the 2.0 s pause. The first daylight at the house.")
S("08.04", None, "gfx", None, None, None, "day_grid:found", "full",
  "521 small cold squares, one per day, grouped by month; the last one fills on 'seventeen now'; 521 beside it.",
  "pull back 3%", None, False, "Elapsed days since 29 May 2025, not a length of confinement.")
S("08.04", "Oregon", "3d", "house_exterior", "wide", {"TIME": "afternoon"}, None, None,
  "The house by afternoon, wide, quiet; nobody in sight.", "push 2%", None, False,
  "Nothing of the custody or the care is staged.")
S("08.05", None, "3d", "desert_road", "stop_bar", {"TIME": "stop"}, None, None,
  "Close on a patrol vehicle's dark light bar against the late sky.", "static", None, False,
  "Nothing about where he was before the stop is staged (the author's 08.05 wording).")
S("08.05", "in#1", "3d", "desert_road", "stop", {"TIME": "stop"}, "supers", "frame",
  "The traffic stop on a wide road at the edge of a town: a pickup pulled onto the shoulder, a patrol vehicle behind "
  "it, nobody visible.", "push 2%", "ONTARIO, OREGON", False,
  "The place rises with the shot, as it is spoken. No mileage on screen.")
S("08.06", None, "3d", "courtroom", "wide", None, "card", "frame",
  "A federal courtroom, empty, cold light from tall windows; the legal card rises over its dark wall.", "push 3%",
  {"mode": "card", "date": "NOVEMBER 10, 2026",
   "text": "Indicted on one count: transportation of a minor with intent to engage in criminal sexual activity",
   "t0": 0.3, "pos": "cl"}, True,
  "V2: the date and exact charge on screen alongside the spoken legal line; one shot so the card is never cut under. "
  "Holds through the 1.2 s pause. Verify the wording against the docket.")

# ---- 09 Who Sent It -----------------------------------------------------------------------------------------------
S("09.01", None, "gfx", None, None, None, "articles:return", "full",
  "Back to the article layout from chapter 06: the articles cold, every identifying detail masked.", "push 2%",
  None, False, "V2: 'Return to the article layout from chapter six.'")
S("09.02", None, "gfx", None, None, None, "articles:one", "full",
  "One article alone.", "static")
S("09.02", "they're", "gfx", None, None, None, "articles:share", "full",
  "Cold lines go out from it to many small points across the ground.", "pull back 4%")
S("09.03", None, "gfx", None, None, None, "articles:reach", "full",
  "One of the lines turns amber and runs to one point; the others stay cold. The point is a plain cold-white mark "
  "for a household, never a person or an avatar.", "push 2%", None, False, "'reached the family of a young player'.")
S("09.04", None, "gfx", None, None, None, "articles:sender", "full",
  "The amber line traced back from that point to its source: her amber dot; the dateline reads OCTOBER 2026.",
  "push 2%", None, True)
S("09.04", "end+0.2", "gfx", None, None, None, "black", "full",
  "Black.", "static", None, True,
  "V2's own direction: 'Cut to black. Hold three seconds. No spoken sign-off.' A straight cut, the only black in the "
  "film, held 3.0 s to the end.")

# ------------------------------------------------------------------------------------------------ timing
for s in SHOTS:
    s["abs"] = CLOCK[s["line"]] + (s["at"] if isinstance(s["at"], (int, float)) and s["at"] < 0 else
                                   resolve_at(s["line"], s["at"]))
for a, b in zip(SHOTS, SHOTS[1:]):
    if b["abs"] <= a["abs"]:
        raise SystemExit(f"order: {a['line']} {a['at']} >= {b['line']} {b['at']}")
ids, n_in = [], {}
for s in SHOTS:
    ch = s["line"][:2]
    n_in[ch] = n_in.get(ch, 0) + 1
    s["id"] = f"v2-{ch}-{n_in[ch]:02d}"
for i, s in enumerate(SHOTS):
    end = SHOTS[i + 1]["abs"] if i + 1 < len(SHOTS) else RUNTIME
    s["end"] = end
    sp = LINES[s["line"]]["speech"]
    s["from"] = round((s["abs"] - CLOCK[s["line"]]) / sp, 4)
    s["to"] = round((end - CLOCK[s["line"]]) / sp, 4)
    s["secs"] = round(end - s["abs"], 2)

# lines covered: every line has speech under some shot
for k in ORDER:
    a, b = CLOCK[k], CLOCK[k] + LINES[k]["speech"]
    if not any(s["abs"] < b and s["end"] > a for s in SHOTS):
        raise SystemExit(f"line {k} not covered")


def clean(s):
    return {k: s[k] for k in ("id", "line", "from", "to", "kind", "stage", "cam", "dial", "gfx", "over", "see", "move",
                              "words", "hero", "note")}


def fmt_t(x):
    m, sec = divmod(x, 60)
    return f"{int(m)}:{sec:05.2f}"


# chapter titles from the script
TITLES = {"01": "The Call", "02": "Goodnight", "03": "Beyond Utah", "04": "A Year", "05": "The Second Phone",
          "06": "The Articles", "07": "On Camera", "08": "November First", "09": "Who Sent It"}

json.dump({"SHOTS": SHOTS, "CLOCK": CLOCK, "LINES": LINES, "RUNTIME": RUNTIME, "TIMING": TIMING,
           "FALLBACK": FALLBACK, "TITLES": TITLES, "HEAD": HEAD, "TAIL": TAIL, "HOLDS": HOLDS},
          open(Path(__file__).parent / "shots_resolved.json", "w"), indent=1, ensure_ascii=False, default=str)
print(len(SHOTS), "shots", fmt_t(RUNTIME), "runtime;", "fallbacks:", FALLBACK)
secs = [s["secs"] for s in SHOTS]
print("mean", round(sum(secs) / len(secs), 2), "min", min(secs), "max", max(secs))
for s in SHOTS:
    flag = " SHORT" if s["secs"] < 2.0 else (" LONG" if s["secs"] > 6.0 else "")
    print(s["id"], s["line"], fmt_t(s["abs"]), s["secs"], f"{s['stage']}.{s['cam']}" if s["stage"] else s["gfx"], flag)
