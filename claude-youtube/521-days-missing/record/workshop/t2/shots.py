"""T2 'The distance' shot data: builds the per-chapter tables of T2.md and checks the rules.
Shot = (seconds or None for the remainder of the line's window, kind, source, what we see, move, words on screen)."""
import json, sys

TIMING = "/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/timing_scratch.json"
lines = {l["id"]: l for l in json.load(open(TIMING))}

# film offset per line (voice time + offset = film time)
CH_OFF = {"01": 1.5, "02": 12.5, "03": 15.5, "04": 19.5, "05": 23.0, "06": 27.5, "07": 32.0,
          "08": 35.5, "09": 38.5, "10": 44.5, "11": 47.5, "12": 50.5}
EXC = {"06.08": 29.0, "06.09": 29.0, "09.06": 41.5, "09.07": 41.5, "12.06": 52.0, "12.07": 52.0}
END_HOLD = 14.0
TITLE = 8.0

def off(i): return EXC.get(i, CH_OFF[i[:2]])

S = {}  # id -> list of shots

# ---------------- 01 THE CALL (cold open) ----------------
S["01.01"] = [
 (3.0, "3d", "call_room.wide", "the dark meeting room, one lit island at the open laptop, three agents as rim-lit shapes", "push in 3%", "NOVEMBER 1, 2026 (arrives at 0.5 s, lower left, on the dark wall)"),
 (4.5, "gfx", "call_room.screen + G7 call window", "two tiles of blurred shapes; under them an AMBER waveform moving: the first amber of the film", "push 2%; waveform live", ""),
 (None, "3d", "call_room.listen", "the seated agent in profile, the screen's light on the face", "drift right 2%", "521 / DAYS MISSING (G3 counter fades up at 9.6 s on \"521 days\")"),
]
S["01.02"] = [
 (4.5, "3d", "game_table.ring", "ten plain pawns in a ring under one lamp in black space", "push in 4%", ""),
 (None, "3d", "game_table.shadow", "cut on the word \"Among Us\": the one pawn whose shadow falls the wrong way; the music drops out for one beat", "static", ""),
]
S["01.03"] = [
 (4.0, "map", "G1 map, Utah", "\"disappeared from Utah\": state outlines draw on in cold light; a cold-white pin at [home town]", "map drifts west", "UTAH · [home town]"),
 (4.0, "map", "G1 map, Utah to Oregon", "the map travels west across all of Idaho (the distance felt as travel time); a small AMBER point waits in eastern Oregon", "pan west, 339 miles in 4 s", "OREGON"),
 (None, "3d", "house_exterior.high (TIME=night, AMBER=1)", "the lot isolated in darkness, a single amber point at ground level", "slow tilt down 3%", ""),
]
S["01.04"] = [
 (3.8, "3d", "gamer_room.door", "from an unseen desk toward an open door and a lit hallway: another home, never placed", "push 3%", ""),
 (3.7, "3d", "call_room.standing", "the standing agent, low angle, arms folded, blinds behind", "drift up 2%", ""),
 (3.5, "doc", "evidence table + G13 complaint page (or DOJ release)", "the page lies soft-focused under the lamp, nothing marked yet: the court account is held back for chapter 8", "push 3%", "page text only"),
 (None, "3d", "call_room.over + G7", "over the shoulder to the call window: blurred tiles, the amber waveform. \"a knife\" is heard over this frame only; no knife is ever drawn", "static", ""),
]
S["01.05"] = [
 (3.4, "3d", "desert_road.day_response (TIME=afternoon)", "flash-forward: two generic patrol cars from behind, heading for the horizon", "push 3%", ""),
 (None, "3d", "house_exterior.door (TIME=night)", "the front door, closed, porch light off: the frame the rescue will match-cut to", "static (1% push)", ""),
]
S["01.06"] = [
 (4.6, "gfx", "G6 phone status, full frame", "an unbranded phone face in darkness; the status bar reads no service, the bars empty, cold white", "push 4%", "NO SERVICE"),
 (None, "3d", "game_table.chain (LIT=0)", "four pieces in a line, all dark: the chain before anyone has passed anything on", "drift left to right 3%", ""),
]
S["01.07"] = [
 (None, "map", "G1 map close on Huntington + G3", "the amber point; the counter big beside it; on \"earlier\" its digits start to roll", "push 2%", "521 / DAYS MISSING"),
]
S["01.T"] = [
 (4.0, "map", "G1 map + G3 counter + G17 title", "the counter rolls down 521 to 0 while the map slides east from Oregon to Utah; the title lands on the music's peak", "map slides east; digits roll", "521 DAYS MISSING (title)"),
 (None, "map", "G1 map settles on [home town]", "counter at 0; the amber point in Oregon goes out behind us as the clock rewinds past the phone's first day", "settle, 1% push", "0"),
]

