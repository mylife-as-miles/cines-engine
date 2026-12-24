export const meta = {
  name: '521-stages-v3',
  description: 'Build Blender stages of 521 Days Missing on CPU ([model] agents), each with an independent critique and one fix round; the cast only in the run given cast:true',
  phases: [
    { title: 'Cast', detail: 'people.py for this film and a cast sheet' },
    { title: 'Build', detail: 'one builder per stage; renders queue through shoot.py' },
    { title: 'Critique', detail: 'an independent critic scores the final frames and checks the survivor rules' },
    { title: 'Fix', detail: 'the fixer applies the critique and re-renders' },
  ],
}

const ROOT = '/home/user/cines-engine/claude-youtube/521-days-missing'
const BRIEF = `${ROOT}/scenes/AGENT_BRIEF.md`
const PRIZE = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const MAX_CRITIQUES = 2
const MODEL = 'opus'   // the author: sub-agents run on [model]
const ALL_STAGES = [{"name": "house_exterior", "people": false, "chapters": "03 A House in Oregon; 08 (last line); 09 The Rescue", "beats": "An anonymous house in a small high-desert town in eastern Oregon, at night: 'a place nobody could locate'. Flat dry lots, a gravel shoulder, a low wire fence, utility poles and sagging wires, a few far-apart houses, low bare hills on the horizon under a faint cold sky, one cold streetlamp down the road. The house: single storey, frame, low-pitched roof, small porch, raised concrete foundation with ONE small basement window at ground level. It must not copy any real house: no number, no name, nothing identifying. At night the house is dark; the only light is a faint AMBER glow in the basement window (the phone inside: the film's signal colour, used nowhere else in this stage). A dark parked vehicle beside the house, unlit. Dial TIME=night (default) | afternoon. In the afternoon variant (the rescue, 1 November): flat overcast daylight, the front door standing open, NO people, no amber. FROM THE SHOT PLAN: New camera road_far: about 135 mm from far down the valley, low; fence posts and dry grass in the foreground, three hazed layers of hills, the house a dark speck a third of the way in, sky two thirds of the frame; it must not look like a toy. The afternoon door frame: flat daylight, the door held open, real porch materials, nobody in frame. The plan puts no patrol cars at the house: keep the dial CARS=0|1 if the module already has it, but render only CARS=0.", "cameras": "wide (establishing from across the road, low, dry grass and fence in the foreground, the house small under a big dark sky; leave clean dark sky for a place-and-date super); approach (closer three-quarter view: porch, door, the basement window at ground level); window (low and close on the basement window: the amber glow behind dusty glass, grass blades in front); door (the front door, closed, porch light off, straight and still); high (high oblique, the lot isolated in darkness with its single amber point); road_far (see above). Renders (file names exact): at TIME=night with AMBER=0 (basement window dark) AND with AMBER=1 (faint amber glow) for wide, approach, window, high and road_far, named final_<cam>_amber0.png and final_<cam>_amber1.png, identical in every other respect so each pair registers to the pixel; door at TIME=night (final_door_night.png) and at TIME=afternoon with the front door standing open (final_door_afternoon.png), the same camera and lens so they register to the pixel for a match cut; wide at TIME=afternoon (final_wide_afternoon.png)."}, {"name": "canyon_river", "people": false, "chapters": "02 The Day She Disappeared", "beats": "Logan Canyon, Utah, at the end of dusk: a two-lane mountain road with a steel guardrail above a fast dark river, steep rock walls and conifers as dark masses, the last cold blue light in a narrow strip of sky. The allegation is that her phone was thrown into the river here. Do not show a throw, a hand or a person. Show the moment after: rings spreading on black water and a small AMBER glow just under the surface, going down and out (the signal dying); and a vehicle's tail lights leaving. The vehicle is a generic dark shape, no make; its tail lights are dull and desaturated (not a red accent). FROM THE SHOT PLAN: water: in addition to the still, render a 24-frame sequence with the camera locked (rings spreading, the amber glow descending; the glow and the phone centred at frame point P = (x 0.50, y 0.56)) into out/stages/canyon_river/water_seq/####.png at 1280x720 and 32 samples, plus one matte frame of the amber glow alone, because the grade turns amber nearly white and the edit will composite the amber from the matte after the grade. New camera water_close: closer through the black slack water onto the generic slab phone lying under the surface, screen dark, rings faint; the phone at P and about 22 % of the frame's width (the same size as the phone in basement_room's phone camera); cold and stylised, no river-bed stones, nothing that reads as recovered evidence.", "cameras": "road (wide: the road curving along the river, guardrail, rock wall, tail lights small and far ahead); rail (the guardrail close in the foreground, the river below and beyond, the empty shoulder); water (steep, nearly straight down on the black water: concentric rings and the small amber glow under the surface); water_gone (the same framing, rings fading, no glow: a match frame for a straight cut); away (long lens: the tail lights about to pass out of sight round the bend); water_close (see above)."}, {"name": "game_table", "people": false, "chapters": "06 The Stranger in Among Us; 07 The Person Who Listened; 11 What the Game Did", "beats": "An abstract picture of 'a game built around hidden information', with nothing copied from any real game: a round dark table under one hanging lamp in black space, and ten plain board-game pawns (a sphere on a tapered body, about 5 cm tall, matte, in ten quiet desaturated tones) standing in a ring. One pawn is the same as the others but its shadow falls the other way (the hidden role). Then the chain of people who passed the warning on: FOUR pieces in a line, left to right, well apart: a small pawn, a small pawn, a taller pawn, and a plain dark block (the girl, the other player, the parent, the FBI). Dial LIT lights them one after another from the left with a small pool each and an AMBER rim (LIT=4: all four lit). The graphics will write a word under each, so leave the table clear in front of each piece. FROM THE SHOT PLAN: chain: render LIT=0 and LIT=4 only (final_chain_0.png, final_chain_4.png), plus a matte pass per piece (its pool and rim, white on black, final_chain_matte_1.png to final_chain_matte_4.png) so the edit can composite the states 1, 2, 3 and FBI-only with identical framing. New camera ring_out: one pawn alone just outside the lamp's pool at the edge of the dark, the ring soft in the light behind; low, shallow focus, never square-on. two: keep the table clear between the two pawns (an amber thread will be drawn between them) and write the two pawns' base positions in frame pixels to out/stages/game_table/two_positions.json.", "cameras": "ring (three-quarter view of the ring of ten pawns in the lamp's pool); ring_out (see above); shadow (close on the one pawn whose shadow falls the wrong way, its neighbours soft); two (two pawns turned toward each other a little way out of the ring: a connection); top (straight down on the ring: a graphic circle); chain (the four pieces in a line, from slightly above, with clear table below each for a word)."}, {"name": "lake_town", "people": false, "chapters": "02 The Day She Disappeared (opening); 04 The Search Did Not Stop; 12 Day 521 (ending)", "beats": "[home town], Utah, a small resort town on the shore of a very wide, pale lake ([home lake]) with long low mountains across the water. A main road with a few low buildings whose signs are blank, streetlamps, a row of parked cars as dark shapes, power lines; a family house with its porch light on and an empty porch (the family waiting; the light is cold-white, not amber). Empty of people. Dial TIME=dusk (default: deep blue hour, lamps on) | night | dawn. The dawn variant is the film's last image: a quiet sunrise over the lake, the sky going from cold to pale gold behind the mountains (the only place in the film where warm light is allowed in the sky), the road empty and wet. FROM THE SHOT PLAN: lake at TIME=dusk, night and dawn (final_lake_dusk.png, final_lake_night.png, final_lake_dawn.png) registered to the pixel (the film's last cut is a match cut from night to dawn: same camera, only the light changes; dawn pale gold behind the mountains, cool at the edges, no flare); porch at TIME=dusk and night (final_porch_dusk.png, final_porch_night.png); street at TIME=dusk; window at dusk.", "cameras": "lake (wide across the water to the mountains, a strip of shore and road in the foreground; clean sky for the date-and-place super); street (low down the empty main street toward the lake, lamps receding); porch (the family house: porch light on, empty steps, a dark window); window (closer: one upstairs window lit, curtains still)."}, {"name": "basement_room", "people": true, "chapters": "03 A House in Oregon; 05 The Phone With No Cell Service; 06 The Stranger in Among Us", "beats": "The room where she was allegedly kept, shown with restraint: bare, quiet, never violent. A basement room with painted concrete-block walls, exposed joists and a pipe overhead, one small high window (the same one seen from outside), a plain bed or mattress on a low frame with a blanket, a crate as a side table. A short flight of wooden stairs up to a CLOSED door with a line of cold light under it. On the blanket lies a generic slab phone with no brand; its screen (name the face object screen_phone) glows amber-white and is the only warm light: it lights the folds of the blanket and nothing else. One camera shows the girl (people.py's teen): a small statue figure seen from BEHIND, hood up, sitting on the floor against the bed or on its edge, bent toward the glow, so the phone's light rims her outline; no facial feature may be visible from any camera, and her hands are hidden by her body or knees (no loose hands). Nothing that suggests restraint or harm: no chains, no locks in close-up, no mess. FROM THE SHOT PLAN: Dial PHONE=off|dark|on (no phone; the phone with black glass; the phone lit). phone: frame so the screen's centre sits at frame point P = (x 0.50, y 0.56) at about 22 % of the frame's width; render PHONE=dark and PHONE=on with identical seeds (final_phone_dark.png, final_phone_on.png) and return the screen corners. room and window at TIME=day with PHONE=off (pale daylight, no glow: final_room_day.png, final_window_day.png); window also at TIME=night with PHONE=off (final_window_night.png). stairs_door once with PHONE=off and nothing amber in frame. figure: ONE render only, PHONE=on: the small hooded statue from behind at a level angle (not from above), bent toward the glow, hands hidden by the body, no facial feature from any angle; check it enlarged.", "cameras": "stairs_door (from the foot of the stairs looking up at the closed door and the light under it); room (wide, no figure); figure (see above); phone (macro on the phone lying on the blanket, the screen nearly square to the lens and unobstructed, for graphics; return its corners); window (from inside, the small high window)."}, {"name": "call_room", "people": true, "chapters": "01 The Call (cold open); 07 (last line); 08 November First", "beats": "1 November 2026: federal agents listen in on a video call. A plain federal field-office meeting room at night, generic, no seals or insignia: a long table, an open laptop (prop 'laptop') whose screen (name it screen_laptop) is the brightest thing in the room, a conference speakerphone with one small light, notepads, a mug, chairs, slatted blinds with a cold city glow behind, a blank whiteboard. Three agents as statues (people.py): one seated close to the laptop leaning in to listen, one standing with arms folded, one further back by the blinds. They are listening, not talking. The screen's light rims them. No amber except the speakerphone's light in the speaker camera. FROM THE SHOT PLAN: New camera speaker: close on the conference speakerphone with its small light lit AMBER (the edit recolours it cold for the earlier shot), the laptop's glow soft behind. No pen may lie across a notepad anywhere in the room (it reads as a blade on the knife lines): keep any pen in a cup or off the table.", "cameras": "wide (the dark room, the lit island at the laptop, the agents as rim-lit shapes; the film's first image, so compose it to hold 10 seconds); over (over the seated agent's shoulder toward the laptop screen, screen readable as a plate); screen (tight and square on the laptop screen for graphics; return its corners); listen (close profile of the seated agent listening, the screen's light on the face, blinds soft behind); standing (the standing agent from a low angle, arms folded, blinds behind); table (straight down on the table: laptop, speakerphone, notepad, mug; a graphic composition); speaker (see above)."}, {"name": "gamer_room", "people": true, "chapters": "06 The Stranger in Among Us; 07 The Person Who Listened", "beats": "Somewhere else, never identified: the other young player's desk at night, and the moment the warning is handed to a parent. A teenager's desk: a monitor (name its face screen_monitor) glowing cool, a keyboard, a mouse, a headset lying on the desk, a blank poster, shelves; the chair EMPTY (the child is never shown). The bedroom door stands open to a hallway lit cool-white. In the hallway or kitchen beyond: one adult statue (people.py's parent) seen from behind, a phone raised to the ear, arm and hand clearly attached. Ordinary, calm, domestic. FROM THE SHOT PLAN: Dial CHAIR=desk|door: the empty chair pulled in at the desk, or turned toward the open door; the chair camera renders both with identical framing for a match cut (final_chair_desk.png, final_chair_door.png); the desk camera uses CHAIR=door.", "cameras": "desk (wide of the desk: the screen's glow, the headset, the empty turned chair); screen (tight and square on the monitor for graphics; return its corners); headset (close on the headset lying on the desk, the screen soft behind); door (from the desk toward the open door and the lit hallway: the hand-off); parent (the adult from behind in the hall or kitchen, phone at the ear); chair (see above)."}, {"name": "search_desk", "people": true, "chapters": "04 The Search Did Not Stop; 08 November First; 10 What the Court Record Says", "beats": "The search that did not stop: a small county sheriff's office at night, generic, no insignia. A desk as a lit island under a desk lamp (prop 'desk-lamp'): case folders (prop 'file-folders'), a desk phone, a mug, a keyboard. On the wall behind, a large blank map board with pins and thread (name its face page_map; the graphics draw the map) and a blank paper wall calendar (page_calendar). One deputy (people.py) as a statue seen from behind at the desk, working late. Cold light, patient, unglamorous.", "cameras": "wide (the office at night, the desk island, the map board behind); map (square on the map board for graphics; return its corners); calendar (square on the wall calendar for graphics; return its corners); folders (close on the folders and the lamp's pool); phone (the desk phone, silent, the room soft behind); deputy (the deputy from behind at the desk, the map beyond)."}, {"name": "desert_road", "people": false, "chapters": "02 (last line); 08 (last line); 09 The Rescue", "beats": "The road between the two states, and the response. A straight two-lane highway across high desert in eastern Oregon: sagebrush, a wire fence, reflector posts with blank faces, far hills, a huge sky. Dial TIME=night (default: one pair of tail lights far ahead, going away: 'the vehicle continued toward Oregon') | afternoon (overcast daylight: two generic marked patrol cars driving toward the horizon, light bars cold white-blue) | stop (afternoon: a dark generic vehicle pulled onto the gravel shoulder with a patrol car behind it, light bar lit, doors closed, NO people: the separate traffic stop). No make, no plate text, no insignia, no amber.", "cameras": "night_away (low on the centre line, the tail lights small in the dark); day_response (TIME=afternoon: the two patrol cars from behind heading to the horizon); day_side (TIME=afternoon: long lens across the sagebrush, the cars passing behind fence posts); stop (TIME=stop: the two vehicles on the shoulder from across the road, small in a wide frame); stop_bar (TIME=stop: close on the patrol car's light bar and windscreen reflections, no one visible)."}, {"name": "girl_room", "people": false, "chapters": "02 The Day She Disappeared; 04 The Search Did Not Stop", "beats": "'The ordinary details that suddenly become unbearable: a phone that goes silent and belongings left behind.' A teenager's bedroom in the family home in Utah, kept as it was: a made bed, a desk with a lamp, a charging cable lying on the desk with nothing plugged into it, a backpack on the floor, a jacket on the chair, a window with blue dusk. No photographs, no name, no posters with words, nothing that identifies her. No people. Still and cared for, not messy.", "cameras": "wide (the room from the doorway, the bed and the desk, the window's blue); cable (close on the desk: the charging cable and the empty place where a phone would lie); backpack (the backpack and jacket, low); doorway (from the hall, the door half open, the room beyond, a line of hall light on the floor)."}, {"name": "courtroom", "people": false, "reuse": "../prize-that-became-a-prison/scenes/stages/courtroom.py (and courtroom_mats.py, courtroom_set.py)", "chapters": "10 What the Court Record Says", "beats": "An initial appearance in US federal court: an empty, generic courtroom, the bench and the empty defence table, cold window light. No seal, no flag detail, no people. Reuse the last film's courtroom stage (copy its three files into this film's scenes/stages under this film's names, keep what works, remove anything specific to that film such as a dock or anything that reads as a foreign court, and re-light for this film).", "cameras": "wide (the empty courtroom from the back of the gallery); bench (the judge's bench and empty chair, low); table (the empty defence table and chair, the bench soft beyond)."}, {"name": "evidence_table", "people": false, "reuse": "../prize-that-became-a-prison/scenes/stages/evidence_table.py and its helpers evidence_table_mats.py, evidence_table_paper.py (and _art.py, _tote.py only if needed)", "chapters": "04, 08, 10: the public records (the FBI's and the Justice Department's releases; the court steps)", "beats": "The channel's evidence table: a dark wood table under one lamp in a dark room, on which a real page lies; the typeset text of a public record is composited onto the blank page later, with a pale mark drawn under a phrase as the narrator says it. Copy the last film's evidence_table into this film's stages (as evidence_table.py and evidence_table_*.py helpers), REMOVE all of that film's props (passport, passes, bags, tickets, tote and any art), re-grade the lamp neutral-cold, keep the paper sheets blank, keep its page corner metadata so shoot.py writes final_<cam>.corners.json.", "cameras": "page (a single blank page, close and nearly square, room for a typeset record; return corners); page_foot (the lower part of a page and the table edge; return corners); overhead (straight down on the table with two or three blank pages laid out)."}, {"name": "map_table", "people": false, "chapters": "02 to 08: the distance between Utah and Oregon", "beats": "A small stage with its own dark wood table and one lamp in a dark room, built in map_table.py (do not import evidence_table: another agent is building it at the same time): a matt paper map sheet named page_map, about 1.2 x 0.8 m, lying on the table, blank (the map graphic is composited onto it later; return its corners); two steel map pins with round cold-white heads at about (0.62, 0.62) and (0.18, 0.30) of the sheet ([home town] in Utah to the lower right, Huntington in Oregon to the upper left); a taut thin cotton string between them casting a fine shadow. Dial STRING=cold|amber: amber gives the string a weak emissive amber core and a faint amber line on the paper beneath it (the signal colour); cold is plain off-white cotton.", "cameras": "string_low (85 mm, f/2, 3 cm above the paper at the Utah pin, looking along the string to the Oregon pin in blur; render STRING=cold and STRING=amber with identical framing: final_string_low_cold.png, final_string_low_amber.png); sheet (the whole sheet from above at a slight angle, pins and string; return corners)."}, {"name": "relay_void", "people": false, "chapters": "11 What the Game Did, and Did Not, Do", "beats": "The last film's void grammar (study ../prize-that-became-a-prison/scenes/stages/void_stage.py and its boards): black space, a dark floor, four real-sized objects in four overhead pools along a receding diagonal about 1.2 m apart: a generic slab phone with an amber screen; a headset; a household cordless phone lying face down; an open laptop (prop 'laptop') with a blank cold glow. A thin line of amber light on the floor joins the lit pools. Dial LIT as a four-digit mask: 1000, 1100, 1110, 1111, 1101 (1101: the third pool dark and the line broken after it). No door frame, no people. Low angles, haze, wear; never square-on.", "cameras": "line (low along the diagonal with clear floor under each pool for a word; render LIT=1000, 1100, 1110, 1111, 1101 as final_line_<mask>.png with identical framing and write the four word positions in frame pixels to out/stages/relay_void/word_positions.json); headset (LIT=1100); handset (LIT=1110); laptop (LIT=1111): one close shot each."}]
const STAGES = ALL_STAGES.filter(s => args.names.includes(s.name))
const RUN_CAST = args.cast === true

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    cameras: { type: 'array', items: { type: 'object', properties: {
      name: { type: 'string' }, beat: { type: 'string' }, graded_path: { type: 'string' }, raw_path: { type: 'string' }, variant: { type: 'string' } },
      required: ['name', 'beat', 'graded_path'] } },
    changes: { type: 'string' },
    weaknesses: { type: 'array', items: { type: 'string' } },
    helper_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['cameras', 'changes', 'weaknesses'],
}

