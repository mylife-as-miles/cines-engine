"""Writes design/shotplan_v2.json and design/SHOTPLAN_V2.md from shots_resolved.json (made by gen.py).

    python3 emit.py ROOT
"""
import json, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
HERE = Path(__file__).parent
R = json.load(open(HERE / "shots_resolved.json"))
SHOTS, CLOCK, LINES, RUNTIME, TIMING = R["SHOTS"], R["CLOCK"], R["LINES"], R["RUNTIME"], R["TIMING"]
HEAD, TAIL, HOLDS = R["HEAD"], R["TAIL"], R["HOLDS"]
TYPE_GFX = {"supers", "counter", "story_type", "card"}


def fmt_t(x):
    m, s = divmod(max(0.0, x), 60)
    return f"{int(m)}:{s:04.1f}"


# ------------------------------------------------------------------------------------------------ the four chapters
PARTS = [
    {"chapter": "1", "title": "The call", "sections": ["01"], "super": None,
     "note": "Cold open, V2 section 01. No chapter card."},
    {"chapter": "2", "title": "Goodnight", "sections": ["02", "03", "04"],
     "super": {"text": "GOODNIGHT / MAY 29, 2025 / UTAH", "on_shot": "v2-02-01", "pos": "tl"},
     "note": "Sections 02-04. The title block rises over lake_town.street; 02->03 and 03->04 play straight through."},
    {"chapter": "3", "title": "The articles", "sections": ["05", "06"],
     "super": {"text": "THE ARTICLES", "on_shot": "v2-05-01", "pos": "tl"},
     "note": "Sections 05-06. The title rises over house_exterior.wide; 05->06 plays straight through."},
    {"chapter": "4", "title": "November first", "sections": ["07", "08", "09"],
     "super": {"text": "NOVEMBER FIRST", "on_shot": "v2-07-01", "pos": "tl"},
     "note": "Sections 07-09. The title rises over call_room.wide; 07->08 and 08->09 play straight through."},
]
SECTION_NAMES = {"01": "The call", "02": "Goodnight", "03": "Beyond Utah", "04": "A year", "05": "The second phone",
                 "06": "The articles", "07": "On camera", "08": "November first", "09": "Who sent it"}


# ------------------------------------------------------------------------------------------------ plates and status
def plate_name(st, cam, d):
    d = d or {}
    if st == "house_exterior":
        if cam == "door":
            return f"door_{d['TIME']}"
        if d.get("TIME") == "afternoon":
            return f"{cam}_afternoon"
        return f"{cam}_amber{d.get('AMBER', '0')}"
    if st == "relay_void":
        if cam == "phones":
            return f"phones_{d['PHONES']}"
        if cam == "phone_one":
            return f"phone_one_{d['PHONE1']}"
        return cam
    if st == "lake_town":
        if cam == "driveway":
            return f"driveway_dawn_car{d['CAR']}"
        return f"{cam}_{d['TIME']}"
    if st == "girl_room":
        if cam == "cable":
            return "cable"
        return f"{cam}_{d['TIME']}" + ("_packed" if d.get("PACKED") == "1" else "")
    if st == "basement_room" and cam == "phone":
        return f"phone_{d['PHONE']}"
    if st == "map_table":
        return f"{cam}_{d['STRING']}"
    return cam


GFX_READY = {"calendar": {"aug", "flip", "flip2"}, "lobby": {"turn", "cold"}, "platform_panel": {"arrive", "held"},
             "phone_status": {"noservice", "connected", "paths"}, "table_thread": {"draw"},
             "speaker_light": {"turn"}, "day_grid": {"found"}}
TYPE_READY = {"super", "counter", "story"}


def gname(s):
    return (s.get("gfx") or "").partition(":")[0]


def wmode(s):
    w = s.get("words")
    return w.get("mode") if isinstance(w, dict) else ("super" if w else None)


PLATES = {}
for s in SHOTS:
    s["plate"] = f"{s['stage']}/final_{plate_name(s['stage'], s['cam'], s['dial'])}" if s.get("stage") else None
    if s["plate"]:
        PLATES[s["id"]] = s["plate"]
    ok = True
    if s["plate"]:
        ok &= (ROOT / "out/stages" / (s["plate"] + ".png")).exists()
    g = s.get("gfx")
    if g and g not in TYPE_GFX:
        name, _, mode = g.partition(":")
        ok &= mode in GFX_READY.get(name, set())
    w = s.get("words")
    if isinstance(w, dict):
        ok &= w.get("mode") in TYPE_READY
    s["ready"] = bool(ok)

KEYS = ("id", "line", "from", "to", "kind", "stage", "cam", "dial", "gfx", "over", "see", "move", "words", "hero",
        "note")


def jshot(s):
    d = {k: s.get(k) for k in KEYS}
    if d["gfx"] in TYPE_GFX:                 # type rides on `words`; a "supers" page would only be dropped by the edit
        d["gfx"], d["over"] = None, None
    return d


def used_by(pred):
    return [s["id"] for s in SHOTS if pred(s)]


