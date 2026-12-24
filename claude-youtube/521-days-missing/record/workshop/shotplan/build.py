"""Build design/SHOTPLAN.md and design/shotplan.json from shots.py, then validate."""
import json
import os
import sys
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shots as SH  # noqa: E402

FILM = "/home/user/cines-engine/claude-youtube/521-days-missing"
TIMING = json.load(open(f"{FILM}/audio/vo/timing_scratch.json"))
STAGES = json.load(open(f"{FILM}/scenes/agent_loop/stages.json"))

LINES = OrderedDict((t["id"], t) for t in TIMING)
LEAD = dict(SH.LEAD)
seen_ch = set()
for lid in LINES:
    ch = lid[:2]
    if ch not in seen_ch:
        seen_ch.add(ch)
        if ch != "01":
            LEAD[lid] = 3.0
HOLD = SH.HOLD
PAUSE = 0.45

# ---------------------------------------------------------------- timing
film = []
off = 0.0
shot_rows = []
counters = defaultdict(int)
prev_id = None
for lid, t in LINES.items():
    if lid not in SH.SHOTS:
        raise SystemExit(f"no shots for {lid}")
    lead = LEAD.get(lid, 0.0)
    hold = HOLD.get(lid, 0.0)
    off += lead
    line_start = t["t0"] + off          # film time the voice line starts
    dur = t["dur"]
    win = lead + dur + PAUSE + hold
    shots = SH.SHOTS[lid]
    fixed = sum(s["sec"] for s in shots if s["sec"] is not None)
    rest = [s for s in shots if s["sec"] is None]
    if len(rest) != 1 or shots[-1]["sec"] is not None:
        raise SystemExit(f"{lid}: exactly the last shot must take the remainder")
    remainder = win - fixed
    if remainder < 0.8:
        raise SystemExit(f"{lid}: remainder {remainder:.2f} too short (window {win:.2f}, fixed {fixed:.2f})")
    cur = line_start - lead
    for s in shots:
        sec = s["sec"] if s["sec"] is not None else remainder
        ch = lid[:2]
        counters[ch] += 1
        sid = f"{ch}-{counters[ch]:02d}"
        move = s["move"]
        if move.startswith("match:"):
            move = f"match cut from {prev_id}"
        row = dict(id=sid, line=lid, film_from=cur, film_to=cur + sec, sec=sec,
                   frm=round((cur - line_start) / dur, 4), to=round((cur + sec - line_start) / dur, 4),
                   **{k: v for k, v in s.items() if k != "sec"})
        row["move"] = move
        shot_rows.append(row)
        prev_id = sid
        cur += sec
    off += hold
FILM_END = shot_rows[-1]["film_to"]

# exact contiguity of fractions: make each shot's from equal to previous to within a line
by_line = defaultdict(list)
for r in shot_rows:
    by_line[r["line"]].append(r)
for lid, rows in by_line.items():
    for a, b in zip(rows, rows[1:]):
        b["frm"] = a["to"]


def src(r):
    if not r["stage"]:
        return r["gfx"] or "-"
    d = ", ".join(f"{k}={v}" for k, v in r["dial"].items())
    s = f"{r['stage']}.{r['cam']}" + (f" ({d})" if d else "")
    if r["gfx"]:
        s += f" + {r['gfx']}"
    return s


def frame_key(stage, cam, dial):
    return (stage, cam, tuple(sorted(dial.items())))


# ---------------------------------------------------------------- 3D frame count
COMPOSITED = {  # dial states built in comp from other renders (not separate renders)
    ("game_table", "chain", (("LIT", "0001"),)): "LIT=0 + LIT=4 with the FBI block's matte",
    ("game_table", "chain", (("LIT", "1"),)): "LIT=0 + LIT=4 with per-piece mattes",
    ("game_table", "chain", (("LIT", "2"),)): "LIT=0 + LIT=4 with per-piece mattes",
    ("game_table", "chain", (("LIT", "3"),)): "LIT=0 + LIT=4 with per-piece mattes",
}
SPLIT_PLATES = [("search_desk", "map", {}), ("house_exterior", "window", SH.N0), ("search_desk", "deputy", {}),
                ("lake_town", "porch", SH.N), ("basement_room", "window", {"TIME": "night", "PHONE": "off"}),
                ("search_desk", "wide", {}), ("house_exterior", "high", SH.N1)]
frames = OrderedDict()
for r in shot_rows:
    if r["stage"]:
        k = frame_key(r["stage"], r["cam"], r["dial"])
        frames.setdefault(k, []).append(r["id"])
for st, cam, dial in SPLIT_PLATES:
    k = frame_key(st, cam, dial)
    frames.setdefault(k, []).append("split")
render_frames = OrderedDict((k, v) for k, v in frames.items() if k not in COMPOSITED)
for k in COMPOSITED:  # the chain composites need LIT=4 rendered even where only composites are used
    pass
need_lit4 = frame_key("game_table", "chain", {"LIT": "4"})
need_lit0 = frame_key("game_table", "chain", {"LIT": "0"})
assert need_lit4 in render_frames and need_lit0 in render_frames