const CRIT_SCHEMA = {
  type: 'object',
  properties: {
    scores: { type: 'object', properties: {
      composition: { type: 'number' }, lighting: { type: 'number' }, materials: { type: 'number' },
      set_dressing: { type: 'number' }, grounding_scale: { type: 'number' }, cast: { type: 'number' },
      story_read: { type: 'number' }, technical: { type: 'number' } },
      required: ['composition', 'lighting', 'materials', 'set_dressing', 'grounding_scale', 'cast', 'story_read', 'technical'] },
    rule_violations: { type: 'array', items: { type: 'string' } },
    pro_level: { type: 'boolean' },
    verdict: { type: 'string' },
    fixes: { type: 'array', items: { type: 'object', properties: {
      priority: { type: 'number' }, camera: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } },
      required: ['priority', 'problem', 'fix'] } },
  },
  required: ['scores', 'rule_violations', 'pro_level', 'verdict', 'fixes'],
}

const CAST_PROMPT = `You are the cast agent for the documentary "521 Days Missing". Read the shared brief first and follow it exactly: ${BRIEF}
Then read ${ROOT}/design/DECISIONS.md, /home/user/cines-engine/claude-youtube/noir-kit/README.md, noir-kit/cast.py and noir-kit/rigged.py, and
${ROOT}/scenes/people_prize_reference.py (the last film's people module: a working example of this film's needs: its fabric rule,
_dress, officer, staff and man helpers; its named characters do not belong in this film).

${ROOT}/scenes/people.py and ${ROOT}/scenes/stages/cast_sheet.py already exist from earlier runs that were interrupted on 4 December before any review: read both and continue them rather than starting over. The first previews are in ${ROOT}/out/stages/cast_sheet/ (p1_*); the author has seen them: the hood hides the face, but the girl's figure reads as a crude blob (a lumpy shape with no shoulders, no sleeves and no real hood shape). Make her read as a real teenager in a real hooded sweatshirt: shoulders, sleeves, the hood's opening and fabric folds, a natural seated hunch. Keep people.py's API stable: other agents are waiting to use it. It is this film's whole cast, so every stage shows the same people. Keep the fabric rule and the useful
generic helpers; remove the last film's characters. Document the API in the module docstring. It must provide:
- teen(): the girl. She is only ever seen from BEHIND or as a silhouette: female, about 163 cm, slight, in a plain dark cold-grey
  hooded sweatshirt with the HOOD UP as real geometry (model the hood yourself; it must hide the head and every facial feature from the
  sides and from three-quarter behind, so that no camera placed behind or beside her can see a face), plain dark trousers, plain shoes.
  Give a helper that returns her seated and hunched (on a floor or a bed edge, knees up, arms round the knees or hands in her lap hidden
  by her body), for example teen(pose="sit_floor"|"sit_edge"|"stand").
- agent(name, variant=0|1|2): three federal agents who differ (two men and a woman; different height, build, age, hair, suit tint): plain
  dark suits or jacket and shirt, no insignia, no caps, no lanyards with text. Helpers or documented pose dicts for: seated leaning in to
  listen, standing with arms folded, standing by a window.
- parent(): one adult in plain home clothes (a cardigan or casual jacket), designed to be seen from behind, with a pose helper for a
  phone held to the ear in which the hand, forearm and sleeve are clearly attached and the elbow is bent naturally. Build a tiny generic
  slab phone for the hand (no brand).
- deputy(name, variant=0|1): a county deputy or state trooper in a plain dark uniform shirt and trousers, no patches or badges with detail,
  no hat (or the kit's peaked cap in a dark tone); a seated-at-desk pose seen from behind.
- mother(): an adult woman in plain clothes, designed to be seen from behind standing in a doorway or on a porch.
Then write ${ROOT}/scenes/stages/cast_sheet.py, a stage for scenes/shoot.py on a plain dark floor with one soft key and a rim light, with cameras:
lineup_front (the adults only, facing camera), lineup_back (everyone from behind, including the teen standing), teen_back (the teen seated,
from behind and slightly above, close enough to judge the hood: confirm no facial feature is visible), teen_side (the teen seated from
the side at eye height: confirm the hood hides the face; if anything of the face shows, fix the hood until it does not), parent_call (the
parent from behind with the phone at the ear, close enough to judge the hand and arm), agents (the three agents in their listening poses).
Render previews as you work (at most 14 renders in all), then final frames for every camera at --res 1280x720 --spp 64 named
final_<cam>.png in ${ROOT}/out/stages/cast_sheet/. Look at every final enlarged where a hand or the hood matters and fix what you see.
Save your report as JSON to ${ROOT}/scenes/agent_loop/reports/cast_sheet.json (create the folder) and return the structured report: each
camera's beat and graded and raw paths, what you built (the API), known weaknesses, helper problems.`