# ------------------------------------------------------------------------------------------------ stage requests
STAGE_REQUESTS = [
    {"stage": "relay_void", "cam": "phones", "is_new_stage": False,
     "what": "New camera (01.04, 05.01). Two of the stage's generic slab phones (no logo, no buttons) standing upright "
             "on their short edges on the dark floor about 30 cm apart, square to the camera, backlit by one column of "
             "haze behind them so each reads as a black silhouette with a thin cold rim; the second (right) phone's "
             "screen faces the camera. Low camera at phone height, 50 mm, the pair a little below centre, wide dark "
             "space above (no type sits on this frame). Dial PHONES=00|01: 00 both screens black; 01 the right screen "
             "lit AMBER #FFB24A with a soft amber pool on the floor under it, the left still black. Same seed and "
             "samples, registered to the pixel. Outputs final_phones_00, final_phones_01."},
    {"stage": "relay_void", "cam": "phone_one", "is_new_stage": False,
     "what": "New camera (02.03, 02.04, 02.08). The left phone of `phones` alone in its pool (the other removed), "
             "turned three-quarters edge-on so nothing on its face can be read; the frame's centre kept clear above it "
             "for one line of story type (9:44 PM, 10:37 PM at 104 px). Dial PHONE1=on|off: on, the screen lit AMBER "
             "with a faint amber spill on the floor; off, black glass. Registered. Outputs final_phone_one_on, "
             "final_phone_one_off."},
    {"stage": "lake_town", "cam": "porch, street, window", "is_new_stage": False,
     "what": "Finals at TIME=night for the three existing cameras: final_porch_night (01.01, 04.04: the lamp on cold "
             "white, the door shut, nobody; the sky above the roofline plain and dark for the 521 DAYS counter, centred, "
             "numerals about 210 px), final_street_night (02.01: the dark sky at top left plain for a three-line chapter "
             "block), final_window_night (02.01: the one upstairs window lit). In all three: no lake in frame, no "
             "street sign, house number or readable name; porch lamp cold white, nothing amber."},
    {"stage": "lake_town", "cam": "driveway", "is_new_stage": False,
     "what": "New camera (02.06, 02.07), TIME=dawn. The family house's driveway from the street edge, low (1.2 m), "
             "35 mm: the concrete running up to a closed garage door, the porch at the right edge; a plain dark jacket "
             "(no logo, no text) lying crumpled on the concrete in the lower third. Dial CAR=0|1: 1 adds a plain dark "
             "unmarked SUV at the kerb, frame left, no markings or text, light bar dark, nobody visible in it. "
             "Registered. Outputs final_driveway_dawn_car0, final_driveway_dawn_car1."},
    {"stage": "lake_town", "cam": "vigil", "is_new_stage": False,
     "what": "New camera (04.04), TIME=night. A low brick wall beside a sidewalk (no lake, no water in frame): twenty "
             "to thirty candles in plain glass jars on the wall top and the ground, white and pale flowers laid along its "
             "foot. The flames pale warm-white, held off amber (clamp the flame emission near white; after the grade no "
             "flame may read as the signal's amber); no red flowers. No people, no photograph, no poster, no sign, no "
             "writing on anything. Output final_vigil_night."},
    {"stage": "lake_town", "cam": "drone", "is_new_stage": False,
     "what": "New camera (02.07), TIME=dawn. High and wide over the town's roofs toward the canyon mouth, the lake "
             "behind the camera and out of frame; a small generic grey quadcopter (no logo) crossing mid-left with one "
             "small cold-white strobe lit; nobody readable on the ground. Output final_drone_dawn."},
    {"stage": "girl_room", "cam": "wide, doorway, window, console (cable reused)", "is_new_stage": False,
     "what": "Dials TIME=dusk|dawn (dusk is the current state), PACKED=0|1 and JACKET=0. The jacket comes off the chair "
             "in every render V2 uses (V2 puts it in the driveway); in PACKED=1 the backpack is gone too. Renders: "
             "final_wide_dusk (02.02, 04.04: the current framing with JACKET=0, the desk lamp on; used twice, so "
             "identical); final_doorway_dawn_packed (02.05: cold first light, lamp off, bed made, the closet ajar on "
             "empty hangers, a drawer half open and half empty); final_window_dawn (02.08); final_console_dawn (new "
             "camera, 02.06: the low stand under a dark wall screen with no logo, a clean rectangle in the light dust "
             "where a console stood, an HDMI and a power cable lying loose; no controller, no brand). The existing "
             "final_cable is used as it is (no jacket in its frame)."},
    {"stage": "basement_room", "cam": "phone, call, call_wide, wall", "is_new_stage": True,
     "what": "New stage: the basement of the Huntington house at night. Bare concrete floor and walls, a pipe, one "
             "small high window (the same frosted ground-level window as house_exterior.window) letting in cold light; "
             "a low wooden crate; a thin grey blanket. Nothing that stages harm: no bed, no restraint, no chain, no "
             "lock, nothing blade- or pen-shaped anywhere. Amber only from the phone when it is on. Cameras: "
             "phone (05.02, 05.03): a plain slab phone face up on the folded blanket; screen centre at frame point "
             "(0.50, 0.56) at the same size as the phone in canyon_river.water_close; dial PHONE=dark|on (on: the "
             "screen glowing neutral white for the phone_status composite); same seed; return the screen corners; "
             "outputs final_phone_dark, final_phone_on. call (01.02, 07.03, 07.06): the teen statue, pose sit_floor, "
             "seen from behind and a little to one side, small in frame (no more than a third of its height), hood up, "
             "hands hidden in front of the body, facing the crate with the phone propped on it in portrait, its back to "
             "the camera; the phone's amber on the hood's rim and the crate; output final_call. call_wide (07.04): the "
             "same set from further back and lower, the bare room around her; output final_call_wide. wall (03.04): the "
             "empty corner, the blanket folded flat on the concrete against the bare wall, cold window light, no "
             "figure, no phone, nothing amber; output final_wall. The face check (enlarged) on call and call_wide."},
    {"stage": "call_room", "cam": "wide, listen, over, speaker", "is_new_stage": True,
     "what": "New stage: a dark federal meeting room. A long table, blinds, one open laptop (plain prop, no logo) and "
             "a conference speakerphone; statues agent_a (seated, leaning to the laptop), agent_b (standing, arms "
             "folded), agent_c (by the blinds). The laptop's face is a plain soft glow, faint amber (the live call is "
             "the signal) and never shows anything: no call window, no interface. No pen or blade-shaped object in "
             "the room. Cameras: wide (01.02, 07.01: the lit island in the dark; the wall at top left plain for a "
             "date super and for the chapter title NOVEMBER FIRST); listen (01.02, 07.03: closer on two agents "
             "leaning in); over (07.05: over the agents' shoulders to the laptop's glowing face); speaker (06.05: close "
             "on the speakerphone, its small light lit AMBER and the laptop out of frame so it is the frame's only "
             "amber; speaker_light makes the cold state). Outputs final_wide, final_listen, final_over, final_speaker."},
    {"stage": "gamer_room", "cam": "screen, parent, parent_call, table", "is_new_stage": True,
     "what": "New stage: the other family's home at night, generic and unplaceable (no window views, no regional "
             "detail, no photographs, no names, nothing that places it). Cameras: screen (06.01: a desk and monitor "
             "in a dim room, an empty chair pulled out, nobody; the monitor face glowing neutral white for the "
             "platform_panel composite; return the screen corners); parent (06.05: the parent statue in its existing "
             "pose, standing in a hallway from behind, the slab phone to the ear); parent_call (01.02, 07.03, 07.07 "
             "via split_frame: the parent seated at the kitchen table from behind in the new pose call_hold, a phone "
             "held up in both hands at eye level and hidden by the head; its amber spill on the hair's edge and the "
             "table); table (06.02: the same kitchen table, nobody, a chair pushed back, a phone lying face down with "
             "a thin amber glow at its edges on the wood). The other player is never in any frame. Outputs "
             "final_screen, final_parent, final_parent_call, final_table."},
    {"stage": "map_table", "cam": "string_low", "is_new_stage": False,
     "what": "Finals at STRING=cold|amber (08.01), registered: final_string_low_cold, final_string_low_amber. Check "
             "that no town name, road or route is legible on the printed map."},
    {"stage": "desert_road", "cam": "night_away, day_response, stop, stop_bar", "is_new_stage": False,
     "what": "Finals as rendering now (07.04, 08.02, 08.05). Checks: no markings or text on any vehicle; light bars "
             "dark (no red, no blue); no person in any frame (he is never a figure); stop keeps plain dark sky at top "
             "left for ONTARIO, OREGON."},
    {"stage": "courtroom", "cam": "wide", "is_new_stage": False,
     "what": "Final as rendering now (08.06). A plain dark area left of centre (about x 0.06-0.55, y 0.28-0.72) for "
             "the legal card: a date line and two or three lines of document text; no seal text, flag text or name "
             "plate legible. Held about 8.6 s, so the frame must stand a long look."},
    {"stage": "canyon_river", "cam": "road", "is_new_stage": False,
     "what": "Final as rendering now (03.02): no vehicle in frame. water_close (final exists) is used as it is."},
]
CAST = [
    ("parent", "call_hold", "new", "Seated at a table, from behind, elbows on the table, a slab phone raised in both "
     "hands to eye level and hidden by the head (gamer_room.parent_call). Hand and clipping checks."),
    ("parent", "standing, phone to the ear", "exists", "From behind in a hallway (gamer_room.parent)."),
    ("teen", "sit_floor", "exists", "From behind, hood up, hands hidden, small in frame (basement_room.call, "
     "call_wide). Face check enlarged at both cameras."),
    ("agent_a / agent_b / agent_c", "seated leaning, standing arms folded, by the blinds", "exist", "call_room."),
]

