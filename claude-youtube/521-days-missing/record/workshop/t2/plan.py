"""T2 'The distance' shot data (consolidated). Shot = (seconds or None for the remainder, kind, source, what we see, move, words)."""
import json

TIMING = "/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/timing_scratch.json"
lines = {l["id"]: l for l in json.load(open(TIMING))}
CH_OFF = {"01": 1.5, "02": 12.5, "03": 15.5, "04": 19.5, "05": 23.0, "06": 27.5, "07": 32.0,
          "08": 35.5, "09": 38.5, "10": 44.5, "11": 47.5, "12": 50.5}
EXC = {"06.08": 29.0, "06.09": 29.0, "09.06": 41.5, "09.07": 41.5, "12.06": 52.0, "12.07": 52.0}
END_HOLD = 14.0
TITLE = 8.0
def off(i): return EXC.get(i, CH_OFF[i[:2]])
S = {}
EST = "EST"   # marks a chapter's establishing shot

# ---------------- 01 THE CALL (cold open) ----------------
S["01.01"] = [
 (3.0, "3d", "call_room.wide", "the dark meeting room, one lit island at the open laptop, three agents as rim-lit shapes", "push in 3%", "NOVEMBER 1, 2026 (from 0.5 s, on the dark wall)"),
 (4.5, "gfx", "call_room.screen + G7", "the call window: two tiles of blurred shapes, an AMBER waveform moving under them (the film's first amber)", "push 2%; waveform live", ""),
 (None, "3d", "call_room.listen", "the seated agent in profile, the screen's light on the face", "drift right 2%", "521 / DAYS MISSING (G3 arrives on \"521 days\")"),
]
S["01.02"] = [
 (4.5, "3d", "game_table.ring", "ten plain pawns in a ring under one lamp in black space", "push in 4%", ""),
 (None, "3d", "game_table.shadow", "cut on \"Among Us\": the one pawn whose shadow falls the wrong way; music out for one beat", "static", ""),
]
S["01.03"] = [
 (4.0, "map", "G1, Utah", "\"disappeared from Utah\": state outlines draw on in cold light; a cold-white pin at [home town]", "map drifts west", "UTAH · [home town]"),
 (4.0, "map", "G1, Utah → Oregon", "the map travels west across the whole of Idaho; a small AMBER point waits in eastern Oregon", "pan west", "OREGON"),
 (None, "3d", "house_exterior.high (night, AMBER=1)", "a lot isolated in darkness, one amber point at ground level", "tilt down 3%", ""),
]
S["01.04"] = [
 (4.5, "3d", "gamer_room.door", "from an unseen desk toward an open door and a lit hallway: another home, never placed", "push 3%", ""),
 (4.5, "doc", "evidence table + G13 (complaint or DOJ release)", "the page soft under the lamp, nothing marked: the court account is held back for chapter 8", "push 3%", "page text"),
 (None, "gfx", "call_room.over + G7", "over the agent's shoulder to the call window; \"a knife\" is heard over this frame only and never drawn", "static", ""),
]
S["01.05"] = [
 (3.4, "3d", "desert_road.day_response (afternoon)", "flash-forward: two generic patrol cars from behind, heading for the horizon", "push 3%", ""),
 (None, "3d", "house_exterior.door (night)", "the front door, closed, porch light off: the frame chapter 9 match-cuts to", "1% push", ""),
]
S["01.06"] = [
 (4.6, "gfx", "G6 phone status, full frame", "an unbranded phone face in the dark; empty bars, cold white", "push 4%", "NO SERVICE"),
 (None, "3d", "game_table.chain (LIT=0)", "four pieces in a line, all dark: the chain before anyone passed anything on", "drift left to right 3%", ""),
]
S["01.07"] = [
 (None, "map", "G1 close on Huntington + G3", "the amber point, the counter beside it; on \"earlier\" its digits begin to roll", "push 2%", "521 / DAYS MISSING"),
]
S["01.T"] = [
 (4.0, "map", "G1 + G3 + G17 title", "the counter rolls 521 → 0 while the map slides east from Oregon to Utah; the title lands on the music's peak", "map slides; digits roll", "521 DAYS MISSING"),
 (None, "map", "G1 settles on [home town]", "counter at 0; the Oregon amber point has gone out behind us as the clock rewound", "settle, 1% push", "0"),
]