# ---------------- 02 THE DAY SHE DISAPPEARED ----------------
S["02.00"] = [
 (None, "photo", "C02 [home lake] at [home town] (fallback lake_town.lake TIME=dusk)", "the pale lake band, the mountains, the town strung along the road; clean sky", "push 3%", "THE DAY SHE DISAPPEARED (chapter, small)"),
]
S["02.01"] = [
 (4.0, "3d", "lake_town.lake (TIME=dusk)", "across the water to the mountains, a strip of road in front", "drift right 3%", "[home town], UTAH / MAY 29, 2025 (as spoken)"),
 (None, "3d", "lake_town.street (TIME=dusk)", "low down the empty main street, lamps receding to the lake", "push 3%", ""),
]
S["02.02"] = [
 (3.5, "3d", "lake_town.porch (TIME=dusk)", "the family house: porch light on (cold white), empty steps, a dark window", "push 3%", ""),
 (3.5, "3d", "lake_town.window", "one upstairs window lit, curtains still", "static", ""),
 (3.5, "3d", "girl_room.wide (TIME=dusk)", "the room from the doorway, kept as it was; the window's blue", "drift left 2%", ""),
 (3.0, "3d", "girl_room.desk_match (new cam)", "\"a phone that goes silent\": the charging cable, nothing at its end; the empty place sits at frame point P", "static", ""),
 (None, "3d", "girl_room.backpack", "\"belongings left behind\": the backpack and jacket, low", "push 2%", ""),
]
S["02.03"] = [
 (4.5, "doc", "evidence table + G13 DOJ release", "the release lies under the lamp; a mark draws under \"federal criminal complaint\" as spoken", "push 3%; mark 10 f", "release text"),
 (3.5, "3d", "girl_room.doorway", "the door half open, a line of hall light on the floor", "push 2%", ""),
 (4.0, "doc", "evidence table + G13, closer", "the same page; a mark draws under \"Huntington, Oregon\" (his name is in the text but never marked)", "drift 2%; mark", "release text"),
 (None, "map", "G1 map", "a second, cold point appears in eastern Oregon; the map holds both ends of the story for the first time", "pull back 4%", "HUNTINGTON, OREGON"),
]
S["02.04"] = [
 (4.0, "doc", "evidence table + G13 (complaint if public, else release)", "a mark under the verified phrase for the drive into Utah", "push 3%; mark", "document text"),
 (3.5, "map", "G1 map", "a thin cold line draws from Oregon south-east to northern Utah: a plain arc, not a road (the route is not asserted)", "line draws 48 f", ""),
 (None, "map", "G1 map, close on northern Utah", "the arc ends at an unnamed point in northern Utah", "push 3%", ""),
]
S["02.05"] = [
 (4.5, "3d", "lake_town.street (TIME=night)", "the same street, now night: lamps, nobody", "push 2%", ""),
 (4.5, "3d", "girl_room.doorway", "the half-open door again, the hall light unchanged", "static", ""),
 (None, "3d", "lake_town.road_out (new cam)", "low on the highway at the edge of town, the road leading out toward the canyon mouth and the dark range", "push 3%", ""),
]
S["02.06"] = [
 (3.5, "3d", "canyon_river.road", "the road curving above the river; tail lights small and far ahead", "drift 3%", "LOGAN CANYON, UTAH"),
 (None, "3d", "canyon_river.water", "straight down on black water: rings spreading, a small AMBER glow under the surface sinking (the glow sits at frame point P)", "short real camera move or 2% push; glow animated down", ""),
]
S["02.07"] = [
 (2.4, "3d", "canyon_river.water_gone", "match frame: the rings fading, no glow. Amber now leaves the film until 05.03", "static", ""),
 (None, "3d", "girl_room.desk_match", "match cut on P: the empty place on the desk in Utah where a phone would lie", "static", ""),
]
S["02.08"] = [
 (3.5, "3d", "desert_road.night_away (TIME=night)", "low on the centre line, one pair of tail lights small in the dark", "push 2%", ""),
 (3.0, "map", "G1 map", "the arc continues from Utah across Idaho into Oregon; the map pulls back until both ends sit in frame, far apart", "pull back 5%", ""),
 (None, "3d", "lake_town.porch (TIME=night)", "\"where was she?\": the porch light still on in Utah; half a beat held", "static", ""),
]

