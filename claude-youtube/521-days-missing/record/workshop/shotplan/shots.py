"""The shot list for 521 Days Missing (supervising director's merge). Data only; build.py writes the files.

Each line maps to its shots in order. A shot's first field is its length in seconds of film; None means "the rest of
the line's window" (lead + voice + 0.45 s pause + any hold after). Kinds: 3d, gfx, doc, map, photo, type.
"""

LEAD = {"01.01": 1.5}
for _c in range(2, 13):
    pass  # chapter leads are set in build.py (3.0 s before each chapter's first line)
HOLD = {"01.07": 8.0, "03.08": 1.0, "05.09": 1.0, "06.07": 2.0, "09.05": 3.0, "12.05": 1.5, "12.07": 14.0}

HARD = ("HARD LINE. On screen: {what}. No figure, no interior of the house, no page, no mark, no object, no type, "
        "no timeline event, no change in the picture on any word, no sound effect. Score down to room tone. Locked off.")


def S(sec, kind, src, see, move="push 2%", words=None, dial=None, gfx=None, over=None, hero=False, note=None):
    stage, cam = (src.split(".", 1) if src else (None, None))
    if over is None:
        if gfx and stage and kind in ("gfx", "doc"):
            over = "page" if kind == "doc" or cam in ("map", "calendar", "page", "page_foot", "overhead") else "screen"
        elif gfx and stage:
            over = "frame"
        else:
            over = "full"
    return dict(sec=sec, kind=kind, stage=stage, cam=cam, dial=dial or {}, gfx=gfx, over=over, see=see, move=move,
                words=words, hero=hero, note=note)


N = {"TIME": "night"}
N0 = {"TIME": "night", "AMBER": "0"}
N1 = {"TIME": "night", "AMBER": "1"}
DAY0 = {"TIME": "afternoon", "CARS": "0"}

CHAPTERS = [
    ("01", "THE CALL", "NOVEMBER 1, 2026"),
    ("02", "THE DAY SHE DISAPPEARED", "THE DAY SHE DISAPPEARED / [home town], UTAH / MAY 29, 2025"),
    ("03", "A HOUSE IN OREGON", "A HOUSE IN OREGON / HUNTINGTON, OREGON / 2025"),
    ("04", "THE SEARCH DID NOT STOP", "THE SEARCH DID NOT STOP / [home county], UTAH / AUGUST 2025"),
    ("05", "THE PHONE WITH NO CELL SERVICE", "THE PHONE WITH NO CELL SERVICE / HUNTINGTON, OREGON / 2026"),
    ("06", "THE STRANGER IN AMONG US", "THE STRANGER / OCTOBER 2026"),
    ("07", "THE PERSON WHO LISTENED", "THE PERSON WHO LISTENED"),
    ("08", "NOVEMBER FIRST", "NOVEMBER FIRST / NOVEMBER 1, 2026"),
    ("09", "THE RESCUE", "THE RESCUE / HUNTINGTON, OREGON / NOVEMBER 1, 2026"),
    ("10", "WHAT THE COURT RECORD SAYS", "WHAT THE COURT RECORD SAYS / NOV 2 — COMPLAINT FILED"),
    ("11", "WHAT THE GAME DID — AND DID NOT — DO", "WHAT THE GAME DID — AND DID NOT — DO"),
    ("12", "DAY 521", "DAY 521 / [home town], UTAH"),
]