# ---------------------------------------------------------------- existing cameras
EXIST = {s["name"]: s["cameras"] for s in STAGES}


def cam_exists(stage, cam):
    if stage not in EXIST:
        return False
    import re
    names = set(re.findall(r"(?:^|; |\()([a-z_]+) \(", EXIST[stage]))
    names |= set(re.findall(r"(?:^|; )([a-z_]+) and ([a-z_]+) \(", EXIST[stage]) and
                 [n for pair in re.findall(r"(?:^|; )([a-z_]+) and ([a-z_]+) \(", EXIST[stage]) for n in pair] or [])
    return cam in names


STAGE_REQUESTS = [
    dict(stage="all stages", cam="all", is_new_stage=False,
         what="Write a depth (Z) pass beside every final render so the edit moves each still as parallax layers, never a flat 2D zoom (the author rejected flat pushes on the last film). Plates cut as inserts render at 2560x1440: call_room.listen, call_room.over, game_table.ring, desert_road.day_response, desert_road.night_away, desert_road.stop, lake_town.porch (dusk), lake_town.street (dusk), girl_room.wide, canyon_river.road."),
    dict(stage="house_exterior", cam="wide, approach, window, high, road_far", is_new_stage=False,
         what="Dial AMBER=0|1 for TIME=night. AMBER=0: the basement window dark (chapters 03-04, 05.02, the hard line 03.03). AMBER=1: the faint amber glow (the cold open, and from 05.04 on). Nothing else changes between the two renders, so they register."),
    dict(stage="house_exterior", cam="road_far", is_new_stage=False,
         what="New camera: about 135 mm from far down the valley, low; fence posts and dry grass in the foreground, three hazed layers of hills, the house a dark speck a third of the way in, sky two thirds of the frame. Must not look like a toy. Render TIME=night at AMBER=0 and AMBER=1."),
    dict(stage="house_exterior", cam="door", is_new_stage=False,
         what="The door camera at TIME=afternoon with CARS=0: the front door standing open in flat daylight, nobody, registered to the pixel with the night render (same camera and lens; only TIME changes) for the 09.01 match cut. Real porch materials: the frame is held."),
    dict(stage="house_exterior", cam="wide", is_new_stage=False,
         what="Dial CARS=0|1 for TIME=afternoon; this plan uses CARS=0 only: no patrol cars at the house and no people (the cars appear only on desert_road). The front door open. The 'street' afternoon frame is not used."),
    dict(stage="basement_room", cam="phone", is_new_stage=False,
         what="Dial PHONE=off|dark|on (no phone / black glass / lit). Frame so the screen's centre sits at frame point P (x 0.50, y 0.56) at the same size as the phone in canyon_river.water_close. Render dark and on with identical seeds; return the screen corners."),
    dict(stage="basement_room", cam="room, window, stairs_door", is_new_stage=False,
         what="room and window at TIME=day with PHONE=off (pale daylight, no glow); window also at TIME=night PHONE=off. stairs_door rendered once at PHONE=off with nothing amber in frame (it is reused after the phone exists)."),
    dict(stage="basement_room", cam="figure", is_new_stage=False,
         what="One render only: the small hooded statue from behind, level (not from above), bent toward the glow, hands hidden by the body; no facial feature from any angle; checked enlarged."),
    dict(stage="canyon_river", cam="water", is_new_stage=False,
         what="A 24-frame sequence with the camera locked: rings spreading, the amber glow descending. The glow and the phone at frame point P. Amber composited from a mask after the grade (the current p3_water grade turns it nearly white)."),
    dict(stage="canyon_river", cam="water_close", is_new_stage=False,
         what="New camera: closer through the black slack water onto the phone lying under the surface, screen dark, rings faint; the phone at P and the same size in frame as basement_room.phone. Cold and stylised: no river-bed stones, nothing that reads as recovered evidence."),
    dict(stage="call_room", cam="speaker", is_new_stage=False,
         what="New camera: close on the conference speakerphone, its small light lit AMBER (the cold state is made in the comp by recolouring that light), the laptop's glow soft behind. No pen laid across a notepad anywhere in the room."),
    dict(stage="game_table", cam="chain", is_new_stage=False,
         what="Render LIT=0 and LIT=4 only, plus a matte pass per piece (pool and rim), so LIT=1, 2, 3 and the FBI-only state 0001 are composited with identical framing. If the composite reads false, render those four states too (+4 frames)."),
    dict(stage="game_table", cam="ring_out", is_new_stage=False,
         what="New camera: one pawn alone just outside the lamp's pool at the edge of the dark, the ring soft in the light behind; low, shallow focus, never square-on."),
    dict(stage="game_table", cam="two", is_new_stage=False,
         what="Keep the table clear between the two pawns for the composited amber thread; return the two pawns' base positions."),
    dict(stage="gamer_room", cam="chair", is_new_stage=False,
         what="Dial CHAIR=desk|door: the empty chair pulled in at the desk, or turned toward the open door; identical framing for the 06.08-06.09 match. The desk camera uses CHAIR=door."),
    dict(stage="lake_town", cam="lake, dawn_lake", is_new_stage=False,
         what="The lake framing at TIME=night and TIME=dawn registered to the pixel (the last cut of the film is a match cut from night to dawn). Dawn pale gold behind the mountains, cool at the edges, no flare."),
    dict(stage="map_table", cam="string_low", is_new_stage=True,
         what="New, small stage (may be built as a dial of evidence_table, sharing its dark wood and lamp): a matt paper map sheet page_map about 1.2 x 0.8 m (the map graphic's print version is composited on it), two steel map pins with round cold-white heads at the map's [home town] and Huntington, a taut thin cotton string between them casting a fine shadow. Dial STRING=cold|amber (amber: a weak emissive core and a faint amber line on the paper). Camera string_low: 85 mm, f/2, 3 cm above the paper at the Utah pin, looking along the string to the Oregon pin in blur. Hero: a 48-frame move along the string at STRING=amber."),
    dict(stage="relay_void", cam="line, headset, handset, laptop", is_new_stage=True,
         what="New stage for chapter 11 only, the last film's void grammar: black space, a dark floor, four objects at real size in four overhead pools along a receding diagonal about 1.2 m apart: the generic slab phone (screen amber), a headset, a household phone lying face down, an open laptop (prop) with a blank cold glow. A thin line of amber light on the floor joins the lit pools. Dial LIT as a four-digit mask: 1000, 1100, 1110, 1111, 1101 (third pool dark, the line broken after it). Cameras: line (low along the diagonal, clear floor under each pool for a word; return the word positions), headset, handset, laptop (one close each). No door frame, no people; low angles, haze, wear, never square-on (the 'toy' note)."),
    dict(stage="evidence_table", cam="page, page_foot, overhead", is_new_stage=True,
         what="New to this film: copy the last film's evidence_table into this film's stages, remove its props (passport, passes, bags, tickets), re-grade its lamp neutral-cold, leave the pages blank for the typeset records, and return the page corners. Framing never includes a name, initials or a victim designation once the records are composited."),
]