# ---------------- 03 A HOUSE IN OREGON ----------------
S["03.00"] = [
 (None, "3d", "house_exterior.wide (TIME=night, AMBER=0)", "across the road, low: grass and fence in front, the dark house small under a big sky; no light in it at all", "push 3%", "A HOUSE IN OREGON (chapter) / HUNTINGTON, OREGON / 2025"),
]
S["03.01"] = [
 (None, "doc", "evidence table + G13 complaint/release", "a fresh page slides into the lamp's pool; no marks", "push 3%", "document text"),
]
S["03.02"] = [
 (4.0, "3d", "house_exterior.approach (AMBER=0)", "three-quarter view: porch, door, the small basement window at ground level, dark", "push 3%", ""),
 (3.5, "3d", "house_exterior.window (AMBER=0)", "low and close on the basement window: dusty glass, grass blades, no light behind", "static", ""),
 (None, "3d", "basement_room.stairs_door (PHONE=off)", "from the foot of the stairs: the closed door, a line of cold light under it", "push 4%", ""),
]
S["03.03"] = [
 (6.0, "3d", "basement_room.window (TIME=night, PHONE=off)", "HARD LINE. Only the small high window from inside, night beyond. No figure, no bed, no object named in the line. Music down", "none: locked off", ""),
 (None, "3d", "house_exterior.high (AMBER=0)", "HARD LINE. The lot from high above, isolated in darkness, no light anywhere. Nothing marked, no words", "none: locked off", ""),
]
S["03.04"] = [
 (4.0, "doc", "evidence table + G13", "the page in the lamp's pool, top margin", "push 3%", "document text"),
 (4.0, "doc", "evidence table + G13, closer", "a mark draws under the page's own word \"alleges\" (no stamp, no label)", "drift 2%; mark", "document text"),
 (None, "map", "G1 map", "both ends again: the Utah pin, the Oregon point; \"when they finally learned where she was\"", "pull back 3%", ""),
]
S["03.05"] = [
 (4.5, "3d", "map_table.string_low (NEW STAGE, STRING=cold)", "low along a paper map: a taut cold string from the Utah pin running away into blur toward the Oregon pin", "drift along the string 4%", ""),
 (3.5, "map", "G1 map, the ruler", "a straight cold ruler line joins the two places; the figure writes itself along it", "line draws; 1% push", "339 MILES (only once verified; see risks)"),
 (None, "3d", "house_exterior.road_far (new cam, TIME=night, AMBER=0)", "very long lens from far down the valley: the house a dark speck among dry hills under a huge sky: \"a place nobody could locate\"", "push 2%", ""),
]
S["03.06"] = [
 (None, "map", "G1 map + G3 counter", "the ruler line; the counter appears at 0 and starts to climb", "push 2%; digits roll", "0 → 6"),
]
S["03.07"] = [
 (0.8, "3d", "basement_room.window (TIME=night, PHONE=off)", "\"A week.\" (Oregon)", "static", "7"),
 (0.8, "3d", "lake_town.porch (TIME=night)", "\"A month.\" (Utah)", "static", "31"),
 (None, "3d", "basement_room.window (TIME=day)", "\"Then a year.\" (Oregon, pale day)", "static", "365"),
]
S["03.08"] = [
 (None, "3d", "search_desk.folders", "\"Still, the search had not stopped.\": the folders in the lamp's pool; one second of silence after the line", "push 2%", ""),
]

# ---------------- 04 THE SEARCH DID NOT STOP ----------------
S["04.00"] = [
 (None, "3d", "search_desk.wide", "a small county office at night, the desk an island, the map board behind", "push 3%", "THE SEARCH DID NOT STOP (chapter) / [home county], UTAH / AUGUST 2025"),
]
S["04.01"] = [
 (4.5, "gfx", "search_desk.calendar + G4 (AUGUST 2025)", "the wall calendar page, past days crossed in thin pencil", "push 3%", "AUGUST 2025"),
 (4.5, "doc", "evidence table + G13 FBI statement", "the statement typeset from verified text; a mark under its words for leads \"across the U.S. and in other countries\"", "push 3%; mark", "statement text"),
 (4.5, "map", "G2 North America", "the map widens: cold points spread out from Utah across the country, then lines run off the map's edges", "zoom out 30% (graphic)", ""),
 (None, "gfx", "search_desk.map + G1 composited on the board", "the board's map: pins and thread cluster in Utah; eastern Oregon has none", "push 3%", ""),
]
S["04.02"] = [
 (3.5, "3d", "search_desk.deputy", "the deputy from behind at the desk, the board beyond", "drift 2%", ""),
 (3.0, "3d", "basement_room.room (PHONE=off)", "the empty room, no figure, lit only by the line under the door and the window", "static", ""),
 (None, "3d", "basement_room.stairs_door (PHONE=off)", "the closed door, the light under it", "push 2%", ""),
]
S["04.03"] = [
 (None, "gfx", "G16 split frame", "left: search_desk.map lit; right: house_exterior.window dark; a thin cold gap between them", "panels open apart from centre, 12 f", ""),
]
S["04.04"] = [
 (3.0, "gfx", "G16 split, left lit", "left panel search_desk.deputy, right panel dim", "left panel pushes 2%", ""),
 (None, "gfx", "G16 split, left lit", "left panel changes to lake_town.porch (night): the family", "push 2%", ""),
]
S["04.05"] = [
 (None, "gfx", "G16 split, right lit", "right panel comes up: basement_room.window (night); left panel dims", "right panel pushes 2%", ""),
]
S["04.06"] = [
 (5.0, "gfx", "G4 calendar pages, full frame on search_desk.calendar", "the months, not her: pages flip SEPTEMBER 2025 → MARCH 2026, each crossed through", "a page every 0.7 s", "month names"),
 (None, "3d", "girl_room.wide (TIME=dusk)", "the room in Utah, unchanged, waiting", "push 2%", ""),
]
S["04.07"] = [
 (4.5, "gfx", "G4 calendar + G3 counter", "pages flip APRIL → OCTOBER 2026 and stop; the counter climbs to 490", "pages flip, then hold", "OCTOBER 2026 · 490"),
 (3.5, "map", "G1 map, the ruler", "the same cold ruler line, the same figure: nothing has moved in seventeen months", "static", "339 MILES"),
 (None, "3d", "basement_room.stairs_door (PHONE=off)", "\"a small opening\": the line of light under the door", "push 4%", ""),
]