# ---------------- 02 THE DAY SHE DISAPPEARED ----------------
S["02.01"] = [
 (3.5, "photo", EST + " C02 [home lake] at [home town] (fallback lake_town.lake dusk)", "the real place: the pale lake band, the range, the town strung along one road", "push 3%", "THE DAY SHE DISAPPEARED"),
 (None, "3d", "lake_town.lake (dusk)", "across the water, a strip of road in front, clean sky", "drift right 3%", "[home town], UTAH / MAY 29, 2025 (as spoken)"),
]
S["02.02"] = [
 (4.0, "3d", "lake_town.porch (dusk)", "the family house: porch light on (cold white), empty steps", "push 3%", ""),
 (4.0, "3d", "girl_room.wide (dusk)", "her room from the doorway, kept as it was; the window's blue", "drift left 2%", ""),
 (4.0, "3d", "girl_room.desk_match (new cam)", "\"a phone that goes silent\": the charging cable with nothing at its end; the empty place sits at frame point P", "static", ""),
 (None, "3d", "girl_room.backpack", "\"belongings left behind\": backpack and jacket, low", "push 2%", ""),
]
S["02.03"] = [
 (5.5, "doc", "evidence table + G13 DOJ release", "a mark draws under \"federal criminal complaint\" as spoken", "push 3%; mark 10 f", "release text"),
 (5.0, "doc", "evidence table + G13, closer", "a mark under \"Huntington, Oregon\"; his name is in the text and is never marked", "drift 2%; mark", "release text"),
 (None, "map", "G1", "a second, cold point in eastern Oregon: both ends of the story on one map for the first time", "pull back 4%", "HUNTINGTON, OREGON"),
]
S["02.04"] = [
 (5.0, "doc", "evidence table + G13", "a mark under the verified phrase for the drive into Utah", "push 3%; mark", "document text"),
 (None, "map", "G1", "a thin cold arc draws from Oregon to an unnamed point in northern Utah (a plain arc, not a road: no route asserted)", "arc draws 48 f, then push 3%", ""),
]
S["02.05"] = [
 (4.5, "3d", "lake_town.street (night)", "the empty main street, lamps receding to the lake", "push 2%", ""),
 (4.5, "3d", "girl_room.doorway", "the door half open, a line of hall light on the floor", "static", ""),
 (None, "3d", "lake_town.road_out (new cam)", "low on the highway at the edge of town, the road leading out toward the canyon and the dark range", "push 3%", ""),
]
S["02.06"] = [
 (3.5, "3d", "canyon_river.road", "the road curving above the river; tail lights small and far ahead", "drift 3%", "LOGAN CANYON, UTAH"),
 (None, "3d", "canyon_river.water", "straight down on black water: rings spreading, a small AMBER glow sinking under the surface, at frame point P", "glow animated down (short render)", ""),
]
S["02.07"] = [
 (2.4, "3d", "canyon_river.water_gone", "match frame: rings fading, no glow. Amber leaves the film here and stays away until 05.03", "static", ""),
 (None, "3d", "girl_room.desk_match", "match cut on P: the empty place on the desk in Utah", "static", ""),
]
S["02.08"] = [
 (3.0, "3d", "desert_road.night_away (night)", "\"The vehicle continued toward Oregon\": low on the centre line, one pair of dull tail lights small in the dark", "push 2%", ""),
 (3.0, "map", "G1", "the arc runs on across Idaho into Oregon; the map pulls back until both ends sit in frame, far apart", "pull back 5%", ""),
 (None, "3d", "lake_town.porch (night)", "\"where was she?\": the porch light still on; half a beat held", "static", ""),
]