GFX_SPEC = OrderedDict([
    ("supers", "Chapter titles, places and dates in Archivo (not the rejected serif), cold white, rising 22 frames, set on the dark plain part of an establishing shot, never on black; two or three short lines; held 3-4 s."),
    ("story_type", "The film's few story words in the supers' type: the title lockup 521 DAYS MISSING (01.07), NOVEMBER 7, 2026 (10.04) and FOUND SAFE (end). Cold white, never amber; FOUND SAFE rises and holds 6 s with no swell."),
    ("counter", "The day count: large rolling digits with DAYS MISSING beneath, cold white. Values only at its beats: 521 (cold open), rolling down and emptying before any value in the title (never 0 or 1), rolling up from blank (03.06), 7 / 30 / 365 (03.07), 521 (07.07), stopping (09.06), MISSING lifting away (09.07), 521 alone (12.01). DAY n counts 29 May 2025 as day 0. No other day numbers."),
    ("map", "One fixed projection of Utah, Idaho and Oregon from Natural Earth, near-black ground, thin cold borders, cold-white pins. Shows only what the narration has said: [home town] (01.03), Huntington as a cold point (02.03), plain arcs with no road or pickup town, a straight cold ruler with no mileage, a soft zone over eastern Oregon (07.07) tightening to a point (08.06). Amber only on the live signal: the point in Oregon (cold open, 05.05), the Oregon outline at 06.05 with a line that rises out of the map plane (never toward a place), the ruler from 08.06; the Huntington point turns cold white at 09.02. Borders never light. draw(t) with pans and pull-backs."),
    ("map_continent", "North America at night in the same style: cold points arriving from across the country and lines running off its edges (04.01); many faint cold points as the wider online world, then one path among them lit amber (11.05)."),
    ("calendar", "Plain paper wall-calendar months May 2025 to November 2026 with correct weekdays, past days crossed in thin pencil; composited on search_desk.calendar or full frame. States: AUGUST 2025; flips SEP 2025-MAR 2026 and APR-OCT 2026 (about 0.7 s a page); NOVEMBER 2026 with the 1st ringed; the 2nd and 4th ringed; the May/November two-page span with the 29th and the 1st ringed."),
    ("day_grid", "521 small cold squares on dark ground, one per day, grouped by month; pulled back to show the whole stretch (12.03); the last square fills in 12 frames (12.04)."),
    ("phone_status", "An unbranded status screen composited on basement_room.phone: NO SERVICE with empty bars in cold white; then the Wi-Fi mark lit AMBER with Wi-Fi CONNECTED, the spill warming the blanket. A wordless paths state (05.05): a grey dashed line toward a tower glyph that stops short, amber arcs rising off the phone and leaving the frame. No clock, brand, network name, router or password."),
    ("call_window", "An unbranded dark rounded call window: two tiles of undifferentiated soft blurred shapes (no figure, no hood, nothing standing for her) and an AMBER waveform driven by smooth noise, never by a voice; low and steady, with no rise or flattening on any word. States: live, waiting (empty tiles, flat cold line). On call_room.screen and call_room.over, and full frame."),
    ("lobby", "An original plain player list: ten grey rows of a small dot and a blank bar, no names, no colour palette, nothing from any real game; only her row's dot is amber. States: filling, one dot turning amber, two rows lit with an amber line between them, the ten rows folding into one, every row cold (11.05). On basement_room.phone, gamer_room.screen and full frame."),
    ("platform_panel", "A blank unbranded panel standing for 'another social media platform': no messages, no bubbles, one amber dot; the amber line arrives from the lobby (06.05). Full frame and on gamer_room.screen."),
    ("table_thread", "A thin amber thread composited on game_table.two between the two pawns, drawn in 20 frames, with a faint amber line of light on the table under it."),
    ("chain_words", "GIRL, OTHER PLAYER, PARENT, FBI in the supers' type, set under the four game_table.chain pieces and under the four relay_void pools from each stage's returned positions; faint until their piece lights, brightening in step; written as spoken at 01.06; settling from the folded lobby row at 06.04; PARENT dims at 11.04. Also composites the chain's LIT=1-3 and 0001 states from the LIT=0 and LIT=4 renders with per-piece mattes."),
    ("timeline", "Four nodes in a line, TIP, VIDEO CALL, POLICE RESPONSE, SAFE RECOVERY, cold until lit; each lights amber in 10 frames: TIP (07.07), VIDEO CALL and POLICE RESPONSE (08.08), SAFE RECOVERY (09.05); all four steady (10.06). Never animated on the knife line."),
    ("records", "The FBI and Justice Department releases (and the complaint only if public) typeset in IBM Plex Mono from text read on the official page, composited on evidence_table page, page_foot and overhead. A pale cold line drawn in 10 frames under a phrase as it is spoken, only under: 'criminal complaint', 'Huntington, Oregon', the record's own attribution, the presumption-of-innocence sentence, leads from across the country, 'May 2025', the charge's words, the online-spaces warning, 'safely recovered'. Never under the accused's name, an allegation of harm or the conduct. Never a name, initials or victim designation in frame; no redaction bars. Until a page is verified it renders soft with no marks."),
    ("legal_steps", "NOV 2 — COMPLAINT FILED (10.01) and NOV 4 — FIRST APPEARANCE (10.02) in the supers' type, rising over the dark edge of the plate."),
    ("split_frame", "Two 3D plates side by side with a thin cold gap of the frames' own shadow; the panels part from the centre in 12 frames; one side lit while the other dims; a panel's plate can change inside the shot; the gap can pulse once (06.06)."),
    ("search_pins", "Cold pins and threads composited on search_desk.map's board: a few in Utah (01.05, 02.08, 03.05, 08.05); in 04.01 they arrive one after another across the board and past its edges. None is ever placed at Huntington or anywhere in Oregon."),
    ("speaker_light", "Recolours call_room.speaker's small light from cold white to amber inside the shot at 07.03 (the tip lands), with its glow on the speaker's grille; steady amber at 11.06."),
])