function buildPrompt(s) {
  const reuse = s.reuse ? `\nReuse: ${s.reuse}.` : ''
  return `You are the stage agent for "${s.name}" in the documentary "521 Days Missing".
Read the shared brief first and follow it exactly, including its hard rules and its "Lessons already paid for": ${BRIEF}
Then read ${ROOT}/design/DECISIONS.md and the script (${ROOT}/design/script/SCRIPT.md) for the chapters your stage serves: ${s.chapters}.
For the house look, open three or four boards in ${PRIZE}/design/boards/ (for example latest_home.jpg, latest_void_stage.jpg,
latest_tim_desk.jpg, latest_prison_exterior.jpg) and read one or two of that film's stage modules that are close to yours
(${PRIZE}/scenes/stages/: home.py, tim_desk.py with its screen corners, prison_exterior.py, void_stage.py, evidence_table.py) for how a
stage is put together. Read, never edit them; you may copy useful code into your own module.

Your stage: ${ROOT}/scenes/stages/${s.name}.py (helpers ${s.name}_*.py). Create it.${reuse}
What it must show: ${s.beats}
Cameras to deliver (you may add one if the stage needs it): ${s.cameras}
${s.people ? `People: only through ${ROOT}/scenes/people.py (read its docstring; the cast agent finished it before you started). Obey the survivor rules to the letter.` : 'This stage has no people in it: do not add any.'}
If ${ROOT}/scenes/stages/${s.name}.py already exists (an earlier run was interrupted on 4 December before any final frame, and its restart was paused the same day), read it and its helpers first and continue them rather than starting over.

Goal: frames that would sit in a fern or LEMMiNO documentary and read as professional CG in this channel's look: a lit island in the
dark, deep but readable shadows, cold desaturated light, amber only where your brief names it. Work like a careful set builder: a
complete, correct blockout first with all cameras framed (cheap previews), then realism: bevels that catch light, believable materials
with roughness variation and wear, contact shadows and grounding, motivated practical lights, restrained dressing that tells the place,
clean silhouettes, compositions with a clear subject and depth (foreground, subject, background), and no wide that looks like a toy.
Check every render critically against the brief and fix what you see. Keep within the render budget in the brief (at most 16 renders:
plan them; render several cameras in one build with a comma list or all).

Deliver final frames for every camera (and every variant your brief names) at --res 1280x720 --spp 64 named final_<cam>.png (variants:
final_<cam>_<variant>.png or the names your brief gives) in ${ROOT}/out/stages/${s.name}/; shoot.py writes final_<cam>_graded.png beside
each. Where a camera frames a screen or page for graphics, make sure its corners file is written. Save your report as JSON to
${ROOT}/scenes/agent_loop/reports/${s.name}.json (create the folder if needed) and return the structured report: for each camera its
beat and the graded and raw paths, what you built, known weaknesses, helper problems.`
}