# ---------------- 03 A HOUSE IN OREGON ----------------
S["03.01"] = [
 (4.5, "3d", EST + " house_exterior.wide (night, AMBER=0)", "low across the road, grass and fence in front, the dark house small under a big sky; no light in it", "push 3%", "A HOUSE IN OREGON / HUNTINGTON, OREGON / 2025"),
 (None, "doc", "evidence table + G13", "a fresh page slides into the lamp's pool; no marks", "push 3%", "document text"),
]
S["03.02"] = [
 (4.0, "3d", "house_exterior.approach (AMBER=0)", "porch, door, the small basement window at ground level, dark", "push 3%", ""),
 (3.5, "3d", "house_exterior.window (AMBER=0)", "low on the basement window: dusty glass, grass blades, no light behind", "static", ""),
 (None, "3d", "basement_room.stairs_door (PHONE=off)", "the closed door from the foot of the stairs, a line of cold light under it", "push 4%", ""),
]
S["03.03"] = [
 (6.0, "3d", "basement_room.window (night, PHONE=off)", "HARD LINE: only the small high window from inside, night beyond; no figure, no bed, nothing the line names; music down", "locked off", ""),
 (None, "3d", "house_exterior.high (AMBER=0)", "HARD LINE: the lot from high above, no light anywhere; no words, no marks", "locked off", ""),
]
S["03.04"] = [
 (6.0, "doc", "evidence table + G13", "the page; a mark draws under the page's own word \"alleges\" (no stamp, no label)", "push 3%; mark", "document text"),
 (None, "map", "G1", "both ends: the Utah pin, the Oregon point", "pull back 3%", ""),
]
S["03.05"] = [
 (4.5, "3d", "map_table.string_low (NEW STAGE, STRING=cold)", "low along a paper map: a taut cold string from the Utah pin running away into blur toward Oregon", "drift along the string 4%", ""),
 (3.5, "map", "G1 ruler", "a straight cold ruler line joins the two places and the figure writes itself along it", "line draws; 1% push", "339 MILES (once verified)"),
 (None, "3d", "house_exterior.road_far (new cam, night, AMBER=0)", "very long lens from far down the valley: the house a dark speck in dry hills under a huge sky", "push 2%", ""),
]
S["03.06"] = [
 (None, "map", "G1 ruler + G3", "the counter appears at 0 under the ruler and starts to climb", "digits roll", "0 → 6"),
]
S["03.07"] = [
 (0.8, "3d", "basement_room.window (night, PHONE=off)", "\"A week.\" (Oregon)", "static", "7"),
 (0.8, "3d", "lake_town.porch (night)", "\"A month.\" (Utah)", "static", "31"),
 (None, "3d", "basement_room.window (day)", "\"Then a year.\" (Oregon, pale day)", "static", "365"),
]
S["03.08"] = [
 (None, "3d", "search_desk.folders", "\"Still, the search had not stopped.\": folders in the lamp's pool; one second of silence after", "push 2%", ""),
]

# ---------------- 04 THE SEARCH DID NOT STOP ----------------
S["04.01"] = [
 (5.0, "3d", EST + " search_desk.wide", "a small county office at night, the desk an island, the map board behind", "push 3%", "THE SEARCH DID NOT STOP / [home county], UTAH / AUGUST 2025"),
 (4.5, "gfx", "search_desk.calendar + G4", "the wall calendar's August page, past days crossed in thin pencil", "push 3%", "AUGUST 2025"),
 (4.5, "doc", "evidence table + G13 FBI statement", "typeset from verified text; a mark under its words about leads across the country and abroad", "push 3%; mark", "statement text"),
 (None, "map", "G2 North America", "the map widens: cold points spread from Utah across the country, then lines run off its edges", "zoom out (graphic)", ""),
]
S["04.02"] = [
 (4.5, "3d", "search_desk.deputy", "the deputy from behind at the desk, the board beyond", "drift 2%", ""),
 (None, "3d", "basement_room.room (PHONE=off)", "the empty room, lit only by the line under the door and the window", "push 2%", ""),
]
S["04.03"] = [
 (None, "gfx", "G16 split frame", "left: search_desk.map lit; right: house_exterior.window dark; a thin cold gap between", "panels part from centre 12 f", ""),
]
S["04.04"] = [
 (None, "gfx", "G16 split, left lit", "left panel search_desk.deputy, then (at 3 s) lake_town.porch; right panel dim", "left panel pushes 2%", ""),
]
S["04.05"] = [
 (None, "gfx", "G16 split, right lit", "right panel comes up: basement_room.window (night); left dims", "right panel pushes 2%", ""),
]
S["04.06"] = [
 (5.0, "gfx", "G4 pages on search_desk.calendar", "the months, not her: pages flip SEPTEMBER 2025 → MARCH 2026, each crossed through", "a page every 0.7 s", "month names"),
 (None, "3d", "girl_room.wide (dusk)", "the room in Utah, unchanged, waiting", "push 2%", ""),
]
S["04.07"] = [
 (4.5, "gfx", "G4 + G3", "pages flip APRIL → OCTOBER 2026 and stop; the counter climbs to 490", "flip, then hold", "OCTOBER 2026 · 490"),
 (3.5, "map", "G1 ruler", "the same cold line, the same figure: nothing has moved in seventeen months", "static", "339 MILES"),
 (None, "3d", "basement_room.stairs_door (PHONE=off)", "\"a small opening\": the line of light under the door", "push 4%", ""),
]