SOUND = [
    ("01.01", "Room tone first; the voice starts at 1.5 s; one subdued pulse under the line. The call window makes no sound: no voice, no recreated audio."),
    ("01.02", "Music drops out for one beat on 'Among Us', on the cut to the wrong shadow."),
    ("01.04", "Nothing marks 'a knife': no hit, no drop, room tone only."),
    ("01.07", "The title: 8 s with no voice, the music peaking as the lockup lands; the counter's rolling digits soft, not a clock tick."),
    ("02.06", "The water: one soft surface sound and the river; no splash, no throw. The glow sinks in silence."),
    ("02.08", "Hold half a beat after 'where was she?'."),
    ("03.03", "Hard line: score down to room tone; no effect; space after each allegation."),
    ("03.07", "Three soft beats on the counter's cuts; not a countdown timer."),
    ("03.08", "One second of silence after the line, before the chapter's establishing shot."),
    ("04.01", "A faint steady rhythm under the search chapter, not a timer."),
    ("05.02", "A fragile high note enters on NO SERVICE."),
    ("05.03", "The high note softens on the Wi-Fi mark; no notification sound."),
    ("05.09", "Music out for one beat after 'It was Among Us.'"),
    ("06.01", "A brighter, cautious motif for the game chapter."),
    ("06.07", "A held silence of 2 s after 'could not leave'."),
    ("07.03", "The speakerphone's light change carries no beep."),
    ("07.04", "One clean beat for each piece that lights."),
    ("08.02", "Score down to low room tone at 'could not leave' and 'violence inside the home'; no radio chatter."),
    ("08.03", "Hard line: room tone only."),
    ("08.06", "The music moves forward under the amber string and holds there."),
    ("09.05", "The music swells for 3 s only after 'brought to safety', with no voice."),
    ("10.01", "Back to a neutral documentary bed; no triumphant cue anywhere in the chapter."),
    ("11.03", "Gentle piano begins with the relay; the game never sounds heroic."),
    ("12.05", "1.5 s of silence before the last two sentences, landing on the amber string."),
    ("12.07", "The final note decays naturally under FOUND SAFE and the end hold."),
]