# ---------------- 05 THE PHONE WITH NO CELL SERVICE ----------------
S["05.00"] = [
 (None, "photo", "C12/C14 Huntington, Oregon (fallback house_exterior.road_far TIME=night)", "the real town in its dry hills", "push 3%", "THE PHONE WITH NO CELL SERVICE (chapter) / HUNTINGTON, OREGON / 2026"),
]
S["05.01"] = [
 (4.5, "3d", "house_exterior.approach (AMBER=0)", "the porch and the dark basement window", "push 2%", ""),
 (None, "3d", "basement_room.phone (PHONE=dark)", "macro: the phone lying on the blanket, its glass black, sitting at frame point P (registered to the river and the desk)", "static", ""),
]
S["05.02"] = [
 (4.0, "gfx", "basement_room.phone + G6", "the screen wakes cold white: no service, empty bars; its light is cold", "push 2%", "NO SERVICE"),
 (None, "3d", "house_exterior.high (AMBER=0)", "the lot alone in the dark: no network reaches it", "static", ""),
]
S["05.03"] = [
 (None, "gfx", "basement_room.phone (PHONE=on) + G6", "RESET. The Wi-Fi mark lights AMBER and the screen's spill turns the blanket warm: the first amber since Logan Canyon, at the same point P where it went out", "lighting change (two renders), 2% push", "Wi-Fi CONNECTED"),
]
S["05.04"] = [
 (None, "3d", "house_exterior.window (AMBER=1)", "from outside, the basement window now glows amber behind dusty glass", "push 3%", ""),
]
S["05.05"] = [
 (4.0, "3d", "house_exterior.high (AMBER=1)", "the same high frame as before, now with one amber point", "static (match to 05.02's frame)", ""),
 (3.5, "map", "G1 map", "an amber point in Oregon on the dark map; the cold ruler line still between it and Utah: the signal exists, the search cannot see it", "push 2%", ""),
 (None, "3d", "basement_room.room (PHONE=on)", "the empty room, the phone's glow an island on the bed", "push 2%", ""),
]
S["05.06"] = [
 (5.0, "3d", "basement_room.figure", "the small hooded statue from behind, bent toward the glow; no face, hands hidden (her only appearance in this chapter)", "push 2%", ""),
 (None, "3d", "basement_room.stairs_door (PHONE=on)", "the closed door above; the amber stays below on the blanket, out of frame", "static", ""),
]
S["05.07"] = [
 (3.5, "gfx", "G4 calendar OCTOBER 2026 + G3", "the October page; the counter at 490", "push 2%", "OCTOBER 2026 · 490"),
 (None, "gfx", "basement_room.phone + G8 lobby", "the screen fills with a plain player list; one amber dot marks a live connection", "push 3%", ""),
]
S["05.08"] = [
 (None, "gfx", "G8 lobby, full frame", "the plain list of ten rows, colour dots and blank bars, nothing copied from any game", "push 4%; rows settle", ""),
]
S["05.09"] = [
 (None, "3d", "game_table.top", "\"It was Among Us.\": the ring of pawns straight down; the music drops for one beat", "static", ""),
]