# ---------------- 05 THE PHONE WITH NO CELL SERVICE ----------------
S["05.01"] = [
 (4.5, "photo", EST + " C12/C14 Huntington (fallback house_exterior.road_far night)", "the real town in its dry hills", "push 3%", "THE PHONE WITH NO CELL SERVICE / HUNTINGTON, OREGON / 2026"),
 (None, "3d", "basement_room.phone (PHONE=dark)", "macro: the phone on the blanket, its glass black, at frame point P (registered to the river and the desk)", "static", ""),
]
S["05.02"] = [
 (4.0, "gfx", "basement_room.phone + G6", "the screen wakes cold white: empty bars; its light is cold", "push 2%", "NO SERVICE"),
 (None, "3d", "house_exterior.high (AMBER=0)", "the lot alone in the dark: no network reaches it", "static", ""),
]
S["05.03"] = [
 (None, "gfx", "basement_room.phone (PHONE=on) + G6", "RESET: the Wi-Fi mark lights AMBER and the spill turns the blanket warm; the first amber since Logan Canyon, at the same point P", "light change between two renders; 2% push", "Wi-Fi CONNECTED"),
]
S["05.04"] = [
 (None, "3d", "house_exterior.window (AMBER=1)", "from outside, the basement window glows amber behind dusty glass", "push 3%", ""),
]
S["05.05"] = [
 (5.0, "3d", "house_exterior.high (AMBER=1)", "05.02's frame again, now with one amber point", "static, registered to 05.02", ""),
 (None, "map", "G1", "an amber point in Oregon; the cold ruler still between it and Utah: the signal exists, the search cannot see it", "push 2%", ""),
]
S["05.06"] = [
 (5.0, "3d", "basement_room.figure", "the small hooded statue from behind, bent toward the glow; no face, hands hidden (her one appearance)", "push 2%", ""),
 (None, "3d", "basement_room.stairs_door (PHONE=on)", "the closed door above; the amber stays below, out of frame", "static", ""),
]
S["05.07"] = [
 (3.5, "gfx", "G4 OCTOBER 2026 + G3", "the October page; the counter at 490", "push 2%", "OCTOBER 2026 · 490"),
 (None, "gfx", "basement_room.phone + G8", "the screen fills with a plain player list; one amber dot marks a live connection", "push 3%", ""),
]
S["05.08"] = [
 (None, "gfx", "G8 lobby, full frame", "ten plain rows, colour dots and blank bars; nothing copied from any game", "push 4%; rows settle", ""),
]
S["05.09"] = [
 (None, "3d", "game_table.top", "\"It was Among Us.\": the ring straight down; music out for one beat", "static", ""),
]

# ---------------- 06 THE STRANGER IN AMONG US ----------------
S["06.01"] = [
 (5.5, "3d", EST + " game_table.ring", "RESET: the ring under the lamp; the one chapter whose super has no place, because it happens nowhere", "push 3%", "THE STRANGER IN AMONG US / OCTOBER 2026"),
 (5.5, "3d", "game_table.shadow", "\"secretly trying to sabotage\": the wrong shadow", "static", ""),
 (None, "3d", "game_table.top", "\"deciding whom to trust\": the ring from above", "rotate 2°", ""),
]
S["06.02"] = [
 (4.0, "3d", "game_table.two", "two pawns a little way out of the ring, turned toward each other", "push 3%", "504"),
 (None, "gfx", "G8 lobby", "two rows lit; an AMBER line draws between them", "line draws 30 f", ""),
]
S["06.03"] = [
 (None, "type", "G17 over game_table.top (dimmed)", "the shorthand set large and quiet, then eroding to two words", "rise 22 f; erode at 4 s", "SHE ASKED FOR HELP IN AMONG US → ASKED FOR HELP"),
]
S["06.04"] = [
 (None, "3d", "game_table.chain (LIT=0)", "the four dark pieces: the documented sequence, not yet lit", "drift 3%", ""),
]
S["06.05"] = [
 (5.0, "gfx", "G8 → G9", "the amber line leaves the lobby for a second plain panel (another platform): blank, no messages, one amber dot", "line travels 40 f", ""),
 (5.0, "3d", "gamer_room.screen + G9", "the other player's monitor: the same blank panel and amber dot", "push 2%", ""),
 (5.0, "map", "G1, Utah", "\"information about her disappearance\": the Utah pin and its date; no poster, no photograph", "push 2%", "MAY 29, 2025"),
 (None, "map", "G1, Oregon", "\"a man's home in Oregon\": the amber point pulses once", "push 2%", ""),
]
S["06.06"] = [
 (None, "gfx", "G16 split returns", "left search_desk.wide working, right house_exterior.window amber; the same cold gap", "gap pulses once", ""),
]
S["06.07"] = [
 (5.0, "3d", "gamer_room.headset", "the headset on the desk, the screen soft behind", "push 2%", ""),
 (None, "3d", "gamer_room.chair", "the empty chair turned toward the door; the held silence after \"could not leave\" lands here", "static", ""),
]
S["06.08"] = [
 (None, "3d", "game_table.two", "the two pawns, apart from the ring", "push 2%", ""),
]
S["06.09"] = [
 (None, "3d", "gamer_room.door", "from the desk to the open door and the lit hallway", "push 3%", ""),
]