function critiquePrompt(s, frames, round) {
  const list = frames.map(f => `- ${f.name}${f.variant ? ' [' + f.variant + ']' : ''} (${f.beat}): ${f.graded_path}`).join('\n')
  return `You are an independent, demanding reviewer of CG frames for a YouTube documentary. You did not make them.
Read ${BRIEF} (the film, the look, the hard rules, the lessons) and ${PRIZE}/design/REFERENCES.md (what fern's films do).
For a professional CG bar, look at a few stills from the reference Blender films: /home/user/leonxlnx/koi-pond-keycap/out/stills/
and /home/user/leonxlnx/cube-to-cafe-racer/media/stills.jpg (a different, high-key look: judge craft, not style), and at the channel's
own last film: ${PRIZE}/design/boards/latest_void_stage.jpg and latest_home.jpg.

Stage: ${s.name} — ${s.beats}
Final graded frames to review (open every one with the Read tool; open the raw .png beside one if colour or noise is in doubt; where a
hand, a hood or a small detail matters, crop and enlarge it with ffmpeg into your scratch folder and look again):
${list}

First check the hard rules and list every breach in rule_violations (empty if none): any facial feature of the girl visible; any hand
without the arm it belongs to; the accused shown as a figure; the other child shown; staged harm or restraint; legible text, a real
brand, logo, insignia or copied game art; amber used on anything but the signal named in the stage's brief; a red accent.
Then score 1-10 for the stage as a whole: composition (clear subject, framing, depth, no toy-like wide), lighting (motivated, contrast,
falloff, no flat fill, no clipping, deep but readable shadows), materials (believable, no plastic CG sheen, bevels, wear), set_dressing
(believable density, tells the place, restrained), grounding_scale (contact, no floating or intersecting, real sizes), cast (statue
people posed believably, no clipping, clothes; if the stage has no people, score how well the absence is staged), story_read (does each
frame carry its beat for a viewer who hears the narration), technical (noise, fireflies, aliasing, haze speckle). Set pro_level true
only if it would sit in a fern film without looking amateur. Be specific and harsh; do not round up. Then list the fixes that would
raise it most, highest priority first (1 = must; every rule violation is a priority 1), each tied to a camera where it applies, with
a concrete instruction a Blender Python author can act on (which object, what change, roughly what values). At most eight fixes. This is
critique round ${round}. Do not edit the stage's files or render. Save your critique as JSON to
${ROOT}/scenes/agent_loop/reports/${s.name}.critique${round}.json and return it.`
}