# ---------------- 06 THE STRANGER IN AMONG US ----------------
S["06.00"] = [
 (None, "3d", "game_table.ring", "the ring under the lamp: the only chapter with no place in its super, because it happens nowhere", "push 3%", "THE STRANGER IN AMONG US (chapter) / OCTOBER 2026"),
]
S["06.01"] = [
 (4.5, "3d", "game_table.ring, closer (extra cam ring_close)", "RESET. the pawns at table height, the lamp's falloff", "drift 3%", ""),
 (3.5, "3d", "game_table.two", "two pawns a little way out of the ring", "push 2%", ""),
 (4.0, "3d", "game_table.shadow", "\"secretly trying to sabotage\": the pawn whose shadow falls the wrong way", "static", ""),
 (None, "3d", "game_table.top", "\"deciding whom to trust\": the ring from above", "slow rotate 2°", ""),
]
S["06.02"] = [
 (4.0, "3d", "game_table.two", "the two pawns turned toward each other", "push 3%", "MID-OCTOBER 2026 · 504"),
 (None, "gfx", "G8 lobby, full frame", "two rows of the list lit, an AMBER line drawing between them", "line draws 30 f", ""),
]
S["06.03"] = [
 (3.6, "type", "G17 over game_table.top (dimmed)", "the shorthand set large and quiet", "words rise 22 f", "SHE ASKED FOR HELP IN AMONG US"),
 (None, "type", "G17, same frame", "the line erodes to two words: the shorthand is not the story", "erode 20 f", "ASKED FOR HELP"),
]
S["06.04"] = [
 (None, "3d", "game_table.chain (LIT=0)", "the four dark pieces again: the documented sequence waiting to be lit", "drift 3%", ""),
]
S["06.05"] = [
 (4.0, "gfx", "G8 → G9", "the amber line leaves the lobby and runs to a second plain panel (another platform): blank, no messages, one amber dot", "the line travels across frame 40 f", ""),
 (4.0, "3d", "gamer_room.screen + G9", "the other player's monitor: the same blank panel and amber dot, blurred lines only", "push 2%", ""),
 (4.0, "map", "G1 map, Utah", "\"information about her disappearance\": the Utah pin and its date; no poster, no photograph", "push 2%", "MAY 29, 2025"),
 (4.0, "map", "G1 map, Oregon", "\"a man's home in Oregon\": the amber point pulses once", "push 2%", ""),
 (None, "3d", "house_exterior.window (AMBER=1)", "the amber basement window", "static", ""),
]
S["06.06"] = [
 (None, "gfx", "G16 split frame returns", "left search_desk.wide (lit, working), right house_exterior.window (amber); the same cold gap", "panels static, gap pulses", ""),
]
S["06.07"] = [
 (4.5, "3d", "gamer_room.headset", "the headset on the desk, the screen soft behind", "push 2%", ""),
 (3.0, "3d", "gamer_room.desk", "the desk wide: the glow, the headset, the chair pushed back", "drift 2%", ""),
 (None, "3d", "gamer_room.chair", "the empty chair turned toward the door; the held silence after \"could not leave\" lands here", "static", ""),
]
S["06.08"] = [
 (None, "3d", "game_table.two", "the two pawns, now apart from the ring entirely (render with ring_off dial if built; else as is)", "push 2%", ""),
]
S["06.09"] = [
 (None, "3d", "gamer_room.door", "from the desk to the open door and the lit hallway", "push 3%", ""),
]

# ---------------- 07 THE PERSON WHO LISTENED ----------------
S["07.00"] = [
 (None, "3d", "gamer_room.desk", "the desk at night, somewhere else, never placed", "push 2%", "THE PERSON WHO LISTENED (chapter) / OCTOBER 2026"),
]
S["07.01"] = [
 (3.0, "3d", "gamer_room.door", "the hallway light through the door", "static", ""),
 (None, "gfx", "game_table.chain_2 + G10", "the first two pieces lit, an AMBER rim passing from the first to the second", "static", "GIRL · OTHER PLAYER"),
]
S["07.02"] = [
 (None, "3d", "gamer_room.parent", "the adult from behind in the hall, phone at the ear", "static", ""),
]
S["07.03"] = [
 (3.0, "gfx", "game_table.chain_3 + G10", "the third piece lights", "static", "GIRL · OTHER PLAYER · PARENT"),
 (None, "gfx", "game_table.chain_4 + G10", "the dark block lights: the account reaches people who can act", "static", "… · FBI"),
]
S["07.04"] = [
 (3.0, "gfx", "game_table.chain_0 + G10", "\"No single person\": all four dark again", "static", ""),
 (2.8, "gfx", "game_table.chain_1 + G10", "\"The teenager had to make contact.\"", "straight cut, identical framing", "GIRL"),
 (2.8, "gfx", "game_table.chain_2 + G10", "\"Another child had to take the disclosure seriously.\"", "identical framing", "OTHER PLAYER"),
 (3.0, "gfx", "game_table.chain_3 + G10", "\"An adult had to involve law enforcement.\"", "identical framing", "PARENT"),
 (2.8, "gfx", "game_table.chain_4 + G10", "\"And investigators had to assess the information\"", "identical framing", "FBI"),
 (None, "3d", "search_desk.folders", "\"against an active missing-person case\": the folders still open under the lamp", "push 2%", ""),
]
S["07.05"] = [
 (3.5, "map", "G1 map", "the Oregon point alone; no line goes to it from anywhere else: nobody travelled", "static", ""),
 (3.5, "3d", "house_exterior.door (TIME=night)", "the closed door, still", "static", ""),
 (None, "3d", "gamer_room.chair", "the empty chair: the player stayed home", "push 2%", ""),
]
S["07.06"] = [
 (None, "3d", "game_table.chain (LIT=4), wider (extra cam chain_wide)", "all four lit in a row", "push 3%", ""),
]
S["07.07"] = [
 (4.0, "gfx", "G4 calendar NOVEMBER 2026 + G3", "the November page, the 1st ringed; the counter reaches 521", "push 2%", "NOVEMBER 2026 · 521"),
 (3.5, "gfx", "G12 timeline", "four nodes in a line, only the first lit AMBER", "node lights 10 f", "TIP"),
 (3.5, "map", "G1 map", "\"possible location\": a wide cold circle around Huntington that has not yet narrowed", "circle breathes", ""),
 (None, "3d", "call_room.table", "straight down: laptop, speakerphone, notepad, pen, mug", "static", ""),
]
S["07.08"] = [
 (None, "3d", "call_room.speaker (new cam)", "the speakerphone's small cold light", "push 2%", ""),
]