# ---------------- 07 THE PERSON WHO LISTENED ----------------
S["07.01"] = [
 (3.5, "3d", EST + " gamer_room.desk", "the desk at night, somewhere else, never placed", "push 2%", "THE PERSON WHO LISTENED / OCTOBER 2026"),
 (None, "gfx", "game_table.chain_2 + G10", "the first two pieces lit, an AMBER rim passing from the first to the second", "static", "GIRL · OTHER PLAYER"),
]
S["07.02"] = [
 (None, "3d", "gamer_room.parent", "the adult from behind in the hall, phone at the ear", "static", ""),
]
S["07.03"] = [
 (3.0, "gfx", "game_table.chain_3 + G10", "the third piece lights", "identical framing", "PARENT"),
 (None, "gfx", "game_table.chain_4 + G10", "the dark block lights: the account reaches people who can act", "identical framing", "FBI"),
]
S["07.04"] = [
 (4.5, "gfx", "game_table.chain_1 + G10", "\"No single person...\" all dark but the first: \"the teenager had to make contact\"", "identical framing", "GIRL"),
 (3.2, "gfx", "game_table.chain_2 + G10", "\"Another child had to take the disclosure seriously.\"", "identical framing", "OTHER PLAYER"),
 (3.3, "gfx", "game_table.chain_3 + G10", "\"An adult had to involve law enforcement.\"", "identical framing", "PARENT"),
 (3.3, "gfx", "game_table.chain_4 + G10", "\"investigators had to assess the information\"", "identical framing", "FBI"),
 (None, "3d", "search_desk.folders", "\"against an active missing-person case\": the folders still open", "push 2%", ""),
]
S["07.05"] = [
 (5.0, "map", "G1", "the Oregon point alone: no line reaches it from anywhere; nobody travelled", "static", ""),
 (None, "3d", "gamer_room.chair", "the empty chair: the player stayed home", "push 2%", ""),
]
S["07.06"] = [
 (None, "3d", "game_table.chain_wide (new cam, LIT=4)", "all four lit in a row, wider and lower", "push 3%", ""),
]
S["07.07"] = [
 (5.0, "gfx", "G4 NOVEMBER 2026 + G3", "the November page, the 1st ringed; the counter reaches 521", "push 2%", "NOVEMBER 2026 · 521"),
 (4.5, "gfx", "G12 timeline", "four nodes in a line, only the first lit AMBER", "node lights 10 f", "TIP"),
 (None, "map", "G1", "\"possible location\": a wide cold circle round Huntington that has not narrowed", "circle breathes", ""),
]
S["07.08"] = [
 (None, "3d", "call_room.speaker (new cam)", "the speakerphone's small cold light", "push 2%", ""),
]