function fixPrompt(s, frames, crit, round) {
  const fixes = crit.fixes.map(f => `[P${f.priority}]${f.camera ? ' (' + f.camera + ')' : ''} ${f.problem} -> ${f.fix}`).join('\n')
  const viol = crit.rule_violations.length ? `\nRULE VIOLATIONS (fix these first, without exception):\n- ${crit.rule_violations.join('\n- ')}` : ''
  return `You are the stage agent for "${s.name}" in the documentary "521 Days Missing", fix round ${round}.
Read the shared brief first and follow it exactly: ${BRIEF}
Your module: ${ROOT}/scenes/stages/${s.name}.py (plus any ${s.name}_*.py helpers). What it must show: ${s.beats}
Cameras: ${s.cameras}

An independent reviewer scored the current final frames ${JSON.stringify(crit.scores)} and said: ${crit.verdict}${viol}
Their fixes, highest priority first:
${fixes}

Apply them, the priority 1 items first, verifying each with preview renders (--res 960x540 --spp 24, --nocast where the cast is not
involved; at most 16 renders in all, finals included, so batch cameras in one build). Use your judgement where a fix conflicts with the
brief or the look, and say so. Then re-render every camera and variant as final_<cam>.png at --res 1280x720 --spp 64 in
${ROOT}/out/stages/${s.name}/ (overwrite), and look at each final before you finish. Overwrite your report at
${ROOT}/scenes/agent_loop/reports/${s.name}.json and return the structured report with the final graded paths.`
}