# ------------------------------------------------------------------------------------------------ graphics
GFX = [
    {"name": "counter", "spec": "tools/type.html counter: to=521 unit=DAYS enter=rise, centred over the porch's dark "
     "sky, rising with the first spoken word (t0 on the voice clock) and leaving before the cut. Check that unit "
     "takes DAYS alone.", "pred": lambda s: wmode(s) == "counter"},
    {"name": "supers", "spec": "tools/type.html super: NOVEMBER 1, 2026 (01.02), OCTOBER 2026 (05.04), ONTARIO, "
     "OREGON (08.05); and the three chapter blocks from `chapters` (GOODNIGHT / MAY 29, 2025 / UTAH; THE ARTICLES; "
     "NOVEMBER FIRST), top left over an establishing plate, never on black.",
     "pred": lambda s: wmode(s) == "super" or s["id"] in ("v2-02-01", "v2-05-01", "v2-07-01")},
    {"name": "story_type", "spec": "tools/type.html story: 9:44 PM (02.03) and 10:37 PM (02.04), centred, rising "
     "as each time is spoken (t0 on the voice clock). Cold white, never amber.",
     "pred": lambda s: wmode(s) == "story"},
    {"name": "card", "spec": "NEW mode in tools/type.html: the legal card. Line 1 the date in the key weight "
     "(NOVEMBER 10, 2026); under it the document text in sentence case, regular weight, about 44 px, wrapped in two "
     "or three balanced lines at most 0.45 of the frame's width: 'Indicted on one count: transportation of a minor "
     "with intent to engage in criminal sexual activity'. Rises at t0 like a super, no hairline dash, cold ink, no "
     "label or source line. Held to the end of the shot. Wording from the current script; verify it against the "
     "docket before release.", "pred": lambda s: wmode(s) == "card"},
    {"name": "records", "spec": "gfx/records.html (requested in V1, not built yet): the Justice Department and FBI "
     "releases typeset in IBM Plex Mono from text read on the official pages (design/records/), composited on "
     "evidence_table.page. Modes doj_intro (03.01: the release's opening paragraph, nothing marked) and fbi_aug "
     "(04.01: a pale cold line draws in 10 frames under the sentence about FBI Salt Lake City and August 2025). Never "
     "a mark under the accused's name or an allegation; never her name or initials; soft until the text is verified.",
     "pred": lambda s: gname(s) == "records"},
    {"name": "articles", "spec": "NEW page gfx/articles.html: the article layout that chapters 2, 3 and 4 return "
     "to. Typeset article text built from real published coverage of the disappearance (published before October "
     "2026, its real date shown), set as clean article pages on the film's dark ground: headline in Archivo sentence "
     "case, body in a plain text face, cold ink. No masthead, no logo, no byline, no URL. Every name, photo, "
     "username and search term masked by a soft in-place blur (no bars); the photo slot an empty cold panel; the "
     "town masked; 'Utah', the age and 9:44 p.m. legible. Several articles overlap so it reads as coverage like "
     "this, not one outlet. Amber only on her dot and the line that reaches the family. Modes: coverage (04.05, "
     "several articles, slow drift), minute (04.05, a pale cold line under 9:44 p.m.), read (06.03, pale marks "
     "under the age, 'missing', 'Utah'), date (06.04, the dateline held; PLAN.turn 0.5 s after the line ends: the "
     "date sinks and OCTOBER 2026 rises in its place), return (09.01, the layout again, cold), one (09.02, one "
     "article alone), share (09.02, cold lines out to many small points), reach (09.03, one line turns amber to one "
     "plain point that stands for a household, never a person), sender (09.04, the amber line traced back to her "
     "amber dot; the dateline reads OCTOBER 2026). The description credits the coverage; nothing on screen does.",
     "pred": lambda s: gname(s) == "articles"},
    {"name": "map", "spec": "gfx/map.html, NEW modes on the same projection: broad (03.01: Utah and eastern "
     "Oregon with Idaho between, UTAH and OREGON in light capitals, a cold point in eastern Oregon with HUNTINGTON "
     "beside it; no Utah town, no street, no line), broad_wide (03.02: pulls back to hold both states whole, Utah's "
     "fill brightens slightly on 'to Utah'; no route), broad_zone (06.05: a soft cold zone settles over eastern "
     "Oregon; no [home town] pin, no ruler, no mileage). The V1 modes that draw the [home town] pin or the ruler are "
     "not used.", "pred": lambda s: gname(s) == "map"},
    {"name": "calendar", "spec": "gfx/calendar.html, full surface: aug (04.01), flip with PLAN from 2025-09 to "
     "2025-12 (04.02), flip2 with PLAN from 2026-01 to 2026-05, quicker per page (04.03).",
     "pred": lambda s: gname(s) == "calendar"},
    {"name": "phone_status", "spec": "gfx/phone_status.html: noservice and connected on basement_room.phone's "
     "screen with PLAN.words false (the glyph alone: no NO SERVICE or CONNECTED words), paths full frame (05.03).",
     "pred": lambda s: gname(s) == "phone_status"},
    {"name": "lobby", "spec": "gfx/lobby.html full frame: turn (05.04, her dot turns amber), cold (07.02, every row "
     "cold).", "pred": lambda s: gname(s) == "lobby"},
    {"name": "platform_panel", "spec": "gfx/platform_panel.html: arrive full frame (05.07), held on "
     "gamer_room.screen's monitor (06.01). Blank: no messages, no words.",
     "pred": lambda s: gname(s) == "platform_panel"},
    {"name": "table_thread", "spec": "gfx/table_thread.html draw on game_table.two (05.06).",
     "pred": lambda s: gname(s) == "table_thread"},
    {"name": "speaker_light", "spec": "gfx/speaker_light.html turn on call_room.speaker (06.05): cold white to "
     "amber as the tip lands.", "pred": lambda s: gname(s) == "speaker_light"},
    {"name": "split_frame", "spec": "gfx/split_frame.html, NEW mode ends (07.07): left gamer_room/final_parent_call, "
     "right basement_room/final_call (keys in gfx/data/split_frame.json), both lit, the panels already apart from the "
     "first frame, held; no pulse, no screen content, nothing composited on either phone.",
     "pred": lambda s: gname(s) == "split_frame"},
    {"name": "day_grid", "spec": "gfx/day_grid.html found (08.04): 521 squares, the last fills on 'seventeen now'; "
     "PLAN.num 521. Elapsed days, not days confined.", "pred": lambda s: gname(s) == "day_grid"},
    {"name": "black", "spec": "NEW page gfx/black.html: a full frame of #000, no grain, no type (09.04). The "
     "assembler draws no black of its own, so the film's one black is a page. V2's own direction.",
     "pred": lambda s: gname(s) == "black"},
]
for g in GFX:
    g["used_by"] = used_by(g.pop("pred"))