# ---------------- 08 NOVEMBER FIRST ----------------
S["08.01"] = [
 (5.0, "3d", EST + " call_room.wide", "the cold open's first frame returns: the loop is paid", "push 3%", "NOVEMBER FIRST / NOVEMBER 1, 2026"),
 (None, "gfx", "call_room.screen + G7", "the call window: blurred tiles, amber waveform", "push 2%", ""),
]
S["08.02"] = [
 (5.0, "doc", "evidence table + G13", "a mark under \"May 2025\" in the page's verified words", "push 2%; mark", "document text"),
 (4.5, "map", "G1", "\"taken from Utah to Oregon\": the cold arc redraws fast", "arc draws 30 f", ""),
 (4.5, "3d", "canyon_river.water_gone", "\"thrown into a river\": the black water, rings fading", "static", ""),
 (None, "gfx", "call_room.over + G7", "\"could not leave ... violence inside the home\": the call window only; score down to room tone", "static", ""),
]
S["08.03"] = [
 (5.5, "gfx", "call_room.screen + G7", "HARD LINE: the call window, tiles blurred, waveform low. No knife, no bed, no room, no hand: heard, never shown", "locked off", ""),
 (None, "gfx", "G12 timeline", "HARD LINE: the second node lights amber: the detail is a step in the record, not a picture", "node lights 10 f", "TIP · VIDEO CALL"),
]
S["08.04"] = [
 (None, "3d", "map_table.string_low (STRING=cold)", "RESET (about 9:00): the cold string between the pins", "static", ""),
]
S["08.05"] = [
 (None, "gfx", "search_desk.map + G4 riffle", "the board with pins only in Utah; calendar pages riffle back eighteen months across it", "pages riffle; 2% push", "521"),
]
S["08.06"] = [
 (4.5, "3d", "map_table.string_amber (STRING=amber)", "HERO: the same low frame; the string is AMBER end to end: the gap closes", "real camera move along the string", ""),
 (4.0, "map", "G1", "the ruler turns amber from Oregon to Utah; the wide circle round Huntington tightens to a point", "fill 40 f; circle closes", "339 MILES"),
 (None, "map", "G1 close on Huntington", "\"a specific location\": one sharp point", "push 3%", "HUNTINGTON, OREGON"),
]
S["08.07"] = [
 (None, "3d", "courtroom.wide", "the empty courtroom, cold window light: courts decide", "push 2%", ""),
]
S["08.08"] = [
 (None, "gfx", "G12 timeline", "the third node lights", "node lights 10 f", "POLICE RESPONSE"),
]
S["08.09"] = [
 (None, "3d", "desert_road.day_response (afternoon)", "the cold open's flash-forward, now in its place", "push 3%", ""),
]

# ---------------- 09 THE RESCUE ----------------
S["09.01"] = [
 (5.0, "3d", EST + " house_exterior.street (afternoon)", "down the road: two patrol cars, light bars cold white-blue, no people", "push 2%", "THE RESCUE / HUNTINGTON, OREGON / NOVEMBER 1, 2026"),
 (4.5, "3d", "house_exterior.door_day (new cam)", "HERO MATCH CUT: the same door, same frame as the closed night door, now open in flat daylight", "static, registered", ""),
 (None, "map", "G1, Huntington", "the amber point stops pulsing and turns cold white, steady, like the Utah pin", "static", ""),
]
S["09.02"] = [
 (None, "3d", "house_exterior.approach_day (new cam)", "the porch by day, door open, basement window dark: no amber anywhere", "push 2%", ""),
]
S["09.03"] = [
 (4.5, "3d", "desert_road.stop", "two vehicles on the shoulder, small in a wide frame, doors closed, nobody", "push 2%", "ONTARIO, OREGON"),
 (None, "map", "G1, Huntington → Ontario", "a short cold line south-east to Ontario", "line draws 30 f", "ABOUT 30 MILES"),
]
S["09.04"] = [
 (5.5, "3d", "house_exterior.wide_day (new cam)", "the lot by day, overcast, the house small and empty", "push 2%", ""),
 (None, "3d", "basement_room.room (day, PHONE=off)", "the empty room in pale daylight, no glow", "static", ""),
]
S["09.05"] = [
 (3.5, "gfx", "G12 timeline", "RESET (recovery): the fourth node lights; all four steady", "node lights 10 f", "SAFE RECOVERY"),
 (None, "map", "G1", "the swell: the wide map resolves on Huntington; both places cold white and still", "pull back 6%", ""),
]
S["09.06"] = [
 (None, "type", "G3 over map_table.string_amber", "the counter stops", "digits settle", "521 / DAYS MISSING"),
]
S["09.07"] = [
 (None, "type", "G3, same frame", "\"She was no longer missing.\": the word MISSING lifts away", "erode 20 f", "521 DAYS"),
]