OPEN = [
    "Stills: every 3D shot is a still moved as depth-pass parallax, with real moves only on the canyon water (24 frames) and the amber string (48 frames). The author rejected flat 2D pushes on the last film; does parallax on stills pass for this one, or should the hero budget grow?",
    "Cut rate: the cold open runs {cold_cuts} cuts in {cold_len:.0f} s and the first three minutes {first3} cuts ({m0}, {m1} and {m2} a minute), about twice the treatments' rate but under the references' 41-44 in the fastest minute. Go faster with more inserts from the same plates?",
    "Chapter 06's super drops the game's name (THE STRANGER / OCTOBER 2026) so a real brand is never set as type; the script's chapter title is THE STRANGER IN AMONG US. Keep the name off screen?",
    "The viral shorthand 'she asked for help in Among Us' is never typed: the lobby folds into one row and breaks into the four chain words. Is that enough, or does the author want SHE ASKED FOR HELP (without the game's name) set as type?",
    "The ending: one judge proposed the porch light switching off at dawn; the safety judge ruled it an invented family fact that stages a homecoming. This plan ends on a night-to-dawn match cut over the lake and FOUND SAFE, with the porch light never changing. Agreed?",
    "10.04 and 10.05 are out of date: an indictment is reported for 10 November (one source says 11), he was ordered detained, and the case moved to the District of Utah. The pictures assert nothing either way; does the narration change?",
    "02.01 says [home town]; the complaint is reported to put the pickup in Perry, Utah. The map names no pickup town and draws no route. Does the author want Perry anywhere, or the line changed?",
    "09.03 'arrested separately' conflicts with outlets carrying the FBI statement as 'found with her'. If the release confirms the conflict, desert_road.stop comes out and the line's picture becomes the timeline.",
    "02.02 (the mother's interviews) and 09.02 (protective custody and medical care) have no source; 08.09's 'that afternoon' has none either. The pictures under them assert nothing, but the lines may need the author's word.",
    "No official record page has been read yet, so every doc shot renders soft and unmarked until its text is verified; the online-spaces warning may be the FBI's wording, not the Justice Department's.",
    "Photographs C02 ([home lake]), C12/C14 (Huntington) and C19 (Boise courthouse) are unviewed and unlicensed; each has a 3D fallback, and the Huntington photo must not show any house.",
    "Chapter titles on screen: DECISIONS lists story typography as dates, places, the day count, the chain words and document text. Are chapter titles allowed as supers, as on the last film?",
]