# ------------------------------------------------------------------------------------------------ sound
SOUND = [
    {"at": "01.01", "note": "Room tone from the first frame; the first piece of music already under it, low. The "
     "voice starts at 1.0 s; 521 DAYS rises with it in silence (no riser, no hit)."},
    {"at": "01.02", "note": "No recreated call audio anywhere in the film: no voices but the narrator's, no "
     "call tones, no FBI room chatter."},
    {"at": "01.04", "note": "No sound when the second phone lights. The music carries through the 1.2 s pause and the "
     "1.2 s hold."},
    {"at": "02.02", "note": "The goodnight words are the narrator's; no text-message sound, no recreated voice."},
    {"at": "02.04", "note": "No effect when the phone goes dark."},
    {"at": "02.07", "note": "The drone is not heard; dawn air only."},
    {"at": "03.04", "note": "Hard line: room tone, no effects, no stinger; the music stays low and unchanged."},
    {"at": "04.04", "note": "No crowd at the vigil (there are no people): a little night air."},
    {"at": "05.02", "note": "No notification or connection sounds."},
    {"at": "05.04", "note": "No game sounds of any kind (nothing borrowed from a real game)."},
    {"at": "06.04", "note": "V2: 'Hold for two beats.' The voice holds (1.6 s pause and a 1.0 s hold); the music "
     "flows on under it with no drop-out (the author's music rule)."},
    {"at": "06.05", "note": "The speaker's light turns without a sound."},
    {"at": "07.06", "note": "Hard line: room tone, no effect."},
    {"at": "08.03", "note": "V2: 'Let the room go quiet.' Played as the film's one change of music piece, at its "
     "major turn: the first piece resolves on its own phrase under 'They found her alive', about two seconds of room "
     "tone follow, and the second piece begins under 08.04."},
    {"at": "08.05", "note": "No sirens."},
    {"at": "09.04", "note": "The picture cuts to black at the end of the line (V2's direction); the music is not cut: "
     "its last note rings into the black and ends on its own within the three seconds. No spoken sign-off."},
]