SHOTS = {
    # ------------------------------------------------------------------ 01 THE CALL (cold open)
    "01.01": [
        S(2.6, "3d", "call_room.wide", "The dark federal meeting room: one lit island at the open laptop, three statue agents as rim-lit shapes; nothing moves but the camera.",
          "push 3%", words="NOVEMBER 1, 2026", gfx="supers", hero=True,
          note="The film's first image. The date rises on the dark wall at 0.5 s. Voice starts at 1.5 s."),
        S(1.9, "gfx", "call_room.screen", "The call window on the laptop: two tiles of undifferentiated blurred shapes and an amber waveform: the film's first colour.",
          "static", gfx="call_window"),
        S(1.8, "3d", "call_room.listen", "The seated agent in profile, the screen's light on the face, listening.", "drift right 2%"),
        S(1.4, "gfx", None, "Insert: the waveform alone, amber on near-black, moving on smooth noise, never on a voice.", "push 4%", gfx="call_window"),
        S(None, "3d", "call_room.over", "Over the agent's shoulder to the lit call window; on '521 days' the counter arrives in the dark of the blinds.",
          "drift left 2%", words="521 / DAYS MISSING", gfx="counter+call_window", over="frame"),
    ],
    "01.02": [
        S(2.3, "3d", "game_table.chain", "Four pieces in a line on a dark table; only the last, the plain dark block, is lit: the end of a chain whose middle is missing.",
          "push 3%", dial={"LIT": "0001"}, note="Composited from the LIT=0 and LIT=4 renders with the FBI block's matte."),
        S(1.7, "3d", "game_table.ring", "Ten plain pawns in a ring under one hanging lamp in black space.", "push 4%"),
        S(1.3, "3d", "game_table.ring", "Insert from the same plate: two pawns close, matte, their lamp shadows long.", "static",
          note="Crop of the 2560x1440 render."),
        S(None, "3d", "game_table.shadow", "Cut on 'Among Us': the one pawn whose shadow falls the wrong way; music out for one beat.", "static"),
    ],
    "01.03": [
        S(1.9, "3d", "basement_room.phone", "'The girl is seventeen.': her phone on a blanket, its blank screen glowing amber. No figure.", "push 3%",
          dial={"PHONE": "on"}),
        S(2.5, "map", None, "Utah, Idaho and Oregon draw on in cold light; a cold-white pin at [home town].", "drift left 3%",
          words="UTAH · [home town]", gfx="map"),
        S(2.5, "map", None, "The map travels west across Idaho; a small amber point waits in eastern Oregon (1 November: the signal is live).",
          "drift left 4%", words="OREGON", gfx="map"),
        S(2.6, "3d", "house_exterior.high", "The lot isolated in the dark, one amber point at ground level.", "tilt down 3%", dial=N1),
        S(None, "3d", "house_exterior.window", "Low on the basement window: faint amber behind dusty glass, grass blades in front; held still.", "static",
          dial=N1, note="Never pushed toward the window."),
    ],
    "01.04": [
        S(2.4, "3d", "gamer_room.door", "'Another child's parent is on the call': from an unseen desk toward an open door and a lit hallway; another home, never placed.",
          "push 3%"),
        S(1.9, "3d", "call_room.listen", "Insert from the same plate: tighter on the listener's jaw and ear in the screen's light.", "static",
          note="Crop of the 2560x1440 render."),
        S(3.0, "doc", "evidence_table.page", "'According to the later court account': a record page under the lamp in soft focus; nothing legible, nothing marked.",
          "push 3%", gfx="records"),
        S(3.2, "gfx", "call_room.screen", "The call window: blurred tiles, the amber waveform steady.", "static", gfx="call_window"),
        S(None, "gfx", "call_room.over", "Over the shoulder to the call window, held: 'a knife' is heard over this frame and never drawn.", "static",
          gfx="call_window", note=HARD.format(what="the call window seen over a listener's shoulder")),
    ],
    "01.05": [
        S(1.6, "3d", "desert_road.day_response", "Flash-forward: two generic patrol cars from behind heading for the horizon by day, light bars cold white-blue.",
          "push 3%", dial={"TIME": "afternoon"}),
        S(1.2, "3d", "desert_road.day_response", "Insert from the same plate: the rear car's light bar, cold white-blue, no one visible.", "static",
          dial={"TIME": "afternoon"}, note="Crop of the 2560x1440 render."),
        S(2.2, "3d", "house_exterior.door", "'Officers will reach that house': the front door, closed, porch light off: the frame chapter 9 opens.", "static",
          dial=N, hero=True),
        S(None, "gfx", "search_desk.map", "'The missing-person search': the sheriff's board at night, cold pins and thread, all inside Utah.", "push 2%",
          gfx="search_pins"),
    ],
    "01.06": [
        S(2.2, "gfx", "basement_room.phone", "Her phone's face wakes cold white: empty bars.", "push 3%", dial={"PHONE": "dark"}, words="NO SERVICE",
          gfx="phone_status"),
        S(1.6, "gfx", None, "'A stranger inside a game': ten grey rows with blank bars and no names; one dot turns amber.", "static", gfx="lobby"),
        S(1.4, "gfx", "gamer_room.screen", "The same lobby on another monitor in another room: the stranger's side, never placed.", "push 2%", gfx="lobby"),
        S(None, "3d", "game_table.chain", "The four pieces again, only the FBI block lit; the four words write under them as they are spoken; the middle stays dark.",
          "push 2%", dial={"LIT": "0001"}, words="GIRL · OTHER PLAYER · PARENT · FBI", gfx="chain_words"),
    ],
    "01.07": [
        S(3.36, "map", None, "Close on the amber point in eastern Oregon, the counter beside it; on 'earlier' its digits begin to roll.", "push 2%",
          words="521 / DAYS MISSING", gfx="map+counter"),
        S(4.0, "map", None, "No voice: the counter rolls down while the map slides east from Oregon to Utah; the amber point goes out behind us; the title lands on the music's peak.",
          "drift right 5%", words="521 DAYS MISSING", gfx="map+counter+story_type"),
        S(None, "map", None, "The map settles on [home town]; the digits empty out before they reach any value (never 0 or 1).", "push 1%",
          gfx="map+counter"),
    ],
    # ------------------------------------------------------------------ 02 THE DAY SHE DISAPPEARED
    "02.01": [
        S(3.4, "photo", None, "EST. Licensed photograph C02: [home lake] at [home town], the pale lake band, the range, the town along one road; graded cold.",
          "push 3%", words="THE DAY SHE DISAPPEARED", gfx="supers", over="frame",
          note="Fallback: lake_town.lake (dusk). Licence checked first; no people, nothing legible."),
        S(None, "3d", "lake_town.lake", "Across the water to the long mountains, a strip of shore road in front, clean sky.", "drift right 3%",
          dial={"TIME": "dusk"}, words="[home town], UTAH / MAY 29, 2025", gfx="supers", note="The super arrives as the narrator says it."),
    ],
    "02.02": [
        S(2.3, "3d", "lake_town.street", "Low down the empty main street toward the lake, lamps receding, signs blank.", "push 3%", dial={"TIME": "dusk"},
          note="02.02 has no source in the fact-check: every picture under it is ordinary and asserts nothing."),
        S(2.4, "3d", "lake_town.porch", "A family house: the porch light on (cold white), the steps empty.", "push 2%", dial={"TIME": "dusk"},
          note="No claim about how long the light stayed on."),
        S(1.4, "3d", "lake_town.porch", "Insert from the same plate: the porch lamp, cold white, still.", "static", dial={"TIME": "dusk"},
          note="Crop of the 2560x1440 render."),
        S(2.4, "3d", "girl_room.wide", "Her room from the doorway, kept as it was; the window's blue.", "drift left 2%"),
        S(1.5, "3d", "girl_room.wide", "Insert from the same plate: the window's blue over the made bed.", "static", note="Crop of the 2560x1440 render."),
        S(2.6, "3d", "girl_room.cable", "'A phone that goes silent': the charging cable on the desk with nothing at its end.", "static"),
        S(None, "3d", "girl_room.backpack", "'Belongings left behind': the backpack and the jacket, low.", "push 2%"),
    ],
    "02.03": [
        S(2.8, "doc", "evidence_table.page", "The Justice Department release typeset from verified text; a pale cold line draws under 'criminal complaint' as it is spoken.",
          "push 3%", words="release text", gfx="records"),
        S(2.2, "3d", "house_exterior.door", "'An older man': the closed front door, which stands for him all film.", "static", dial=N),
        S(2.6, "doc", "evidence_table.page", "Closer on the same page; his name is in the text and is never marked or enlarged.", "drift left 2%",
          words="release text", gfx="records"),
        S(2.6, "doc", "evidence_table.page_foot", "A mark under 'Huntington, Oregon' in the release's words.", "push 2%", words="release text", gfx="records"),
        S(3.0, "map", None, "A second, cold point appears in eastern Oregon: both ends of the story on one map for the first time.", "pull back 4%",
          words="HUNTINGTON, OREGON", gfx="map"),
        S(None, "map", None, "Close on the Oregon point alone in the dark of the map.", "push 3%", gfx="map"),
    ],
    "02.04": [
        S(2.6, "doc", "evidence_table.page", "The page; the only mark is under the record's own attribution ('alleges'), never under the conduct.", "push 2%",
          words="release text", gfx="records", note="If that word is not in the verified text, the page stays unmarked."),
        S(2.6, "3d", "house_exterior.road_far", "'Traveling to Oregon': from far down the valley, the house a dark speck in dry hills under a huge sky.", "push 2%",
          dial=N0, hero=True),
        S(3.0, "map", None, "A thin cold arc draws from the Oregon point to an unnamed point in northern Utah: a plain arc, not a road; no town named.",
          "push 3%", gfx="map", note="No route and no pickup town: the complaint is reported to say Perry, the narration says [home town]."),
        S(None, "map", None, "Close on the arc's Utah end: a plain point, unnamed.", "static", gfx="map"),
    ],
    "02.05": [
        S(3.2, "3d", "girl_room.doorway", "From the hall, her door half open, a line of hall light on the floor.", "static"),
        S(3.0, "3d", "lake_town.porch", "The porch light on at night, the steps empty.", "push 2%", dial=N),
        S(3.0, "3d", "lake_town.street", "Insert from the same plate: the last lamps at the end of the street, the lake beyond.", "static",
          dial={"TIME": "dusk"}, note="Crop of the 2560x1440 render."),
        S(None, "3d", "lake_town.lake", "The black lake, the range barely there: the frame the film's last shot returns to at dawn.", "drift right 2%",
          dial=N, hero=True),
    ],
    "02.06": [
        S(2.0, "3d", "canyon_river.road", "End of dusk: the road curving along the river, the guardrail, tail lights small and far ahead.", "drift right 3%",
          words="LOGAN CANYON, UTAH", gfx="supers"),
        S(1.4, "3d", "canyon_river.road", "Insert from the same plate: the guardrail and the black river below it.", "static",
          note="Crop of the 2560x1440 render."),
        S(1.6, "3d", "canyon_river.away", "Long lens: the dull tail lights about to pass out of sight round the bend.", "static"),
        S(None, "3d", "canyon_river.water", "Straight down on black water: rings spreading, a small amber glow sinking under the surface at frame point P.",
          "static", hero=True, note="A 24-frame render (rings spread, glow descends). Amber masked after the grade so it reads amber, not white."),
    ],
    "02.07": [
        S(2.4, "3d", "canyon_river.water_gone", "The same frame: the rings fading, the glow gone. Amber leaves the film here until 05.03.", "match:prev"),
        S(None, "3d", "canyon_river.water_close", "Closer through the black water: the phone itself under the surface, its screen dark, at P.", "static", hero=True,
          note="New camera: the phone at the size and place of the basement phone (05-02). Cold and stylised, never a find on a river bed."),
    ],
    "02.08": [
        S(2.2, "3d", "desert_road.night_away", "'The vehicle continued toward Oregon': low on the centre line, one pair of dull tail lights small in the dark.",
          "push 2%", dial=N),
        S(1.3, "3d", "desert_road.night_away", "Insert from the same plate: the tail lights alone, dull and small.", "static", dial=N,
          note="Crop of the 2560x1440 render."),
        S(2.8, "map", None, "The plain arc runs on west across Idaho into Oregon; the map pulls back until both ends sit in frame, far apart.",
          "pull back 5%", gfx="map"),
        S(None, "gfx", "search_desk.map", "'Where was she?': the searchers' board, pins and thread all inside Utah; half a beat held.", "static",
          gfx="search_pins"),
    ],
    # ------------------------------------------------------------------ 03 A HOUSE IN OREGON
    "03.01": [
        S(4.5, "3d", "house_exterior.wide", "EST. Low across the road, dry grass and the wire fence in front; the dark house small under a big sky; no light in it.",
          "push 3%", dial=N0, words="A HOUSE IN OREGON / HUNTINGTON, OREGON / 2025", gfx="supers"),
        S(None, "doc", "evidence_table.page", "A fresh page slides into the lamp's pool, nothing marked.", "push 2%", gfx="records"),
    ],
    "03.02": [
        S(3.0, "3d", "house_exterior.approach", "Porch, the closed door, the small basement window at ground level, dark.", "push 3%", dial=N0),
        S(2.2, "3d", "house_exterior.door", "'Not allowed to leave': the front door, closed.", "static", dial=N),
        S(2.8, "3d", "house_exterior.window", "Low on the basement window: dusty glass, grass blades, no light behind it.", "static", dial=N0),
        S(None, "3d", "basement_room.stairs_door", "'Including in the basement': the closed door from the foot of the stairs, a line of cold light under it.",
          "push 3%", dial={"PHONE": "off"}),
    ],
    "03.03": [
        S(6.0, "3d", "house_exterior.high", "The lot from high above and far off, no light anywhere.", "static", dial=N0,
          note=HARD.format(what="an anonymous house far away, outside, at night")),
        S(None, "3d", "house_exterior.road_far", "From far down the valley: the house a dark speck in the hills.", "static", dial=N0,
          note=HARD.format(what="an anonymous house far away, outside, at night")),
    ],
    "03.04": [
        S(4.4, "doc", "evidence_table.page", "The release; a pale mark under its own presumption-of-innocence sentence.", "push 2%", words="release text",
          gfx="records", note="Only if that sentence is in the verified text; otherwise unmarked."),
        S(3.9, "3d", "courtroom.wide", "'Not findings made after a trial': the empty courtroom from the back of the gallery, cold window light.", "push 2%"),
        S(None, "3d", "search_desk.deputy", "'The danger investigators believed she was facing': the deputy from behind at the lamp, the board beyond.",
          "drift left 2%"),
    ],
    "03.05": [
        S(4.0, "3d", "map_table.string_low", "Low along a paper map: a taut cold string from the Utah pin running away into blur toward Oregon.",
          "drift right 4%", dial={"STRING": "cold"}, hero=True),
        S(3.8, "gfx", "search_desk.map", "'A missing-person report': the board, pins and thread only in Utah, its west side bare.", "push 2%",
          gfx="search_pins"),
        S(None, "map", None, "'A place nobody could locate': a straight cold ruler joins [home town] to Huntington.", "static", gfx="map",
          note="No mileage on screen, ever."),
    ],
    "03.06": [
        S(None, "type", "map_table.string_low", "The counter rises over the cold string, its digits rolling up from blank.", "push 2%",
          dial={"STRING": "cold"}, gfx="counter"),
    ],
    "03.07": [
        S(0.8, "type", "basement_room.window", "'A week.': the high window from inside, night.", "static", dial={"TIME": "night", "PHONE": "off"},
          words="7", gfx="counter"),
        S(0.8, "type", "lake_town.porch", "'A month.': the porch light in Utah.", "static", dial=N, words="30", gfx="counter"),
        S(None, "type", "basement_room.window", "'Then a year.': the same window, pale day.", "static", dial={"TIME": "day", "PHONE": "off"},
          words="365", gfx="counter"),
    ],
    "03.08": [
        S(None, "3d", "search_desk.folders", "'Still, the search had not stopped.': the folders in the lamp's pool; a second of silence after.", "push 2%"),
    ],
    # ------------------------------------------------------------------ 04 THE SEARCH DID NOT STOP
    "04.01": [
        S(4.5, "3d", "search_desk.wide", "EST. A small county office at night: the desk an island under its lamp, the map board behind, the deputy working.",
          "push 3%", words="THE SEARCH DID NOT STOP / [home county], UTAH / AUGUST 2025", gfx="supers"),
        S(3.6, "gfx", "search_desk.calendar", "The wall calendar's August 2025 page, past days crossed in thin pencil.", "push 2%", words="AUGUST 2025",
          gfx="calendar"),
        S(4.2, "doc", "evidence_table.page", "The FBI statement typeset from verified text; a mark under its words about leads from across the country and abroad.",
          "push 2%", words="statement text", gfx="records"),
        S(4.0, "map", None, "The map widens to the continent: cold points arrive across the United States and lines run off its edges.",
          "pull back 6%", gfx="map_continent"),
        S(None, "gfx", "search_desk.map", "Pins arrive one after another on the board and past its edges; none is ever put at Huntington.", "static",
          gfx="search_pins"),
    ],
    "04.02": [
        S(4.3, "3d", "search_desk.deputy", "The deputy from behind at the desk, the board beyond.", "drift right 2%"),
        S(None, "3d", "game_table.ring_out", "'She reportedly believed the police were no longer looking': one pawn alone at the edge of the dark, the ring soft in the lamp behind.",
          "push 2%"),
    ],
    "04.03": [
        S(None, "gfx", None, "Split frame: left the lit map board, right the dark basement window from outside; a thin cold gap between; the panels part from the centre in 12 frames.",
          "static", gfx="split_frame", note="Plates: search_desk.map; house_exterior.window (night, AMBER=0)."),
    ],
    "04.04": [
        S(None, "gfx", None, "Split, left lit: the deputy at the desk, then (at 3 s) the porch light in Utah; the right panel dim.", "push 2%",
          gfx="split_frame", note="Plates: search_desk.deputy; lake_town.porch (night); house_exterior.window (night, AMBER=0)."),
    ],
    "04.05": [
        S(None, "gfx", None, "Split, right lit: the basement window from inside at night; the left dims. No figure.", "push 2%", gfx="split_frame",
          note="Plates: basement_room.window (night, PHONE=off); search_desk.deputy."),
    ],
    "04.06": [
        S(5.0, "gfx", "search_desk.calendar", "The months, not her: pages flip SEPTEMBER 2025 to MARCH 2026, each crossed through.", "static",
          words="SEPTEMBER 2025 … MARCH 2026", gfx="calendar"),
        S(None, "3d", "girl_room.wide", "Her room in Utah, unchanged.", "push 2%"),
    ],
    "04.07": [
        S(4.4, "gfx", "search_desk.calendar", "Pages flip APRIL to OCTOBER 2026 and stop.", "static", words="OCTOBER 2026", gfx="calendar",
          note="No day number: the exact day is not verified."),
        S(3.4, "map", None, "The same cold ruler between the two places: nothing has moved in seventeen months.", "static", gfx="map"),
        S(None, "3d", "basement_room.stairs_door", "'A small opening': the line of light under the closed door.", "push 4%", dial={"PHONE": "off"}),
    ],
    # ------------------------------------------------------------------ 05 THE PHONE WITH NO CELL SERVICE
    "05.01": [
        S(3.8, "photo", None, "EST. Licensed photograph C12 or C14: Huntington in its dry hills, from far off, graded cold.", "push 3%",
          words="THE PHONE WITH NO CELL SERVICE / HUNTINGTON, OREGON / 2026", gfx="supers", over="frame",
          note="Every frame checked: no house, address or person identifiable. Fallback: house_exterior.road_far (night, AMBER=0)."),
        S(None, "3d", "basement_room.phone", "Macro: the phone on the blanket, its glass black, at frame point P: the same size and place as the river phone.",
          "static", dial={"PHONE": "dark"}, hero=True),
    ],
    "05.02": [
        S(3.6, "gfx", "basement_room.phone", "The screen wakes cold white: empty bars; its light is cold.", "push 2%", dial={"PHONE": "dark"},
          words="NO SERVICE", gfx="phone_status"),
        S(2.4, "3d", "house_exterior.high", "The lot alone in the dark: no network reaches it.", "static", dial=N0),
        S(None, "3d", "canyon_river.water_close", "Cut back to the first phone, dead under the river, on the same pixel.", "static", hero=True),
    ],
    "05.03": [
        S(None, "gfx", "basement_room.phone", "RESET: the blanket phone on the same pixel; the Wi-Fi mark lights amber and the spill warms the blanket: the first amber since Logan Canyon.",
          "match:prev", dial={"PHONE": "on"}, words="Wi-Fi CONNECTED", gfx="phone_status", hero=True,
          note="PHONE=dark and PHONE=on rendered with identical seeds; P registered to canyon_river.water_close."),
    ],
    "05.04": [
        S(None, "3d", "house_exterior.window", "From outside, the basement window glows amber behind dusty glass.", "push 2%", dial=N1),
    ],
    "05.05": [
        S(3.8, "3d", "house_exterior.high", "05.02's frame again, now with its one amber point.", "static", dial=N1, note="Registered to the AMBER=0 render."),
        S(3.6, "gfx", None, "Wordless paths: a grey dashed line from a phone mark toward a tower glyph stops short; amber arcs rise off the phone and leave the frame.",
          "push 3%", gfx="phone_status", note="No labels, no router, no network name: nothing about how she reached Wi-Fi."),
        S(None, "map", None, "An amber point in Oregon at the end of the cold ruler: the signal exists; the search cannot see it.", "push 2%", gfx="map"),
    ],
    "05.06": [
        S(5.0, "3d", "basement_room.stairs_door", "The closed door above; the amber stays below, out of frame.", "static", dial={"PHONE": "off"},
          note="The same render as chapters 3-4: the phone's spill is out of frame."),
        S(None, "3d", "house_exterior.road_far", "Far down the valley, the house a speck with one amber point.", "push 2%", dial=N1),
    ],
    "05.07": [
        S(3.8, "3d", "basement_room.figure", "Her one appearance: the small hooded statue from behind, bent toward the glow; no face; hands hidden.", "push 2%",
          note="Level and from behind; checked enlarged. If a face or a loose hand reads, use basement_room.phone (PHONE=on) instead."),
        S(None, "gfx", "basement_room.phone", "The screen fills with a plain player list; her row's dot amber.", "push 3%", dial={"PHONE": "on"}, gfx="lobby"),
    ],
    "05.08": [
        S(None, "gfx", None, "The lobby full frame: ten grey rows, blank bars, no names, nothing from any real game; her dot amber.", "push 4%",
          gfx="lobby"),
    ],
    "05.09": [
        S(None, "3d", "game_table.top", "'It was Among Us.': the ring straight down; music out for one beat.", "static"),
    ],
    # ------------------------------------------------------------------ 06 THE STRANGER IN AMONG US
    "06.01": [
        S(5.5, "3d", "game_table.ring", "EST. The ring of pawns under the lamp: a new world with no place in it.", "push 3%",
          words="THE STRANGER / OCTOBER 2026", gfx="supers", note="Chapter super without the game's name: open question for the author."),
        S(5.0, "3d", "game_table.shadow", "'Secretly trying to sabotage': the one wrong shadow.", "static"),
        S(None, "3d", "game_table.two", "'Deciding whom to trust': two pawns a little way out of the ring, turned toward each other, cold.", "push 2%"),
    ],
    "06.02": [
        S(3.5, "gfx", None, "The lobby: two grey rows lit; an amber line draws between them.", "static", gfx="lobby"),
        S(None, "3d", "game_table.two", "The two pawns again; a thin amber thread draws on the table between them.", "push 3%", gfx="table_thread",
          note="No day number for 'mid-October'."),
    ],
    "06.03": [
        S(3.2, "gfx", "gamer_room.screen", "The other player's monitor: the same lobby, her row amber.", "push 2%", gfx="lobby"),
        S(None, "gfx", None, "'Compressed ... into a single line': the ten rows fold up into one row.", "static", gfx="lobby"),
    ],
    "06.04": [
        S(None, "3d", "game_table.chain", "The single row breaks into four words that settle under four unlit pieces: the documented sequence.", "push 2%",
          dial={"LIT": "0"}, words="GIRL · OTHER PLAYER · PARENT · FBI", gfx="chain_words"),
    ],
    "06.05": [
        S(4.2, "gfx", None, "The amber line leaves the lobby for a second plain panel (another platform): blank, no messages, one amber dot.", "static",
          gfx="platform_panel"),
        S(3.8, "gfx", "gamer_room.screen", "The other player's monitor: the same blank panel and its amber dot.", "push 2%", gfx="platform_panel"),
        S(3.8, "3d", "basement_room.phone", "Her end: the amber screen on the blanket.", "static", dial={"PHONE": "on"}),
        S(4.4, "map", None, "On 'a man's home in Oregon' the Oregon outline lights faint amber; the line leaves it by rising out of the map plane into the dark, never toward a place.",
          "push 3%", gfx="map", note="The other player is never placed."),
        S(None, "3d", "house_exterior.window", "The basement window's glow from outside.", "static", dial=N1),
    ],
    "06.06": [
        S(None, "gfx", None, "The split returns: left the search office working, right the house from high with its amber point; the gap pulses once.",
          "static", gfx="split_frame", note="Plates: search_desk.wide; house_exterior.high (night, AMBER=1)."),
    ],
    "06.07": [
        S(4.0, "3d", "gamer_room.headset", "The headset on the desk, the screen soft behind.", "push 2%"),
        S(None, "gfx", "gamer_room.screen", "The blank panel on the monitor, its amber dot steady; the held silence after 'could not leave' lands here.",
          "static", gfx="platform_panel"),
    ],
    "06.08": [
        S(None, "3d", "gamer_room.chair", "The empty chair pulled in at the desk, the screen's light on its back.", "static", dial={"CHAIR": "desk"}),
    ],
    "06.09": [
        S(2.5, "3d", "gamer_room.chair", "The same frame: the chair now turned toward the door. The hand-off, with no one in it.", "match:prev",
          dial={"CHAIR": "door"}),
        S(None, "3d", "gamer_room.door", "'That player did something crucial': from the desk to the open door and the lit hallway.", "push 3%"),
    ],
    # ------------------------------------------------------------------ 07 THE PERSON WHO LISTENED
    "07.01": [
        S(None, "3d", "gamer_room.desk", "EST. The desk at night, somewhere else, never placed; the chair turned to the door.", "push 3%",
          words="THE PERSON WHO LISTENED", gfx="supers", note="No place and no date: the other family is never located; the hand-off date is not verified."),
    ],
    "07.02": [
        S(None, "3d", "gamer_room.parent", "The adult from behind in the cool-white hall, phone at the ear, arm and hand attached.", "static"),
    ],
    "07.03": [
        S(3.4, "3d", "call_room.speaker", "The moment the tip lands: the speakerphone's small light turns from cold to amber.", "static",
          gfx="speaker_light"),
        S(None, "3d", "call_room.listen", "'People who could take action': the listener in the screen's light.", "push 2%"),
    ],
    "07.04": [
        S(3.8, "3d", "game_table.chain", "'No single person in this chain solved the case on their own': the four pieces, words faint under each.", "static",
          dial={"LIT": "0"}, words="GIRL · OTHER PLAYER · PARENT · FBI", gfx="chain_words"),
        S(3.3, "3d", "game_table.chain", "'The teenager had to make contact': the first piece lights, an amber rim.", "match:prev", dial={"LIT": "1"},
          words="GIRL", gfx="chain_words", note="LIT=1-3 composited from the LIT=0 and LIT=4 renders with per-piece mattes."),
        S(3.4, "3d", "game_table.chain", "'Another child had to take the disclosure seriously': the second lights.", "match:prev", dial={"LIT": "2"},
          words="OTHER PLAYER", gfx="chain_words"),
        S(3.2, "3d", "game_table.chain", "'An adult had to involve law enforcement': the third.", "match:prev", dial={"LIT": "3"}, words="PARENT",
          gfx="chain_words"),
        S(3.2, "3d", "game_table.chain", "'Investigators had to assess the information': the dark block lights; all four.", "match:prev", dial={"LIT": "4"},
          words="FBI", gfx="chain_words"),
        S(None, "3d", "search_desk.folders", "'Against an active missing-person case': the folders still open under the lamp.", "push 2%"),
    ],
    "07.05": [
        S(5.0, "3d", "gamer_room.chair", "The empty chair turned to the door: the player stayed home.", "push 2%", dial={"CHAIR": "door"}),
        S(None, "3d", "house_exterior.road_far", "The house far down the valley with its amber point: nobody travelled to it.", "static", dial=N1),
    ],
    "07.06": [
        S(None, "3d", "game_table.chain", "All four lit in a row.", "push 3%", dial={"LIT": "4"}),
    ],
    "07.07": [
        S(3.6, "gfx", "search_desk.calendar", "The November 2026 page with the 1st ringed; the counter climbs to 521.", "push 2%",
          words="NOVEMBER 2026 · 521", gfx="calendar+counter"),
        S(3.4, "gfx", None, "The timeline: four nodes in a line, only the first lit amber.", "static", words="TIP", gfx="timeline"),
        S(3.4, "map", None, "'Possible location': a soft cold zone over eastern Oregon, no point, no town.", "push 2%", gfx="map"),
        S(None, "gfx", "call_room.screen", "The call window waiting: empty tiles, a flat cold line: not yet confirmed.", "static", gfx="call_window"),
    ],
    "07.08": [
        S(None, "gfx", "call_room.over", "'So investigators listened to a call.': the call window goes live, the amber waveform moving.", "push 2%",
          gfx="call_window"),
    ],
    # ------------------------------------------------------------------ 08 NOVEMBER FIRST
    "08.01": [
        S(5.0, "3d", "call_room.wide", "EST. The cold open's first frame returns: the loop is paid.", "push 3%", words="NOVEMBER FIRST / NOVEMBER 1, 2026",
          gfx="supers", hero=True),
        S(None, "gfx", "call_room.screen", "The call window: blurred tiles, the amber waveform.", "push 2%", gfx="call_window"),
    ],
    "08.02": [
        S(4.0, "doc", "evidence_table.page", "The record; a mark under 'May 2025' in its verified words.", "push 2%", words="record text", gfx="records"),
        S(3.6, "map", None, "'Taken from Utah to Oregon': the plain cold arc redraws fast between the two points.", "static", gfx="map"),
        S(3.4, "3d", "canyon_river.water_gone", "'Her phone had been thrown into a river': the black water, rings fading.", "static"),
        S(4.6, "gfx", "call_room.over", "'Told she could not leave': over the shoulder to the call window, the waveform low and steady.", "static",
          gfx="call_window"),
        S(None, "3d", "call_room.wide", "'Violence inside the home': the room listening, wide and still; score down to room tone.", "static",
          note="Sensitive line: the picture stays with the listeners; no basement, no door."),
    ],
    "08.03": [
        S(6.0, "gfx", "call_room.screen", "The call window, tiles blurred, waveform low and steady.", "static", gfx="call_window",
          note=HARD.format(what="the call window and one listener")),
        S(None, "3d", "call_room.listen", "The listener in profile, still.", "static", note=HARD.format(what="the call window and one listener")),
    ],
    "08.04": [
        S(None, "3d", "map_table.string_low", "RESET: the cold string between the pins.", "static", dial={"STRING": "cold"}),
    ],
    "08.05": [
        S(3.6, "gfx", "search_desk.map", "Months of cold pins and thread on the board, all in Utah.", "drift left 2%", gfx="search_pins"),
        S(None, "3d", "search_desk.wide", "The office at night, the lamp still on.", "push 2%"),
    ],
    "08.06": [
        S(5.0, "3d", "map_table.string_low", "HERO: the same low frame; the string is amber end to end: the gap closes.", "drift right 4%",
          dial={"STRING": "amber"}, hero=True, note="Real 48-frame camera move along the string."),
        S(4.0, "map", None, "The ruler turns amber from Oregon to Utah; the soft zone over eastern Oregon tightens to one point.", "push 3%",
          words="HUNTINGTON, OREGON", gfx="map"),
        S(None, "3d", "house_exterior.high", "'A specific location': the lot and its one amber point.", "push 2%", dial=N1),
    ],
    "08.07": [
        S(None, "3d", "courtroom.wide", "'Courts do that.': the empty courtroom, cold window light.", "push 2%"),
    ],
    "08.08": [
        S(None, "gfx", None, "The timeline: VIDEO CALL lights, then POLICE RESPONSE.", "static", words="TIP · VIDEO CALL · POLICE RESPONSE",
          gfx="timeline"),
    ],
    "08.09": [
        S(None, "3d", "desert_road.day_response", "The cold open's flash-forward, now in its place: two patrol cars heading for the horizon.", "push 3%",
          dial={"TIME": "afternoon"}, note="'That afternoon' has no source; the picture is daylight only because the narration says so."),
    ],
    # ------------------------------------------------------------------ 09 THE RESCUE
    "09.01": [
        S(5.0, "3d", "house_exterior.wide", "EST. The film's first daylight at the house: flat overcast, the house small on its lot; no cars at the house, no people.",
          "push 2%", dial=DAY0, words="THE RESCUE / HUNTINGTON, OREGON / NOVEMBER 1, 2026", gfx="supers"),
        S(1.2, "3d", "house_exterior.door", "The front door, closed, at night, for one second.", "static", dial=N),
        S(3.6, "3d", "house_exterior.door", "HERO MATCH CUT: the same frame by day, the door standing open; nobody.", "match:prev", dial=DAY0, hero=True),
        S(None, "doc", "evidence_table.page", "The FBI statement; a mark under 'safely recovered'.", "push 2%", words="statement text", gfx="records",
          note="Only if verified; otherwise unmarked."),
    ],
    "09.02": [
        S(None, "map", None, "The Huntington point stops pulsing and turns cold white, steady, like the Utah pin: the signal is no longer needed.",
          "static", gfx="map", note="09.02 has no source in the fact-check: the picture asserts nothing about custody or care."),
    ],
    "09.03": [
        S(4.6, "3d", "desert_road.stop", "Two vehicles on the gravel shoulder, small in a wide frame, doors closed, nobody.", "push 2%",
          dial={"TIME": "stop"}, words="ONTARIO, OREGON", gfx="supers",
          note="If 'arrested separately' is not confirmed, this line's picture becomes the timeline."),
        S(None, "3d", "desert_road.stop", "Insert from the same plate: the patrol car's light bar and windscreen, cold white-blue, no one visible.", "static",
          dial={"TIME": "stop"}, note="Crop of the 2560x1440 render. No distance on screen."),
    ],
    "09.04": [
        S(5.8, "3d", "basement_room.room", "The empty room in pale daylight: no glow, no phone.", "static", dial={"TIME": "day", "PHONE": "off"}),
        S(None, "3d", "basement_room.window", "The high window from inside, by day.", "push 2%", dial={"TIME": "day", "PHONE": "off"}),
    ],
    "09.05": [
        S(3.95, "gfx", None, "RESET (recovery): the fourth node lights; all four steady.", "static",
          words="TIP · VIDEO CALL · POLICE RESPONSE · SAFE RECOVERY", gfx="timeline"),
        S(None, "map", None, "The swell, no voice: the map pulls back; both places cold white and still, the ruler amber between them.", "pull back 6%",
          gfx="map"),
    ],
    "09.06": [
        S(None, "type", "map_table.string_low", "The counter over the amber string stops.", "push 2%", dial={"STRING": "amber"}, words="521 / DAYS MISSING",
          gfx="counter"),
    ],
    "09.07": [
        S(None, "type", "map_table.string_low", "'She was no longer missing.': the word MISSING lifts away.", "static", dial={"STRING": "amber"},
          words="521 DAYS", gfx="counter", note="No cut: continues the previous shot."),
    ],
    # ------------------------------------------------------------------ 10 WHAT THE COURT RECORD SAYS
    "10.01": [
        S(5.5, "type", "evidence_table.overhead", "EST. The record desk from above: a clean page slides under the lamp; the first legal step rises over the dark edge.",
          "push 2%", words="WHAT THE COURT RECORD SAYS / NOV 2 — COMPLAINT FILED", gfx="supers+legal_steps"),
        S(5.6, "doc", "evidence_table.page", "The release; a mark under the charge's words as spoken.", "push 2%", words="release text", gfx="records"),
        S(None, "3d", "courtroom.wide", "The empty courtroom, cold window light.", "push 2%", note="No map: nothing pictures the charged act."),
    ],
    "10.02": [
        S(3.2, "photo", None, "Licensed photograph C19: the federal courthouse in Boise at dusk, graded cold.", "push 3%", words="BOISE, IDAHO",
          gfx="supers", over="frame", note="Fallback: courtroom.bench carrying both lines."),
        S(None, "type", "courtroom.bench", "The bench and the empty chair, low.", "static", words="NOV 4 — FIRST APPEARANCE", gfx="legal_steps"),
    ],
    "10.03": [
        S(5.0, "doc", "evidence_table.page_foot", "The complaint in soft focus: nothing legible, nothing marked; no name, initials or victim designation in frame.",
          "push 2%", gfx="records"),
        S(5.0, "doc", "evidence_table.page", "The online-spaces warning in verified text; a mark under it.", "push 2%", words="statement text", gfx="records",
          note="The fact-check found this wording in the FBI's statement, not the Justice Department's: mark whichever record carries it."),
        S(4.5, "3d", "game_table.ring", "'None of that means the game...': the ring under the lamp.", "drift left 2%"),
        S(4.5, "3d", "game_table.two", "'Its documented role': the two pawns and the amber thread.", "push 2%", gfx="table_thread"),
        S(None, "3d", "game_table.chain", "'Connecting the missing girl with another player who helped raise the alarm': the first two pieces lit.", "static",
          dial={"LIT": "2"}, words="GIRL · OTHER PLAYER", gfx="chain_words"),
    ],
    "10.04": [
        S(5.5, "3d", "courtroom.table", "The empty defence table and chair, the bench soft beyond.", "push 2%"),
        S(5.6, "doc", "evidence_table.page", "A mark under the record's 'presumed innocent' sentence.", "push 2%", words="record text", gfx="records",
          note="Only if verified."),
        S(None, "type", "courtroom.wide", "The empty courtroom; the date of the narration's last word.", "static", words="NOVEMBER 7, 2026", gfx="story_type"),
    ],
    "10.05": [
        S(3.7, "gfx", "search_desk.calendar", "The November 2026 page, the 2nd and the 4th ringed.", "push 2%", words="NOVEMBER 2026", gfx="calendar",
          note="Nothing on the page says nothing happened after 7 November (an indictment is reported for 10 November)."),
        S(None, "3d", "search_desk.folders", "The folders still open under the lamp.", "static"),
    ],
    "10.06": [
        S(None, "gfx", None, "The timeline, all four nodes steady.", "static", words="TIP · VIDEO CALL · POLICE RESPONSE · SAFE RECOVERY", gfx="timeline"),
    ],
    # ------------------------------------------------------------------ 11 WHAT THE GAME DID
    "11.01": [
        S(4.5, "3d", "game_table.ring", "EST. The ring under the lamp.", "push 3%", words="WHAT THE GAME DID — AND DID NOT — DO", gfx="supers"),
        S(None, "3d", "game_table.top", "The ring from straight above.", "static"),
    ],
    "11.02": [
        S(None, "3d", "game_table.shadow", "'A good headline': the wrong shadow.", "static"),
    ],
    "11.03": [
        S(3.0, "3d", "game_table.two", "'A chance connection': the two pawns and the thread.", "push 2%", gfx="table_thread"),
        S(3.0, "3d", "relay_void.line", "RESET, a new world: four objects in four dark pools on a black floor; the first, her phone, lit amber.", "push 2%",
          dial={"LIT": "1000"}),
        S(3.4, "3d", "relay_void.headset", "'Another young person believed the warning': the headset's pool wakes, an amber rim on its edge.", "static",
          dial={"LIT": "1100"}),
        S(2.6, "3d", "relay_void.handset", "'A parent involved the FBI': a household phone lying face down, its pool lit.", "static", dial={"LIT": "1110"}),
        S(2.6, "3d", "relay_void.laptop", "'Investigators verified crucial details': an open laptop, a blank cold glow, an amber edge.", "static",
          dial={"LIT": "1111"}),
        S(None, "3d", "house_exterior.door", "'And police went to the home': the open door by day.", "static", dial=DAY0),
    ],
    "11.04": [
        S(3.0, "3d", "relay_void.line", "'Those pieces fit together': all four pools lit, a thread of amber light on the floor joining them; the four words under the pools.",
          "static", dial={"LIT": "1111"}, words="GIRL · OTHER PLAYER · PARENT · FBI", gfx="chain_words"),
        S(None, "3d", "relay_void.line", "'Remove any one of them': the third pool dark, the thread broken after it, PARENT dimmed.", "match:prev",
          dial={"LIT": "1101"}, words="GIRL · OTHER PLAYER · PARENT · FBI", gfx="chain_words"),
    ],
    "11.05": [
        S(4.2, "gfx", None, "Online spaces: the lobby with every row cold, no amber.", "push 3%", gfx="lobby"),
        S(4.4, "map", None, "North America at night: many faint cold points, the wider digital world.", "pull back 5%", gfx="map_continent"),
        S(4.4, "map", None, "'A route to help': one path among the points lights amber.", "static", gfx="map_continent"),
        S(None, "3d", "gamer_room.desk", "'Not ... an emergency service': an ordinary desk at night.", "push 2%"),
    ],
    "11.06": [
        S(3.5, "3d", "relay_void.line", "The chain restored, every pool lit.", "push 2%", dial={"LIT": "1111"}),
        S(None, "3d", "call_room.speaker", "'People equipped to respond': the speakerphone's light, amber.", "push 2%", gfx="speaker_light"),
    ],
    # ------------------------------------------------------------------ 12 DAY 521
    "12.01": [
        S(None, "type", "lake_town.lake", "EST. The lake at night, the far range a line; the number rises alone as it is spoken.", "push 2%", dial=N,
          words="DAY 521 / [home town], UTAH → 521", gfx="supers+counter"),
    ],
    "12.02": [
        S(3.8, "map", None, "Both places on the map; each date sets under its place as spoken; the ruler between them, cold.", "drift left 3%",
          words="MAY 29, 2025 · NOVEMBER 1, 2026", gfx="map"),
        S(None, "gfx", None, "Two calendar pages side by side: MAY 2025 with the 29th ringed, NOVEMBER 2026 with the 1st ringed.", "static",
          words="MAY 2025 · NOVEMBER 2026", gfx="calendar"),
    ],
    "12.03": [
        S(5.5, "gfx", None, "'A short number on a screen': 521 small squares, one per day, by month: the whole stretch at once.", "pull back 8%",
          gfx="day_grid"),
        S(None, "3d", "lake_town.porch", "'For her or her family': the porch light on, the steps empty.", "static", dial=N),
    ],
    "12.04": [
        S(4.0, "3d", "search_desk.wide", "'The investigation continued'.", "push 2%"),
        S(4.0, "3d", "gamer_room.chair", "'Reached someone who paid attention'.", "push 2%", dial={"CHAIR": "door"}),
        S(None, "gfx", None, "'Found alive': the last square of the grid fills.", "push 2%", words="521", gfx="day_grid"),
    ],
    "12.05": [
        S(None, "3d", "map_table.string_low", "The amber string between the two pins, low and close; the 1.5 s of silence lands on it.", "drift right 3%",
          dial={"STRING": "amber"}, hero=True, note="Second use of the hero move (its later frames)."),
    ],
    "12.06": [
        S(None, "3d", "lake_town.lake", "'Other people listened, and acted': the night lake, still.", "push 1%", dial=N, hero=True),
    ],
    "12.07": [
        S(5.01, "3d", "lake_town.dawn_lake", "Match cut on the same framing: the first pale sky over the lake behind the mountains: the day the search ended.",
          "match:prev", dial={"TIME": "dawn"}, hero=True),
        S(6.0, "type", "lake_town.dawn_lake", "No voice: the last words of the film rise over the dawn and hold.", "push 1%", dial={"TIME": "dawn"},
          words="FOUND SAFE", gfx="story_type", note="No cut: continues the previous shot."),
        S(None, "3d", "lake_town.dawn_lake", "FOUND SAFE leaves; the clean dawn held for the end screen; the final note decays.", "push 1%",
          dial={"TIME": "dawn"}, note="No cut. End-screen plate."),
    ],
}