# ---------------- 10 WHAT THE COURT RECORD SAYS ----------------
S["10.01"] = [
 (6.0, "type", EST + " evidence table + G14", "a clean page slides under the lamp; the first dated legal step rises over the dark table edge", "push 2%; rise 22 f", "WHAT THE COURT RECORD SAYS / NOV 2 — COMPLAINT FILED"),
 (5.5, "doc", "evidence table + G13 (complaint caption or DOJ release)", "a mark under the charge's words as spoken", "push 3%; mark", "document text"),
 (None, "map", "G1", "\"across state lines\": the Utah–Idaho and Idaho–Oregon borders light cold as the arc crosses them", "borders light in turn", ""),
]
S["10.02"] = [
 (3.3, "photo", "C19 Boise federal courthouse (fallback boise_court.plaza)", "the federal building at dusk", "push 3%", "BOISE, IDAHO"),
 (None, "3d", "courtroom.bench", "the bench and empty chair, low", "static", "NOV 4 — FIRST APPEARANCE"),
]
S["10.03"] = [
 (5.0, "doc", "evidence table + G13 complaint", "the allegations page; nothing marked on them", "push 2%", "document text"),
 (5.0, "doc", "evidence table + G13 DOJ release", "a mark under the release's words on online spaces (verified text only)", "push 2%; mark", "document text"),
 (4.5, "map", "G1", "a third place appears between the two: Boise", "push 2%", "BOISE"),
 (5.0, "3d", "game_table.ring", "\"None of that means the game...\"", "drift 2%", ""),
 (None, "gfx", "game_table.chain_2 + G10", "\"connecting the missing girl with another player who helped raise the alarm\"", "static", "GIRL · OTHER PLAYER"),
]
S["10.04"] = [
 (5.5, "3d", "courtroom.table", "the empty defence table and chair, the bench soft beyond", "push 2%", ""),
 (5.5, "type", "courtroom.wide + G15", "the date of the record's last word", "static", "NOVEMBER 7, 2026"),
 (None, "doc", "evidence table + G13 complaint caption", "the caption page, unmarked: an accusation", "push 2%", "document text"),
]
S["10.05"] = [
 (3.7, "gfx", "G4 NOVEMBER 2026", "the 2nd and 4th ringed; the days after the 7th left blank", "push 2%", "NOVEMBER 2026"),
 (None, "photo", "C19 second crop (fallback boise_court.steps)", "the steps and plaza", "drift 2%", ""),
]
S["10.06"] = [
 (None, "gfx", "G12 timeline", "all four nodes; SAFE RECOVERY steady", "static", "TIP · VIDEO CALL · POLICE RESPONSE · SAFE RECOVERY"),
]

# ---------------- 11 WHAT THE GAME DID ----------------
S["11.01"] = [
 (4.0, "3d", EST + " game_table.chain_wide (LIT=0)", "the four dark pieces", "push 2%", "WHAT THE GAME DID — AND DID NOT — DO"),
 (None, "3d", "game_table.ring", "the ring under the lamp", "push 3%", ""),
]
S["11.02"] = [
 (None, "3d", "game_table.shadow", "the wrong shadow: the headline hides the rest", "static", ""),
]
S["11.03"] = [
 (6.0, "gfx", "game_table.two + G11 band", "the five-word chain across the lower third; the first two words light amber in turn", "static", "CONNECTION · DISCLOSURE"),
 (3.5, "gfx", "gamer_room.parent + G11", "the third word lights", "static", "PARENT"),
 (3.5, "gfx", "call_room.screen + G11", "the fourth", "static", "FBI"),
 (None, "gfx", "house_exterior.door_day + G11", "the fifth, over the open door", "static", "RESCUE"),
]
S["11.04"] = [
 (None, "gfx", "G11 full frame", "all five lit on one amber line; on \"remove any one\" PARENT goes dark and the line breaks there", "one node dims 12 f at 3 s", "CONNECTION · DISCLOSURE · PARENT · FBI · RESCUE"),
]
S["11.05"] = [
 (4.5, "gfx", "G8 lobby, every row cold", "online spaces: the list, no amber", "push 3%", ""),
 (4.5, "map", "G2 North America at night", "many faint cold points: the wider digital world", "pull back 5%", ""),
 (4.0, "map", "G2", "\"a route to help\": one path among the points lights amber", "path draws 40 f", ""),
 (None, "3d", "game_table.top", "\"not an emergency service\": the ring from above", "static", ""),
]
S["11.06"] = [
 (3.5, "3d", "game_table.chain (LIT=4)", "all four lit", "push 2%", ""),
 (None, "gfx", "G11 close on one lit link", "close on the network link mark, not a hero", "push 5%", ""),
]