# ------------------------------------------------------------------------------------------------ JSON
plan = {
    "name": "v2",
    "film": "521 Days Missing (V2)",
    "voice": "audio/vo/scratch/v2/lines.json",
    "lines": {"from": "01.01", "to": "09.04"},
    "head": HEAD, "holds": HOLDS, "tail": TAIL,
    "chapters": [{"chapter": p["chapter"], "title": p["title"], "sections": p["sections"], "super": p["super"],
                  "note": p["note"]} for p in PARTS],
    "shots": [jshot(s) for s in SHOTS],
    "plates": PLATES,
    "stage_requests": STAGE_REQUESTS,
    "cast": [{"figure": a, "pose": b, "state": c, "what": d} for a, b, c, d in CAST],
    "gfx": GFX,
    "sound": SOUND,
}
json.dump(plan, open(ROOT / "design/shotplan_v2.json", "w"), indent=1, ensure_ascii=False)

# ------------------------------------------------------------------------------------------------ Markdown
N = len(SHOTS)
mean = sum(s["secs"] for s in SHOTS) / N
est = [k for k, v in TIMING.items() if v != "measured"]
frames3d = sorted({s["plate"] for s in SHOTS if s["plate"]})
ready_frames = [p for p in frames3d if (ROOT / "out/stages" / (p + ".png")).exists()]
open_end = max(s["end"] for s in SHOTS if s["line"][:2] == "01")
promise = next(s["abs"] for s in SHOTS if s["id"] == "v2-01-02")
out = []
W = out.append
W("# 521 Days Missing: shot plan, V2")
W("")
W("The plan for the author's V2 recording script (50 lines), in the four on-screen chapters the author asked for on "
  "20 December 2026. `design/shotplan_v2.json` is the same plan as data; where they differ, the JSON wins. It "
  "replaces `design/SHOTPLAN.md` (V1) for this cut; V1's files are left as they are. On-screen words and notes follow "
  "the current text in `design/script/v2/lines_in.json` (the author's approved fact-check wordings).")
W("")
W(f"**Counts.** {N} shots in {fmt_t(RUNTIME)} (average {mean:.1f} s a shot). The cold open runs to "
  f"{fmt_t(open_end)}; the promise ('She found help through someone she met playing Among Us') lands from "
  f"{fmt_t(promise)}. {len(frames3d)} distinct 3D frames ({len(ready_frames)} already rendered as finals); "
  f"{len(GFX)} graphics entries. Shot ids are `v2-<section>-<n>` so they never collide with V1's in "
  "`out/film/shots/`.")
W("")
W(f"**Timing.** From the narration's real durations in `audio/vo/scratch/v2/lines.json` (the same figures as "
  f"`audio/vo/timing_v2.json`): {50 - len(est)} of 50 lines measured. Cuts land on words: word starts come from a "
  f"speech-to-text alignment of each take (analysis only), and a cut sits 0.04 s before its word. {HEAD:.1f} s of "
  f"room tone before the first word; holds after 01.04 ({HOLDS['01.04']} s, the second phone lights) and 06.04 "
  f"({HOLDS['06.04']} s, V2's two beats and the date change); a {TAIL} s tail so the black runs exactly 3.0 s.")
if est:
    W(f"**{len(est)} lines are estimated** ({', '.join(sorted(est))}): timed from the voice's measured rate until "
      "their takes are in.")
W("")
W("`from` and `to` in the JSON are fractions of the line's spoken length from the line's start (`to` above 1 runs "
  "into the pause and any hold), as `tools/make_cut.py` reads them. Times in the tables are film time.")
W("")
W("## The motifs")
W("")
W("1. **Two phones.** The open shows two phone silhouettes, the first dark while the second lights amber. Chapter 2 "
  "follows the first (lit at 9:44 PM, dark at 'shut off', dark in the river); chapter 3 brings back the same frame "
  "at 05.01 and gives the second its Wi-Fi.")
W("2. **The porch light.** The film opens on the family's porch in Utah at night with the lamp on and 521 DAYS over "
  "it; 04.04 returns to the same frame, locked off, a year on.")
W("3. **The article layout.** Coverage of her disappearance, typeset and masked, appears in chapter 2 (04.05), "
  "turns out to be what she sent (06.03-06.04: the dateline gives way to OCTOBER 2026) and closes the film "
  "(09.01-09.04), where the amber line is traced back to her.")
W("4. **The door.** The Huntington house's front door is shut at night (03.03, 06.01) and stands open by afternoon "
  "at 'They found her alive' (08.03), the first daylight at the house.")
W("5. **Amber is the signal and nothing else**: the phones' glow, the Wi-Fi mark, the lobby dot, the thread and "
  "lines, the laptop's faint glow while the call is live, the speaker's light, the string at 08.01, the basement "
  "window's glow once she is online. One amber holder per 3D frame. Candles, lamps and type are never amber; nothing "
  "is red.")
W("")
W("## Rules every frame keeps")
W("")
W("- **The survivor** is only ever a small figure from behind (basement_room.call and call_wide, split_frame:ends). "
  "Never her face, name or photograph; no invented chat or screenshot; no staged abuse. 03.04's confinement and "
  "'sleeping up against a wall' are an empty window and an empty corner.")
W("- **Other people.** The other player is never shown. The other player's mother is seen only from behind "
  "(gamer_room.parent, parent_call); the girl's mother is not shown. The accused is never a figure: his house, a "
  "shut door and a road stand for him. His name appears only as document text in the release (03.01), never marked.")
W("- **No labels, tags, citations or credits** on screen. Story type only: dates, places, times, the day count, "
  "document text, the legal card and the three chapter titles. The narration carries the attribution ('Local "
  "reporting on the federal complaint', 'According to reporting on the complaint').")