# ---------------- 08 NOVEMBER FIRST ----------------
S["08.00"] = [
 (None, "3d", "call_room.wide", "the cold open's first frame returns: the loop the film opened is now paid", "push 3%", "NOVEMBER FIRST (chapter) / NOVEMBER 1, 2026"),
]
S["08.01"] = [
 (4.5, "gfx", "call_room.screen + G7", "the call window: blurred tiles, amber waveform", "push 2%", ""),
 (3.5, "3d", "call_room.listen", "the seated agent listening", "drift 2%", ""),
 (None, "3d", "call_room.standing", "the standing agent", "static", ""),
]
S["08.02"] = [
 (4.0, "doc", "evidence table + G13", "a mark draws under \"May 2025\" as spoken (in the page's verified words)", "push 2%; mark", "document text"),
 (3.5, "map", "G1 map", "\"taken from Utah to Oregon\": the cold arc redraws fast from Utah to Oregon", "line draws 30 f", ""),
 (3.5, "3d", "canyon_river.water_gone", "\"thrown into a river\": the black water, rings fading", "static", ""),
 (3.5, "3d", "basement_room.stairs_door (PHONE=on)", "\"could not leave\": the closed door", "static", ""),
 (None, "gfx", "call_room.over + G7", "\"violence inside the home\": back to the call window only; the score drops to room tone", "static", ""),
]
S["08.03"] = [
 (5.5, "gfx", "call_room.screen + G7", "HARD LINE. The call window, tiles blurred, waveform low. No knife, no bed, no room, no hand: the evidence is heard, never shown", "locked off", ""),
 (None, "gfx", "G12 timeline", "HARD LINE. The second node lights amber: the detail is placed as a step in the record, not a picture", "node lights 10 f", "TIP · VIDEO CALL"),
]
S["08.04"] = [
 (None, "3d", "map_table.string_low (STRING=cold)", "RESET (about 9:00). the cold string between the pins", "static", ""),
]
S["08.05"] = [
 (3.5, "3d", "search_desk.map", "the board: pins only in Utah", "push 2%", ""),
 (None, "gfx", "G4 calendar pages flip backward fast + G3", "eighteen months riffle past in reverse; the counter holds at 521", "pages riffle", "521"),
]
S["08.06"] = [
 (4.5, "3d", "map_table.string_amber (STRING=amber)", "HERO: the same low frame; the string is now AMBER end to end: the gap closes", "real camera move along the string (short render) or 3% drift", ""),
 (4.0, "map", "G1 map", "the ruler line turns amber from Oregon to Utah; the wide circle round Huntington tightens to a point", "line fills 40 f; circle closes", "339 MILES"),
 (None, "map", "G1 map close on Huntington", "\"a specific location\": one sharp point", "push 3%", "HUNTINGTON, OREGON"),
]
S["08.07"] = [
 (None, "3d", "courtroom.wide", "the empty courtroom, cold window light: courts decide", "push 2%", ""),
]
S["08.08"] = [
 (None, "gfx", "G12 timeline", "the third node lights", "node lights 10 f", "TIP · VIDEO CALL · POLICE RESPONSE"),
]
S["08.09"] = [
 (3.5, "3d", "desert_road.day_response (TIME=afternoon)", "the cold open's flash-forward, now in its place: two patrol cars heading out", "push 3%", ""),
 (None, "3d", "desert_road.day_side (TIME=afternoon)", "long lens across sagebrush: the cars passing behind fence posts", "drift with the cars 4%", ""),
]