function passes(c) {
  const v = Object.values(c.scores)
  const mean = v.reduce((a, b) => a + b, 0) / v.length
  return { ok: c.pro_level && c.rule_violations.length === 0 && Math.min(...v) >= 6 && mean >= 7.5, mean: Math.round(mean * 10) / 10, min: Math.min(...v) }
}

async function loop(s, rep) {
  const history = []
  for (let round = 1; round <= MAX_CRITIQUES; round++) {
    const crit = await agent(critiquePrompt(s, rep.cameras, round), { label: `critique:${s.name}#${round}`, phase: 'Critique', schema: CRIT_SCHEMA, effort: 'high', model: MODEL })
    if (!crit) break
    const p = passes(crit)
    history.push({ round, scores: crit.scores, mean: p.mean, min: p.min, pro_level: crit.pro_level, violations: crit.rule_violations, verdict: crit.verdict, fixes: crit.fixes })
    log(`${s.name}: critique ${round} mean ${p.mean}, min ${p.min}, violations ${crit.rule_violations.length}${p.ok ? ' — PASSED' : ''}`)
    if (p.ok) return { stage: s.name, passed: true, rounds: history, report: rep }
    if (round === MAX_CRITIQUES && crit.rule_violations.length === 0) {
      log(`${s.name}: stopped after ${MAX_CRITIQUES} critiques; its last fixes are recorded, not applied`)
      return { stage: s.name, passed: false, rounds: history, report: rep }
    }
    const fixed = await agent(fixPrompt(s, rep.cameras, crit, round), { label: `fix:${s.name}#${round}`, phase: 'Fix', schema: BUILD_SCHEMA, model: MODEL })
    if (fixed) rep = fixed
    if (round === MAX_CRITIQUES) return { stage: s.name, passed: false, rounds: history, report: rep, note: 'a rule violation was fixed after the last critique: not re-reviewed' }
  }
  return { stage: s.name, passed: false, rounds: history, report: rep }
}