W("- **Cuts** are straight. A light change inside a frame (01.04, 02.04, 02.07, 06.05, 08.01) is a straight cut "
  "between two registered renders. The only black is V2's own ending: a straight cut to black held 3.0 s.")
W("- **No brands, no game art.** Among Us and Xbox are said, never shown: the game is the original plain lobby and "
  "the table pawns; the console is an empty place on a shelf. The game is never shown on a phone.")
W("- **The open** has no invented chat, no FBI interface and no recordings (V2's producer note): the laptop is a "
  "plain glow, and the phones in the call show their backs.")
W("- **Hard lines** 03.04 and 07.06: locked off, nothing changes on the words, room tone; no blade- or pen-shaped "
  "object in frame.")
W("- **Stills move** with a plain push, drift or pull of 2-4 % (no depth passes, per `scenes/AGENT_BRIEF.md`).")
W("")
W("## The cold open, second by second")
W("")


def words_text(s):
    w = s.get("words")
    if not w:
        return ""
    if isinstance(w, dict):
        m = w.get("mode")
        if m == "counter":
            return f"{w['to']} {w.get('unit', '')}".strip()
        if m == "story":
            return w["w"]
        if m == "card":
            return f"{w['date']} · {w['text']}"
        if m == "super":
            return " / ".join(x for x in (w.get("a"), w.get("b")) if x)
    return str(w)


def src_text(s):
    if s.get("stage"):
        base = f"`{s['stage']}.{s['cam']}`"
        if s.get("dial"):
            base += " " + " ".join(f"{k}={v}" for k, v in s["dial"].items())
        if s.get("gfx") and s["gfx"] not in TYPE_GFX:
            base += f" + `{s['gfx']}` ({s['over']})"
        return base
    return f"`{s['gfx']}`"


for s in SHOTS:
    if s["line"][:2] != "01":
        continue
    wt = words_text(s)
    W(f"- **{fmt_t(s['abs'])}-{fmt_t(s['end'])}** {src_text(s)}: {s['see']}" + (f" On screen: **{wt}**." if wt else ""))