# ---------------- 09 THE RESCUE ----------------
S["09.00"] = [
 (None, "photo", "C13 hills near Huntington (fallback house_exterior.road_far TIME=afternoon)", "dry tawny hills, a big grey sky", "push 3%", "THE RESCUE (chapter) / HUNTINGTON, OREGON / NOVEMBER 1, 2026"),
]
S["09.01"] = [
 (4.5, "3d", "house_exterior.street (TIME=afternoon)", "down the road: two patrol cars, light bars lit cold white-blue, no people", "push 2%", ""),
 (3.5, "3d", "house_exterior.door_day (new cam = door at TIME=afternoon)", "HERO MATCH CUT: the same door, same frame as the closed night door, now standing open in flat daylight", "static, registered", ""),
 (None, "map", "G1 map, Huntington", "the amber point stops pulsing and turns cold white, steady, like the Utah pin", "static", ""),
]
S["09.02"] = [
 (None, "3d", "house_exterior.approach_day (new cam)", "the porch by day, the door open, the basement window dark: no amber anywhere", "push 2%", ""),
]
S["09.03"] = [
 (4.5, "3d", "desert_road.stop (TIME=stop)", "two vehicles on the shoulder, small in a wide frame, doors closed, nobody", "push 2%", "ONTARIO, OREGON"),
 (None, "map", "G1 map, Huntington to Ontario", "a short cold line from Huntington south-east to Ontario", "line draws 30 f", "ABOUT 30 MILES"),
]
S["09.04"] = [
 (4.0, "3d", "house_exterior.wide_day (new cam)", "the lot by day, overcast, the house small and empty", "push 2%", ""),
 (4.0, "3d", "basement_room.room (TIME=day, PHONE=off)", "the empty room in pale daylight, no glow, the bed made of nothing", "static", ""),
 (None, "3d", "basement_room.window (TIME=day)", "the small high window, daylight", "static", ""),
]
S["09.05"] = [
 (3.5, "gfx", "G12 timeline", "RESET (recovery). the fourth node lights; all four steady", "node lights 10 f", "TIP · VIDEO CALL · POLICE RESPONSE · SAFE RECOVERY"),
 (None, "map", "G1 map", "the swell: the wide map resolves on Huntington; both places cold white and still", "pull back 6%", ""),
]
S["09.06"] = [
 (None, "type", "G3 counter over map_table.string_amber", "the counter stops", "digits settle", "521 / DAYS MISSING"),
]
S["09.07"] = [
 (None, "type", "G3, same frame", "\"She was no longer missing.\": the word MISSING lifts away", "word erodes 20 f", "521 DAYS"),
]

# ---------------- 10 WHAT THE COURT RECORD SAYS ----------------
S["10.00"] = [
 (None, "doc", "evidence table, new page", "a clean page slides under the lamp", "push 2%", "WHAT THE COURT RECORD SAYS (chapter) / NOVEMBER 2, 2026"),
]
S["10.01"] = [
 (4.0, "type", "G14 over evidence table (soft)", "the first dated legal step", "rise 22 f", "NOV 2 — COMPLAINT FILED"),
 (5.0, "doc", "evidence table + G13 complaint caption (or DOJ release)", "a mark under the charge's words as spoken", "push 3%; mark", "document text"),
 (None, "map", "G1 map", "\"across state lines\": the Utah–Idaho and Idaho–Oregon borders light cold as the arc crosses them", "borders light in turn", ""),
]
S["10.02"] = [
 (3.3, "photo", "C19 Boise federal courthouse (fallback boise_court.plaza, new stage)", "the federal building at dusk", "push 3%", "BOISE, IDAHO"),
 (None, "3d", "courtroom.bench", "the bench and empty chair, low", "static", "NOV 4 — FIRST APPEARANCE"),
]
S["10.03"] = [
 (4.5, "doc", "evidence table + G13 complaint", "the page with the allegations; nothing marked on them", "push 2%", "document text"),
 (4.5, "doc", "evidence table + G13 DOJ release", "a mark under the release's words on online spaces (verified text only)", "push 2%; mark", "document text"),
 (4.0, "map", "G1 map", "a third place appears: Boise, between Utah and Oregon", "push 2%", "BOISE"),
 (4.0, "3d", "game_table.ring", "\"None of that means the game...\"", "drift 2%", ""),
 (3.5, "3d", "game_table.two", "\"connecting the missing girl with another player\"", "static", ""),
 (None, "gfx", "game_table.chain_2 + G10", "\"who helped raise the alarm\"", "static", "GIRL · OTHER PLAYER"),
]
S["10.04"] = [
 (4.5, "3d", "courtroom.table", "the empty defence table and chair, the bench soft beyond", "push 2%", ""),
 (4.5, "type", "courtroom.wide + G15", "the date of the record's last word", "static", "NOVEMBER 7, 2026"),
 (4.0, "3d", "courtroom.bench", "the empty bench", "static", ""),
 (None, "doc", "evidence table + G13 complaint caption", "the caption page, unmarked: an accusation", "push 2%", "document text"),
]
S["10.05"] = [
 (3.7, "gfx", "G4 calendar NOVEMBER 2026", "the 2nd and 4th ringed; the days after the 7th blank", "push 2%", "NOVEMBER 2026"),
 (None, "photo", "C19 second crop (fallback boise_court.steps)", "the building's steps and plaza", "drift 2%", ""),
]
S["10.06"] = [
 (None, "gfx", "G12 timeline", "all four nodes, SAFE RECOVERY steady", "static", "TIP · VIDEO CALL · POLICE RESPONSE · SAFE RECOVERY"),
]