def fmt_t(x):
    m = int(x // 60)
    return f"{m}:{x - 60 * m:04.1f}"


# ---------------------------------------------------------------- JSON
chapters_json = []
first_shot = {}
for r in shot_rows:
    first_shot.setdefault(r["line"][:2], r["id"])
for ch, title, sup in SH.CHAPTERS:
    chapters_json.append(dict(chapter=ch, title=title, super=dict(text=sup, on_shot=first_shot[ch])))

shots_json = []
for r in shot_rows:
    shots_json.append(OrderedDict([
        ("id", r["id"]), ("line", r["line"]), ("from", r["frm"]), ("to", r["to"]), ("kind", r["kind"]),
        ("stage", r["stage"]), ("cam", r["cam"]), ("dial", r["dial"]), ("gfx", r["gfx"]), ("over", r["over"]),
        ("see", r["see"]), ("move", r["move"]), ("words", r["words"]), ("hero", r["hero"]), ("note", r["note"]),
    ]))

used_by = defaultdict(list)
for r in shot_rows:
    if r["gfx"]:
        for g in r["gfx"].split("+"):
            used_by[g].append(r["id"])
gfx_json = [dict(name=n, spec=s, used_by=used_by[n]) for n, s in GFX_SPEC.items()]
missing = set(used_by) - set(GFX_SPEC)
if missing:
    raise SystemExit(f"graphics without a spec: {missing}")

plan = OrderedDict([
    ("chapters", chapters_json),
    ("shots", shots_json),
    ("stage_requests", STAGE_REQUESTS),
    ("gfx", gfx_json),
    ("sound", [dict(at=a, note=n) for a, n in SOUND]),
])
json.dump(plan, open(f"{FILM}/design/shotplan.json", "w"), indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- counts
n_shots = len(shot_rows)
first3 = sum(1 for r in shot_rows if r["film_from"] < 180.0)
cold = [r for r in shot_rows if r["line"].startswith("01")]
cold_cuts = len(cold)
cold_len = cold[-1]["film_to"]
per_min = defaultdict(int)
for r in shot_rows:
    per_min[int(r["film_from"] // 60)] += 1
COUNTS = dict(shots=n_shots, distinct_3d=len(render_frames), graphics=len(GFX_SPEC), film=FILM_END, first3=first3,
              cold_cuts=cold_cuts, cold_len=cold_len, per_min=dict(per_min))

# ---------------------------------------------------------------- facts the prose quotes
_row = {r["id"]: r for r in shot_rows}
FIGURE_ID = next(r["id"] for r in shot_rows if r["cam"] == "figure")
_gap = _row[next(r["id"] for r in shot_rows if r["cam"] == "phone" and r["dial"].get("PHONE") == "on" and r["line"] == "05.03")]["film_from"] - \
    _row[next(r["id"] for r in shot_rows if r["cam"] == "water_gone")]["film_from"]
GAP = f"{int(_gap // 60)} min {int(round(_gap - 60 * (_gap // 60)))} s"
_c = next(r for r in shot_rows if r["gfx"] and "counter" in r["gfx"])
COUNTER_AT = _c["film_from"] + 0.86 * (_c["film_to"] - _c["film_from"])

# ---------------------------------------------------------------- Markdown
md = []
A = md.append
A("# 521 Days Missing: shot plan")
A("")
A("The one plan the builders and the editor work from. Written 3 December 2026 by the supervising director from the "
  "three treatments and the three judges' scores. **Base: T2 \"The distance\"** (highest total, 13.5), with the judges' "
  "grafts from T1 and T3, their cuts, and every rule breach removed. `design/shotplan.json` is the same plan as data; "
  "where they differ, the JSON wins. The survivor is \"the girl\" everywhere; the other child and the parent are never "
  "named or placed. Film times come from the working narration (`audio/vo/timing_scratch.json`) and will shift with the "
  "final voice; the JSON stores each shot as a fraction of its own line, so it survives a re-voice.")
A("")
A(f"**Counts.** {n_shots} shots in {fmt_t(FILM_END)} (average {FILM_END / n_shots:.1f} s). Cold open {cold_cuts} cuts "
  f"in {cold_len:.0f} s ({cold_len / cold_cuts:.1f} s a shot); {first3} cuts in the first three minutes. "
  f"**{len(render_frames)} distinct 3D frames** to render (a frame reused with another push or crop counts once; dial "
  f"states composited in the edit are not counted), plus two short hero sequences (24 and 48 frames). "
  f"**{len(GFX_SPEC)} graphics.** One new 3D stage that matters (relay_void), one small one (map_table, buildable as a "
  "dial of evidence_table) and evidence_table brought over from the last film.")
A("")
A("## The idea and the motifs, in ten lines")
A("")
idea = [
    "Two places that could not find each other for 521 days: a lit search in Utah and a dark house in Oregon.",
    "Between them runs one cold line that never shortens, because distance was never the problem: nobody knew where to draw it.",
    "What finally crosses it is a signal: a small amber light that dies in a canyon river and wakes on a blanket, on the same pixel.",
    f"Amber is the signal and nothing else; from 02.07 to 05.03 ({GAP} of film) there is none in any frame.",
    "Two phones, one frame: the river phone goes dark, the blanket phone wakes; with the sound off, a phone dies and a phone wakes.",
    "The day counter is the film's clock: 521 in the cold open, rolled away in the title, climbing in the middle, stopping at the rescue, MISSING lifting off.",
    "The map is always the same map and shows only what the narration has said: plain arcs, no routes, no mileage, no place for the other family.",
    "The chain is lit once: four pieces on a game table (the people) and, in chapter 11, four objects in a void (the means); the same four words under both.",
    "Doors stand for the man: the front door closed at night in the cold open opens by day on the same pixel at the rescue.",
    "The film ends where it began: the night lake match-cuts to dawn, and FOUND SAFE rises over it.",
]
for i, l in enumerate(idea, 1):
    A(f"{i}. {l}")
A("")
A("## Rules every frame keeps")
A("")
rules = [
    "**Amber only on the signal**: the phone's screen and spill, the Wi-Fi mark, the call window's waveform, her lobby dot and the lines it draws, the platform dot, the table thread, the map's live point and the Oregon outline at 06.05, the ruler and the string from 08.06, the chain's rims and words as they light, timeline nodes, the speakerphone's light after the tip, the relay pools' rims. **One holder per 3D frame**: amber sits on one object only; only the chain (game_table.chain, relay_void.line) and the timeline show the trail. Never amber: supers, dates, the counter, document marks (a pale cold line), light bars (cold white-blue), tail lights (dull, desaturated), any lamp, the porch light (cold white). The only other warmth is the dawn sky in the last shot. Amber is composited from a mask after the grade so it reads as one colour.",
    "**Hard lines** (01.04 'a knife', 03.03, 08.03): the picture is written into the plan under each one (see the rows marked HARD). 03.03 stays outside the house and far away; 08.03 stays with the listeners; nothing in any frame changes on a harm word; no pen or blade-shaped object in frame; room tone.",
    f"**The girl** appears once ({FIGURE_ID}): a small statue from behind, level, hands hidden. Never a face, name, photograph or poster. The call window's shapes never stand for her.",
    "**The accused** is never a figure; a closed door and a vehicle's lights stand for him. No route, pickup town or crossing of borders is pictured as fact. Patrol cars never stand at the house.",
    "**Records**: verified text only; soft and unmarked until verified; marks only under the record's own caution or neutral facts; never a name, initials or victim designation in frame; no redaction bars.",
    "**No numbers the narration does not say**: no mileage, no day numbers for unverified days (no 490, no 504), never DAY 0 or DAY 1.",
    "**No labels, no game art, no brands**: no CELLULAR or WI-FI captions, no game name set as type, a grey lobby with no colour palette.",
    "**Cuts** are straight or match cuts; no dissolves, no black. A light change inside a frame (05.03, 07.03) is two registered plates, not a transition.",
    "**Stills move as depth-pass parallax** (every plate renders a depth pass); 'push 3%' in a row means a parallax push. Real moves only where marked.",
]
for l in rules:
    A(f"- {l}")
A("")
A("## The cold open, second by second")
A("")
A("| Film time | Shot | On screen | Words on screen |")
A("| --- | --- | --- | --- |")
for r in cold:
    A(f"| {fmt_t(r['film_from'])}–{fmt_t(r['film_to'])} | {r['id']} ({r['line']}) | {src(r)}: {r['see']} | {r['words'] or ''} |")
A("")
A(f"Why a viewer stays: a date and a live call within 3 s; 521 on screen by {COUNTER_AT:.0f} s; a game and a wrong shadow at "
  "16 s; four images in 14 s (a stranger's hallway, a listener, a court page, the call); a flash-forward to a "
  "closed door the film will open; then the two questions laid out as a chain whose end is lit and whose middle is dark, "
  "and 8 s with no voice while the counter rolls the clock back and the map slides from Oregon to Utah.")
A("")
A("## The chapters")
A("")
for ch, title, sup in SH.CHAPTERS:
    rows = [r for r in shot_rows if r["line"].startswith(ch)]
    A(f"### {ch} {title}")
    A("")
    o = rows[0]
    A(f"*{fmt_t(rows[0]['film_from'])}–{fmt_t(rows[-1]['film_to'])}, {len(rows)} shots.* Opening: {o['id']} `{src(o)}`. "
      f"Super: **{sup}**.")
    A("")
    A("| Shot | Line | Sec | Kind | Source | What we see | Move | Words on screen |")
    A("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        see = r["see"]
        if r["note"]:
            see += f" *{r['note']}*"
        star = " **HERO**" if r["hero"] else ""
        A(f"| {r['id']}{star} | {r['line']} | {r['sec']:.1f} | {r['kind']} | `{src(r)}` | {see} | {r['move']} | {r['words'] or ''} |")
    A("")
A("## Hero shots (extra render time)")
A("")
def ids(stage, cam, **dial):
    out = [r["id"] for r in shot_rows if r["stage"] == stage and r["cam"] == cam
           and all(r["dial"].get(k) == v for k, v in dial.items())]
    return ", ".join(out)


heroes = [
    f"**map_table.string_low at STRING=amber** ({ids('map_table', 'string_low', STRING='amber')}; the cold state at {ids('map_table', 'string_low', STRING='cold')}): the gap closing as a physical thing, a thread a millimetre thick low along paper with real depth of field, its amber core drawing a fine line on the map. A real 48-frame move along the string (960x540, 32 samples, upscaled) plus the cold and amber stills.",
    f"**house_exterior.door at night and by day** (night {ids('house_exterior', 'door', TIME='night')}; day {ids('house_exterior', 'door', TIME='afternoon')}): the cold open's promise paid by a match cut on the same pixel; real porch materials (weathered paint, threshold wear, gravel), because the frame is held.",
    f"**The two phones** (canyon_river.water {ids('canyon_river', 'water')}; water_gone {ids('canyon_river', 'water_gone')}; water_close {ids('canyon_river', 'water_close')}; basement_room.phone {ids('basement_room', 'phone')}): the water as a 24-frame sequence (rings spread, glow sinks) and every phone frame registered at P. The film's most important colour change, on the line the narration calls the hinge.",
    f"**house_exterior.road_far** ({ids('house_exterior', 'road_far')}): 'a place nobody could locate'; the one wide the angle depends on; it must not look like a toy.",
    f"**lake_town.lake at night and dawn_lake** (night {ids('lake_town', 'lake', TIME='night')}; dawn {ids('lake_town', 'dawn_lake')}): the last cut of the film is a match from night to dawn on the same framing, then FOUND SAFE and the end-screen hold; the best-lit frame in the film.",
    f"**call_room.wide** ({ids('call_room', 'wide')}): the first image, the return that pays the loop, and the frame under 'violence inside the home'; it must hold a long look.",
]
for h in heroes:
    A(f"- {h}")
A("")
A("## Render budget")
A("")
A(f"**{len(render_frames)} distinct 3D frames** (stage, camera and dials; each counted once however often it is used):")
A("")
bystage = defaultdict(list)
for (st, cam, dial), ids in render_frames.items():
    d = ", ".join(f"{k}={v}" for k, v in dial)
    bystage[st].append(f"{cam}" + (f" ({d})" if d else ""))
for st, cams in bystage.items():
    A(f"- `{st}` ({len(cams)}): " + "; ".join(cams))
A("")
A("Composited, not rendered: game_table.chain LIT=1, 2, 3 and the FBI-only state 0001 (from LIT=0 and LIT=4 with "
  "per-piece mattes; +4 renders if the composite reads false); the speakerphone's cold state (a recolour); the split "
  "frame's panels (plates rendered anyway). Short sequences: canyon_river.water (24 frames), map_table.string_low "
  "amber (48 frames).")
A("")
A("## Stage requests")
A("")
A("| Stage | Camera | New stage | What |")
A("| --- | --- | --- | --- |")
for s in STAGE_REQUESTS:
    A(f"| {s['stage']} | {s['cam']} | {'yes' if s['is_new_stage'] else 'no'} | {s['what']} |")
A("")
A(f"## Graphics ({len(GFX_SPEC)})")
A("")
for n, s in GFX_SPEC.items():
    A(f"- **{n}** ({len(used_by[n])} uses): {s}")
A("")
A("## Sound the picture needs")
A("")
for a, n in SOUND:
    A(f"- **{a}**: {n}")
A("")
A("## The six retention resets")
A("")
A("| Reset | Film time | What changes in the picture |")
A("| --- | --- | --- |")


def t_of(sid):
    return fmt_t(next(r["film_from"] for r in shot_rows if r["id"] == sid))


resets = [
    ("The call", "01-01", "A date, a live call, amber in a grey film, 521 by 9 s, a game by 16 s; the title rewinds the counter and slides the map: a visual machine introduced inside the first minute."),
    ("The search continues", "04-01", "After the dark house and the hard line, the first lit workplace, a calendar page, the map widening to the continent, then the split frame: Utah and Oregon side by side."),
    ("The Wi-Fi phone", "05-06", f"The river phone cut to the blanket phone on the same pixel, and the screen waking amber: the first amber in {GAP}; the window and the high lot light up for the first time."),
    ("The game", "06-01", "A new world with no place in it: black space, one lamp, pawns; the lobby folding into one row and breaking into the chain's four words; the chair turning to the door."),
    ("The verification", "08-01", "The film's first frame returns and pays the loop; then the hero: the string turns amber end to end, the zone over Oregon snaps to one point."),
    ("The recovery", "09-01", "The first daylight at the house; the door match cut from closed night to open day; the map point turns cold white; the timeline completes; the counter stops and MISSING lifts away."),
]
for name, sid, what in resets:
    A(f"| {name} | {t_of(sid)} ({sid}) | {what} |")
A("")
A("## What the judges asked for, and where it went")
A("")
changes = [
    "**Two phones, one frame** (T1, retention judge) replaces T2's empty-desk match; built from canyon_river with a new water_close camera instead of T1's underwater river_bed stage (the DP judge's cost cut, the safety judge's 'not evidence' note).",
    "**Chain lit once**, under 07.04; T2's first pass in 07.01-07.03 is gone, and 07.03 is the speakerphone's light turning amber (T3).",
    "**Cold open chain** (T3): the FBI block alone lit, the four words written as spoken under 01.06.",
    "**The shorthand**: the lobby folds into one row (T1) and breaks into the four chain words (T3); the game's name is never set as type.",
    "**Relay void** (T3) for chapter 11 only, with four objects and no free-standing door: the real door by day carries 'police went to the home'; 'remove any one' is LIT 1111 to 1101.",
    "**The chair turns** (T3): pulled in at the desk (06.08), turned to the door (06.09), a match cut.",
    "**Outside at the hard line** (T3, safety judge): 03.03 is the house far away from high and from down the valley, no amber.",
    "**Figure moved** to 05.07 (T3); 05.06 is the closed door and the far house.",
    "**Patrol cars off the house** (T1's fallback): the cars appear only on the desert road; the rescue is the open door by day.",
    "**Ending**: no porch light switching off (safety ruling over the retention graft); the event is the night-to-dawn match on the lake.",
    "**Cut**: every mileage figure, the 490 and 504 day numbers, the route out of [home town], the border-lighting map at 10.01, the Boise map point, three map returns, the calendar riffle over the map board, the girl's dawn bedroom, the game table in the last 30 s, the timeline event on the knife line, the serif supers.",
]
for c in changes:
    A(f"- {c}")
A("")
A("## What is still open")
A("")
for i, q in enumerate(OPEN, 1):
    A(f"{i}. " + q.format(cold_cuts=cold_cuts, cold_len=cold_len, first3=first3, m0=per_min[0], m1=per_min[1], m2=per_min[2]))
A("")
open(f"{FILM}/design/SHOTPLAN.md", "w").write("\n".join(md))

json.dump(dict(COUNTS=COUNTS, frames=[f"{s}.{c} {dict(d)}" for (s, c, d) in render_frames]),
          open(os.path.join(HERE, "counts.json"), "w"), indent=1)
print(json.dumps(COUNTS, indent=1))