const NEED_CAST = RUN_CAST
phase(NEED_CAST ? 'Cast' : 'Build')
const castDone = !NEED_CAST ? Promise.resolve(null) : agent(CAST_PROMPT, { label: 'cast', phase: 'Cast', schema: BUILD_SCHEMA, model: MODEL })
  .then(rep => rep ? loop({ name: 'cast_sheet', beats: 'The film\'s cast sheet: the girl (only ever from behind, hood up, no facial feature visible from any camera), three federal agents, a parent with a phone at the ear, a deputy and a mother, as matte statue people. Judge the people themselves, the hood, the hands and the clothes; set dressing and story do not apply (score them 6).', cameras: 'lineup_front, lineup_back, teen_back, teen_side, parent_call, agents', people: true }, rep) : { stage: 'cast_sheet', error: 'cast agent failed' })

async function runStage(s) {
  if (s.people) await castDone
  const rep = await agent(buildPrompt(s), { label: `build:${s.name}`, phase: 'Build', schema: BUILD_SCHEMA, model: MODEL })
  if (!rep) return { stage: s.name, error: 'builder failed' }
  return loop(s, rep)
}

// stages without people start at once; stages with people wait for the cast
const ordered = [...STAGES.filter(s => !s.people), ...STAGES.filter(s => s.people)]
const results = await pipeline(ordered, s => runStage(s))
const cast = await castDone
return { cast, stages: results }