# ---------------- 11 WHAT THE GAME DID ----------------
S["11.00"] = [
 (None, "3d", "game_table.chain (LIT=0), chain_wide", "the four dark pieces", "push 2%", "WHAT THE GAME DID — AND DID NOT — DO (chapter)"),
]
S["11.01"] = [
 (None, "3d", "game_table.ring", "the ring under the lamp", "push 3%", ""),
]
S["11.02"] = [
 (None, "3d", "game_table.shadow", "the wrong shadow: the headline hides the rest", "static", ""),
]
S["11.03"] = [
 (3.0, "gfx", "game_table.two + G11 band", "the five-word chain runs across the lower third; the first word lights amber", "static", "CONNECTION"),
 (3.0, "gfx", "gamer_room.screen + G11", "second word lights", "static", "DISCLOSURE"),
 (3.5, "gfx", "gamer_room.parent + G11", "third", "static", "PARENT"),
 (3.5, "gfx", "call_room.screen + G11", "fourth", "static", "FBI"),
 (None, "gfx", "house_exterior.door_day + G11", "fifth: the open door", "static", "RESCUE"),
]
S["11.04"] = [
 (3.0, "gfx", "G11 full frame", "all five lit, joined by an amber line", "static", "CONNECTION · DISCLOSURE · PARENT · FBI · RESCUE"),
 (None, "gfx", "G11 full frame", "\"Remove any one\": PARENT goes dark and the line breaks there", "one node dims 12 f", ""),
]
S["11.05"] = [
 (4.5, "gfx", "G8 lobby, full frame, every row cold", "online spaces: the list, no amber", "push 3%", ""),
 (4.5, "map", "G2 North America at night", "many faint cold points: the wider digital world", "pull back 5%", ""),
 (4.0, "map", "G2", "\"a route to help\": one path among the points lights amber", "path draws 40 f", ""),
 (None, "3d", "game_table.top", "\"not an emergency service\": the ring from above", "static", ""),
]
S["11.06"] = [
 (3.5, "3d", "game_table.chain (LIT=4)", "all four lit", "push 2%", ""),
 (None, "gfx", "G11 close on one lit link", "close on the network mark (a link icon), not a hero", "push 5%", ""),
]

# ---------------- 12 DAY 521 ----------------
S["12.00"] = [
 (None, "3d", "lake_town.lake (TIME=night)", "the lake at night, the far range a line", "push 2%", "DAY 521 (chapter) / [home town], UTAH"),
]
S["12.01"] = [
 (None, "type", "G3 over lake_town.lake (night)", "the number alone", "rise 22 f", "521"),
]
S["12.02"] = [
 (4.0, "map", "G1 map, both places", "the date sets under the Utah pin as spoken", "pull back 3%", "MAY 29, 2025"),
 (None, "map", "G1 map, Oregon end", "the date sets under the Oregon point as spoken; the ruler line between them", "pan west 3%", "NOVEMBER 1, 2026"),
]
S["12.03"] = [
 (4.5, "gfx", "G5 day grid", "521 small squares, one per day, by month: the whole stretch at once", "slow pull back 8%", ""),
 (3.5, "3d", "girl_room.wide (TIME=dusk)", "her room in Utah", "push 2%", ""),
 (None, "3d", "lake_town.porch (TIME=night)", "the porch light, still on", "static", ""),
]
S["12.04"] = [
 (3.5, "3d", "search_desk.wide", "\"the investigation continued\"", "push 2%", ""),
 (3.5, "3d", "gamer_room.chair", "\"reached someone who paid attention\"", "push 2%", ""),
 (3.0, "gfx", "G5 day grid", "the last square fills", "square fills 12 f", "521"),
 (None, "map", "G1 map", "\"found alive\": the Huntington point, cold white, steady", "static", ""),
]
S["12.05"] = [
 (3.5, "3d", "game_table.ring", "the ring, the lamp a little lower", "push 2%", ""),
 (None, "3d", "lake_town.dawn_lake (TIME=dawn)", "the held 1.5 s of silence lands on the first pale sky over the lake", "push 2%", ""),
]
S["12.06"] = [
 (None, "3d", "girl_room.dawn_wide (TIME=dawn)", "pale gold in her window", "push 2%", ""),
]
S["12.07"] = [
 (None, "3d", "lake_town.dawn_porch (TIME=dawn)", "the porch light still on as the sky lightens", "push 2%", ""),
]
S["12.E"] = [
 (6.0, "type", "lake_town.dawn_lake + G17", "the last words of the film", "rise 22 f, hold", "FOUND SAFE"),
 (None, "3d", "lake_town.dawn_lake (sun higher: second render)", "clean dawn frame for the end screen; the final note decays", "push 1%", ""),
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