W("")
W("## The chapters")
W("")
for p in PARTS:
    ps = [s for s in SHOTS if s["line"][:2] in p["sections"]]
    t0, t1 = ps[0]["abs"], ps[-1]["end"]
    W(f"### {p['chapter']} {p['title'].upper()}")
    W("")
    sup = p["super"]["text"] if p["super"] else None
    W(f"*{fmt_t(t0)}-{fmt_t(t1)}, {len(ps)} shots; V2 sections {', '.join(p['sections'])}.* " +
      (f"Chapter title over `{ps[0]['id']}`: **{sup}** (story type, top left, rising over the establishing plate, "
       "held about 3 s)." if sup else "No chapter card: the film opens straight on the porch.") +
      (" The old section breaks inside this chapter play straight through, with no card." if len(p["sections"]) > 1
       else ""))
    W("")
    for sec in p["sections"]:
        ss = [s for s in ps if s["line"][:2] == sec]
        W(f"**Section {sec} ({SECTION_NAMES[sec]})**, lines {sec}.01-{max(k for k in LINES if k[:2] == sec)}")
        W("")
        W("| Shot | Line | Time | Sec | Stage and camera, or page | What is seen | Move | On screen | Note |")
        W("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for s in ss:
            sid = s["id"] + (" **HERO**" if s.get("hero") else "")
            ln = s["line"] + ("*" if TIMING[s["line"]] != "measured" else "")
            W(f"| {sid} | {ln} | {fmt_t(s['abs'])} | {s['secs']:.1f} | {src_text(s)} | {s['see']} | {s['move']} | "
              f"{words_text(s)} | {s.get('note') or ''} |")
        W("")
if est:
    W("A line marked * is timed by estimate until its take is in.")
    W("")
W("## Narration under each shot")
W("")
W("Each line's current text and where its cuts fall (the shot id and its `from`), for the editor.")
W("")
for k in sorted(LINES):
    ss = [s for s in SHOTS if s["line"] == k]
    cuts = ", ".join(f"{s['id']} at {s['from']:+.2f}" for s in ss) or "under the shot before"
    W(f"- **{k}** ({fmt_t(CLOCK[k])}; {LINES[k]['speech']:.2f} s + {LINES[k]['pause']} s"
      + (f" + hold {HOLDS[k]} s" if k in HOLDS else "") + f") {LINES[k]['text']} *Cuts: {cuts}.*")
W("")
W("## Stage requests")
W("")
W("For anything new or changed. Final file names are given so the edit can find each dial state (`plates` in the "
  "JSON maps every shot to its file).")
W("")
W("| Stage | Camera | New stage | What |")
W("| --- | --- | --- | --- |")
for r in STAGE_REQUESTS:
    W(f"| {r['stage']} | {r['cam']} | {'yes' if r['is_new_stage'] else 'no'} | {r['what']} |")
W("")
W("**Cast poses.**")
W("")
for a, b, c, d in CAST:
    W(f"- {a}, {b} ({c}): {d}")
W("- Not needed in V2: teen sit_edge and stand, mother (the girl's mother is not shown), deputy.")
W("")
W(f"## Graphics ({len(GFX)})")
W("")
W("| Graphic | Spec | Used by |")
W("| --- | --- | --- |")
for g in GFX:
    W(f"| {g['name']} | {g['spec']} | {', '.join(g['used_by'])} |")
W("")
W("## Sound the picture needs")
W("")
for x in SOUND:
    W(f"- **{x['at']}** {x['note']}")
W("")
W("## V1 shots and assets V2 no longer needs")
W("")
DROPPED = [
    "**All 227 V1 shots** (`design/shotplan.json`): V2 is a new plan; V1's plan and cut stay for reference.",
    "**Rendered finals not used:** house_exterior approach_amber0/1, high_amber0/1, road_far_amber1; game_table ring, "
    "ring_out, chain_0, chain_4, chain_matte_1-4; relay_void line_1000, line_1100, headset, handset, laptop; "
    "canyon_river water (amber), water_gone, water_matte; evidence_table page_foot, overhead; girl_room backpack "
    "(and final_wide, which has the jacket on the chair: replaced by final_wide_dusk).",
    "**Cameras not needed (rendering or requested):** canyon_river rail, away and the SEQ=1 water_seq; courtroom bench "
    "and table; desert_road day_side; map_table sheet; lake_town lake and dawn_lake (every TIME), and the dusk and "
    "dawn states of street, porch and window.",
    "**V1 stage requests dropped:** call_room.screen (the call window composite); the whole search_desk stage "
    "(deputy, map, folders, wide, calendar); basement_room room, window, stairs_door and figure; gamer_room door, "
    "headset, desk and the CHAIR dial; the night-to-dawn lake match; the 'depth pass beside every final, 2560 "
    "inserts' row (obsolete under AGENT_BRIEF).",
    "**Graphics dropped:** call_window (every mode: V2 rules out an FBI interface); search_pins (centred on the town "
    "V2 does not name); map_continent; timeline; chain_words; the type page's legal steps (replaced by the card), the "
    "title lockup 521 DAYS MISSING and FOUND SAFE; split_frame open, left, right and pulse; map.html's V1 modes "
    "(utah, west, oregon_close, slide, settle, huntington, huntington_close, arcs, ruler, ruler_hold, signal, "
    "outline, zone, arc_redraw, verify, found, swell, dates); calendar nov1, nov24, span; day_grid stretch; lobby "
    "fill, link, fold, held; speaker_light amber and cold; phone_status's NO SERVICE and CONNECTED words.",
    "**Cast not needed:** deputy, mother, teen sit_edge and stand.",
]
for d in DROPPED:
    W(f"- {d}")
W("")
W("## Where V2's directions meet DECISIONS.md, and how each is resolved")
W("")
CONFLICTS = [
    ("V2's archive note: 'Label it illustrative unless independently confirmed'.",
     "No label (standing rule; DECISIONS 'The articles (V2)'). The articles are typeset from real published coverage "
     "with no masthead, logo or byline, everything identifying masked, several overlapping so they read as coverage "
     "like this; the narration carries the attribution and the description names the sources."),
    ("V2: 'Cut to black. Hold three seconds.'", "A straight cut to a new gfx/black.html held 3.0 s, the film's only "
     "black. It is V2's own direction and already DECISIONS' one exception; the assembler draws no black itself, so it "
     "is a page."),
    ("V2's open: 'No invented chat, FBI interface or recordings' vs V1's call window.", "call_window is dropped; the "
     "laptop is a plain glow; both phones in the call show their backs; no call audio."),
    ("V2: 'Show Utah and eastern Oregon on a broad map. Omit the street address and any speculative route' vs V1's map "
     "modes ([home town] pin, ruler, arcs).", "New broad, broad_wide and broad_zone modes: two states, one named point "
     "(Huntington), no Utah town, no line between places."),
    ("V2's publication check: the 521 days are elapsed time, not a confinement length.", "521 DAYS sits over the "
     "Utah porch, never over the Oregon house; day_grid counts elapsed days from 29 May 2025."),
    ("V2: 'Let the room go quiet' (08.03) vs the author's rule that music never rests or fades to silence inside a "
     "piece.", "Played as the film's one change of piece, at its major turn: the first piece resolves, about two "
     "seconds of room tone, the second begins under 08.04."),
    ("V2: 'Hold for two beats' (06.04).", "The voice holds (1.6 s pause plus a 1.0 s hold) while the music flows on; "
     "the dateline turns to OCTOBER 2026 inside the hold."),
    ("V2's nine section headings vs the author's four chapters (20 Dec).", "Titles only at chapters 2, 3 and 4, as "
     "story-type blocks over an establishing plate (GOODNIGHT / MAY 29, 2025 / UTAH; THE ARTICLES; NOVEMBER FIRST). "
     "The cold open has no card; the five old breaks inside chapters play straight through."),
    ("The mother's quoted goodnight words (02.02).", "Narrator's voice only, never typed (typed, it reads as a "
     "recreated message). The source map asks for it to be verified against Dateline or paraphrased: still open."),
    ("girl_room as built (a jacket over the chair, a backpack) vs V2 (the jacket in the driveway, things packed).",
     "JACKET=0 in every state used; the backpack goes in PACKED=1; the jacket appears only in the driveway."),
    ("The author's 05.04 wording: don't tie the game to the phone on screen.", "05.04 cuts from the dark phone "
     "(05.03) to the house's basement window glowing (OCTOBER 2026), then to the lobby full frame; no lobby on a phone "
     "screen and no figure holding a phone before the game."),
    ("The author's 06.02 and 09.03 wordings: the articles went to the family, not a child.", "06.02 is the other "
     "family's kitchen table with a phone face down, nobody at it; 09.03's amber line reaches a plain point for a "
     "household, never a person."),
    ("The author's 08.05 wording drops 'Harmel was away from the house'.", "Nothing about where he was is staged: "
     "08.05 is the traffic stop only (a light bar, then the stop with ONTARIO, OREGON)."),
    ("The author's 04.04 wording drops the mother's 'no lead'.", "No mother on the porch: 04.04 ends on the empty "
     "porch of the opening frame over 'Every reported sighting had come to nothing'."),
    ("V2's legal line: date and exact charge visible alongside it.", "The new card mode with the current wording "
     "(NOVEMBER 10, 2026 · Indicted on one count: transportation of a minor with intent to engage in criminal sexual "
     "activity), on one courtroom shot so it is never cut under; verify against the docket."),
    ("V2's narration names the accused.", "His name is heard; on screen it appears only as release text on 03.01, "
     "never marked or enlarged, and no frame implies guilt."),
]
W("| V2 or the case says | Resolved as |")
W("| --- | --- |")
for a, b in CONFLICTS:
    W(f"| {a} | {b} |")
W("")
W("## Build queue, in order of need")
W("")
W("Ordered by when the film first needs each item, the open first because it is the packaging. 'Shots waiting' "
  "lists every shot that cannot be cut until the item exists.")
W("")


def waiting(pred):
    return [s for s in SHOTS if pred(s) and not s["ready"]]


QUEUE = [
    ("stage", "lake_town finals: porch_night, street_night, window_night",
     lambda s: s["stage"] == "lake_town" and s["cam"] in ("porch", "street", "window")),
    ("stage", "call_room (new): wide, listen, over, speaker; agents a/b/c", lambda s: s["stage"] == "call_room"),
    ("stage", "basement_room (new): call, call_wide, phone dark/on, wall; teen sit_floor",
     lambda s: s["stage"] == "basement_room"),
    ("stage + pose", "gamer_room (new): parent_call, screen, table, parent; parent pose call_hold (new)",
     lambda s: s["stage"] == "gamer_room"),
    ("stage", "relay_void new cameras: phones 00/01, phone_one on/off",
     lambda s: s["stage"] == "relay_void" and s["cam"] in ("phones", "phone_one")),
    ("type", "type.html checks: counter with unit=DAYS; story 9:44 PM, 10:37 PM",
     lambda s: wmode(s) in ("counter", "story")),
    ("stage", "girl_room: JACKET=0, TIME=dawn, PACKED=1, console camera", lambda s: s["stage"] == "girl_room"),
    ("stage", "lake_town new cameras: driveway car0/car1, drone, vigil",
     lambda s: s["stage"] == "lake_town" and s["cam"] in ("driveway", "drone", "vigil")),
    ("graphic", "records.html: doj_intro, fbi_aug", lambda s: gname(s) == "records"),
    ("graphic", "map.html: broad, broad_wide, broad_zone", lambda s: gname(s) == "map"),
    ("stage", "canyon_river.road final (rendering)", lambda s: s["stage"] == "canyon_river" and s["cam"] == "road"),
    ("graphic", "articles.html (new), once the author clears the article text", lambda s: gname(s) == "articles"),
    ("graphic", "split_frame ends mode (after gamer_room and basement_room)", lambda s: gname(s) == "split_frame"),
    ("stage", "desert_road finals (rendering)", lambda s: s["stage"] == "desert_road"),
    ("stage", "map_table finals (rendering)", lambda s: s["stage"] == "map_table"),
    ("type", "type.html card mode", lambda s: wmode(s) == "card"),
    ("stage", "courtroom.wide final (rendering)", lambda s: s["stage"] == "courtroom"),
    ("graphic", "black.html (new)", lambda s: gname(s) == "black"),
]
W("| # | Kind | Item | First needed | Shots waiting |")
W("| --- | --- | --- | --- | --- |")
QUEUE.sort(key=lambda q: min((s["abs"] for s in SHOTS if q[2](s)), default=0))
for i, (k, item, pred) in enumerate(QUEUE, 1):
    ws = waiting(pred)
    first = min((s["abs"] for s in SHOTS if pred(s)), default=0)
    W(f"| {i} | {k} | {item} | {fmt_t(first)} | {len(ws)} ({', '.join(s['id'] for s in ws)}) |")
W("")
W("**Tool changes** the V2 edit needs before its first assembly (small): `tools/assemble.py` reads the voice clock "
  "from a fixed V1 path and V2's line ids are the same as V1's, so the cut must carry the plan's `voice` "
  "(`audio/vo/scratch/v2/lines.json`) and the assembler must use it; `tools/make_cut.py`'s `plate_of` does not map a "
  "dict dial to the finals' names, so it should take the plan's `plates` map; `gfx/black.html` and the type page's "
  "`card` mode are new.")
W("")
W("## What can be cut together now")
W("")
ready = [s for s in SHOTS if s["ready"]]
W(f"{len(ready)} of {N} shots have every plate and page they need already finished "
  f"({sum(s['secs'] for s in ready):.0f} s of {RUNTIME:.0f} s):")
W("")
W("| Shot | Line | Time | Sec | Source |")
W("| --- | --- | --- | --- | --- |")
for s in ready:
    W(f"| {s['id']} | {s['line']} | {fmt_t(s['abs'])} | {s['secs']:.1f} | {src_text(s)} |")
W("")
W("They come from: house_exterior (wide_amber0/1, door_night, window_amber0/1, road_far_amber0, door_afternoon, "
  "wide_afternoon), game_table (pair, two, shadow, top), relay_void (line_1101, line_1110, line_1111), "
  "canyon_river.water_close, girl_room.cable; the pages calendar (aug, flip, flip2), lobby (turn, cold), "
  "platform_panel arrive, phone_status paths, day_grid found, table_thread draw; and the supers. A first assembly "
  "of these needs the voice-clock tool change above. Everything else waits on the queue.")
W("")
W("## Still open")
W("")
OPEN = [
    "The article text: which real published pieces (before October 2026, mentioning 9:44 p.m.) the author clears; "
    "articles.html cannot be finished without it.",
    "The goodnight quote (02.02): verify against Dateline or paraphrase (V2's source map).",
    "The legal card's wording against the docket (D. Utah 1:26-cr-00076) before release; the DOJ and FBI records "
    "stay soft until their text is verified.",
    f"Runtime: the scratch voice gives {fmt_t(RUNTIME)}, under V2's own 6-8 minute estimate; a slower final read moves "
    "only the times (the plan is regenerated from the new durations).",
    "08.05's 'about thirty miles' is said, never shown (FACTCHECK has 27 miles in a straight line).",
]
for o in OPEN:
    W(f"- {o}")
W("")
(ROOT / "design/SHOTPLAN_V2.md").write_text("\n".join(out))
print("wrote", N, "shots;", len(ready), "ready;", len(frames3d), "3d frames;", len(ready_frames), "rendered")