# ---------------- 12 DAY 521 ----------------
S["12.01"] = [
 (None, "type", EST + " lake_town.lake (night) + G3", "the lake at night, the far range a line; the number rises alone as it is spoken", "push 2%; rise 22 f", "DAY 521 / [home town], UTAH → 521"),
]
S["12.02"] = [
 (None, "map", "G1, both places", "each date sets under its place as spoken; the ruler between them; the map pans from Utah to Oregon", "pan west 3%", "MAY 29, 2025 · NOVEMBER 1, 2026"),
]
S["12.03"] = [
 (5.5, "gfx", "G5 day grid", "521 small squares, one per day, by month: the whole stretch at once", "pull back 8%", ""),
 (None, "3d", "lake_town.porch (night)", "the porch light, still on", "static", ""),
]
S["12.04"] = [
 (4.0, "3d", "search_desk.wide", "\"the investigation continued\"", "push 2%", ""),
 (4.0, "3d", "gamer_room.chair", "\"reached someone who paid attention\"", "push 2%", ""),
 (None, "gfx", "G5 day grid", "\"found alive\": the last square fills", "square fills 12 f", "521"),
]
S["12.05"] = [
 (3.5, "3d", "game_table.ring", "the ring, the lamp a little lower", "push 2%", ""),
 (None, "3d", "lake_town.dawn_lake (dawn)", "the held 1.5 s of silence lands on the first pale sky over the lake", "push 2%", ""),
]
S["12.06"] = [
 (None, "3d", "girl_room.dawn_wide (dawn)", "pale gold in her window", "push 2%", ""),
]
S["12.07"] = [
 (None, "3d", "lake_town.dawn_porch (dawn)", "the porch light still on as the sky lightens", "push 2%", ""),
]
S["12.E"] = [
 (6.0, "type", "lake_town.dawn_lake + G17", "the last words of the film", "rise 22 f, hold", "FOUND SAFE"),
 (None, "3d", "lake_town.dawn_lake (second render, sun higher)", "clean dawn for the end screen; the final note decays", "push 1%", ""),
]

# ---------- timeline ----------
order = []
ids = list(lines)
chapters = []
for c in [f"{n:02d}" for n in range(1, 13)]:
    chapters.append(c)
def ft(i): return lines[i]["t0"] + off(i)
def fend(i): return lines[i]["t0"] + lines[i]["dur"] + lines[i]["pause_after"] + off(i)

windows = []  # (id, start, end)
for ci, c in enumerate(chapters):
    cl = [i for i in ids if i.startswith(c + ".")]
    if c == "01":
        start_first = 0.0
    else:
        pass
    for k, i in enumerate(cl):
        s = 0.0 if (c == "01" and k == 0) else (windows[-1][2] if k == 0 else ft(i))
        e = ft(cl[k + 1]) if k + 1 < len(cl) else fend(i)
        if c == "01" and k == len(cl) - 1:
            windows.append((i, s, e))
            windows.append(("01.T", e, e + TITLE))
            continue
        windows.append((i, s, e))
# make windows contiguous: each window ends where the next begins
fixed = []
for k, (i, s, e) in enumerate(windows):
    if k + 1 < len(windows):
        e = windows[k + 1][1]
    fixed.append((i, s, e))
windows = fixed
last = windows[-1]
windows.append(("12.E", last[2], last[2] + END_HOLD))

def mmss(t): return f"{int(t//60)}:{t%60:04.1f}"

allshots = []
problems = []
for i, s, e in windows:
    sh = S.get(i)
    if not sh:
        problems.append(f"no shots for {i}"); continue
    fixed_sum = sum(x[0] for x in sh if x[0] is not None)
    rem = (e - s) - fixed_sum
    if rem < 0.6:
        problems.append(f"{i}: remainder {rem:.2f}")
    t = s
    out = []
    for x in sh:
        d = x[0] if x[0] is not None else rem
        out.append((t, d) + x[1:])
        t += d
    for o in out:
        allshots.append((i,) + o)
        if o[1] > 8.0:
            problems.append(f"{i}: shot {o[3]} holds {o[1]:.1f}s")

if __name__ == "__main__":
    durs = [a[2] for a in allshots]
    print("shots", len(allshots), "total", round(windows[-1][2], 1), "avg", round(sum(durs) / len(durs), 2),
          "min", round(min(durs), 2), "max", round(max(durs), 2))
    for p in problems: print("PROBLEM", p)
    for i, s, e in windows:
        if i.endswith(".00") or i in ("01.01", "01.T", "12.E"):
            print(i, mmss(s), round(e - s, 2))
