"""One-off: move the four environment views after the StillsLab study. The .md files stay the source of truth."""
import re, sys
from pathlib import Path
R = Path("/home/user/cines-engine/ai-film/princes-without-kingdoms/prompts/refs")

STUDY = ('The author again, 15 December, after "Yeah proceed" and before anything was made: "And check the stilllabs for '
         'references... Frames to study". The view was moved after that study; what was looked at, and what it changed, '
         'is in `design/REFERENCES_STILLSLAB.md`.')
STATUS = ("Not made. The go of 15 December was interrupted before any still was sent, and the view has changed since, "
          "so it waits for a new go.")
EYE_OLD = "- human eye-level perspective: the camera stands on the floor at the eye height of a standing person, level"
EYE_NEW = "- human eye-level perspective: the camera is level, at the eye height of a person seated in this room, about 1.2 metres from the floor"
SEATED = ("- **The camera is at a seated eye height,** not a standing one, because every shot in this room is of "
          "someone seated or close. The template's line on eye level now says so.")

def one(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70])
    return t.replace(a, b)

def between(t, start, end, new, after=None):
    i = t.index(after) if after else 0
    i = t.index(start, i) + len(start)
    j = t.index(end, i)
    return t[:i] + new + t[j:]

def bullets(xs): return "\n".join("- " + x for x in xs)

W = {}
W["ENV_korvenia.md"] = dict(
  choice_edits=[
    ("- **The window is behind her chair,**",
     "- **The camera has moved, after the frames you sent me to study.** It stood nine metres back and faced the window "
     "squarely, with the whole circle in view and the chair small: square-on, centred and far, which is how a wide comes "
     "out looking like a toy. Now it stands two metres from the chair and looks across the table at an angle: the chair "
     "near and dark at the left edge, then the lamp, then the violet light on the floor, then the window, too large for "
     "the frame. The whole circle is no longer seen. Say if you want it whole and I will find another way to keep it "
     "from looking small.\n"
     "- **The eclipse hangs low in the window,** so that it stays inside the frame from a seated eye height.\n"
     + SEATED + "\n- **The window is behind her chair,**"),
  ],
  look=[
    "Is it beautiful: a dark room, the lower curve of one colossal stone circle sweeping out of the frame, the black sun and its thin violet ring inside it, one warm point of lamp light.",
    "What is in front of what: the chair near and dark at the left edge, then the lamp, then the violet light on the floor, then the window. If it comes back square-on, centred and far, like a stage seen from the stalls, it has failed and I will say so.",
    "Only two lights: lamp gold near the table, dim violet from behind. No daylight, no blue, no white.",
    "The scale reads as real: the window too large for the frame, its wall two metres thick, the chair the size of a real chair. Not a model.",
    "The chair is empty. No people, no text.",
    "The terraces below in silhouette; at most a few pinpoint lamps.",
  ],
  light=None,
  light_edits=[("that lays a faint violet shape on the floor and", "that lays a long, faint violet shape on the floor toward the camera and")],
  geo=[
    "the room is a tall plain box of stone, about twelve metres wide, twelve deep and twelve high",
    "one wall holds one enormous round window about nine metres across, its lowest point one step above the floor; it is the only opening in that wall",
    "through the round window: the eclipse, a black disc ringed by a thin violet-white corona, hanging low inside the opening, just above the terraces, in a dark violet-black sky",
    "below the eclipse, the stepped terraces of the city fall away in black silhouette, with at most a few pinpoint lamps far below",
    "a low round table stands about five metres in front of the window",
    "on the table: a small brass horn player, and an oil lamp",
    "one high-backed chair stands at the table with its back toward the window, empty",
    "the room's only door is in a side wall, closed, in shadow",
    "the floor is otherwise bare: room to walk, and to stand a camera anywhere around the chair",
  ],
  other=[("one narrow door of dark wood bound with brass, in the right wall, closed", "one narrow door of dark wood bound with brass, in a side wall, closed")],
  comp="""The camera stands inside the room close to the chair, about two metres from it, and looks across the table toward the window wall at an angle of about forty-five degrees, not square to it.

The empty chair is the nearest thing in the frame. It stands at the left edge, large and dark against the lamp, its high back and one arm cut off by the left and bottom edges of the frame; its edge and the ivory shawl on its arm catch the gold. The table stands just beyond it, in the left third, with the lamp, the brightest point in the picture, and the little brass horn.

The round window is far too large for the frame to hold. Seen at an angle, it fills the right two thirds of the frame as one great curve of stone that rises from the floor and runs out of the top and the right edge of the frame; only its lower part is seen. The inner ring of the opening shows how thick the wall is. The eclipse hangs low inside the opening, in the right third of the frame, above the black terraces.

A long, dim violet shape of light lies on the floor from the window toward the camera and ends where the lamp's gold begins. The wall behind the chair and the upper left of the frame are in darkness.

This is not a square-on, centred view from far back.""",
  real="The scale must read as real: the round window is too large for the frame to hold; the chair, close to the camera, is the size of a real chair; the stone joints, the tooling lines and the far terraces grow finer with distance; a thin haze softens the far terraces. It must not look like a miniature, a scale model or a render.",
)
W["ENV_solforiz.md"] = dict(
  choice_edits=[
    ("- **One light:** the footlights, low, from the left. His casting still came back lit from the front; this prompt says the light dies a third of the way up and nothing comes from above.",
     "- **The camera has moved, after the frames you sent me to study.** It looked along the wing with his table and "
     "stool small in the distance. Now it stands beside his table and looks across the wing at an angle: table and "
     "stool near at the right edge, then the empty lit boards, then the curtain, then the gap with its lamps.\n"
     + SEATED + "\n"
     "- **One light plan, all from the stage side:** the footlights, low, and a ladder of six small brass lamps up the "
     "post beside the gap, which is new. Your bible asks for the theatre lighting of its second gallery in the dressing "
     "area. In those frames a string of small lights runs down the curtain's edge; here it lifts the light from the "
     "floor to the height of a seated face. Both are flame, both on the left, the side his eyes go to. His casting "
     "still came back lit from the front; this prompt says the light dies a third of the way up and nothing comes from above."),
    ("- **The left of the frame is the empty wing,** as in his shots, where the bible keeps half the frame for the partner who is not there.",
     "- **His place is at the extreme right and the left two thirds are empty boards,** as in the frame your bible "
     "points to, where it keeps that space for the partner who is not there."),
  ],
  look=[
    "Is it beautiful: one fall of red velvet as tall as a cliff, lit only at its foot; a ladder of small flames and a row of footlights in the dark; an empty shining floor.",
    "What is in front of what: the table and the stool near at the extreme right, then the empty boards, then the curtain, then the gap. If the stool comes back small and far, or the view square-on like a stage seen from the stalls, it has failed and I will say so.",
    "One light plan: warm brass-gold flame from the left, low and at head height. Nothing from above, nothing cold, no electric bulbs.",
    "The scale reads as real: each fold of the curtain wider than a person, the stool the size of a real stool. Not a model.",
    "The stool is empty. No people, no text.",
    "The rock in bands with pale mineral seams; the haze of smoke catching the light and fading upward.",
  ],
  light="THE LIGHT COMES FIRST. One light plan, all of it flame and all of it from the stage side, on the left. The footlights of the stage: a row of small brass lamps at floor level, seen through the gap beside the curtain. And a ladder of six small brass lamps fixed one above another up the post at the edge of that gap, the lowest at knee height and the highest just above head height, each a small steady flame. Their warm brass-gold light comes in from the left, runs along the boards, reaches the table at the height of a seated face, climbs the foot of the great curtain and of the rock wall, and dies before it is a third of the way up. Everything above is darkness. There is no light from above, no spotlight, no beam, no daylight, no electric bulb and no cold or blue light.",
  light_edits=[],
  geo=[
    "the wing is a long, narrow, very tall space like a canyon, about eight metres wide; its top is never seen",
    "its right side is the cut rock wall of the cliff",
    "its left side is the great curtain: one single fall of red velvet that hangs from the darkness to the boards",
    "just beyond the curtain's edge, a gap about two metres wide opens onto the stage; through it, low down, a strip of bare stage boards and the row of footlights seen from the side, with the black of the house beyond",
    "on the post at the edge of the gap, the ladder of six small brass lamps, lit",
    "against the rock wall on the right stand a small plain table and one stool, empty: the actor's place",
    "between the table and the curtain there are about six metres of bare boards with nothing on them",
    "beyond the table the wing runs on into darkness to a small stage door",
    "a camera can stand anywhere along the wing",
  ],
  other=[
    ("the footlights, through the gap beside the curtain: low, warm brass-gold, from the left\n\nSecondary motivated source:\n\nnone; only the bounce of that light off the pale boards",
     "the footlights, through the gap beside the curtain: low, warm brass-gold, from the left\n\nSecondary motivated source:\n\nthe ladder of six small brass lamps on the post at the gap: the same flame, on the same side, from knee height to just above head height; and the bounce of both off the pale boards"),
    ("the footlights: small brass shells, each with a low flame, in a row along the edge of the stage; no electric fittings",
     "the footlights: small brass shells, each with a low flame, in a row along the edge of the stage; the ladder of six small brass lamps on brackets up the post at the gap, each with a low flame; no electric fittings"),
    ("- the row of brass footlights, seen through the gap\n", "- the row of brass footlights, seen through the gap\n- the ladder of six small brass lamps on the post at the gap\n"),
  ],
  comp="""The camera stands in the wing beside the actor's table, about two metres from it, and looks across the wing toward the curtain and the gap at an angle. It does not look along the wing's centre line and it is not square to anything.

The table and the empty stool are the nearest things in the frame. They stand at the extreme right edge, large, cut off by the right and bottom edges of the frame; the paint pot and the closed playbook on the table catch the light from the left. The rock wall rises behind them and out of the top of the frame.

The left two thirds of the frame are empty: bare boards, shining where the low light runs along them toward the camera, and beyond them the great curtain, seen at an angle, hanging from above the top of the frame to the boards. Nothing stands on that floor.

The gap onto the stage sits in the left third of the frame: the ladder of small lamps on its post, and through the gap the footlights seen from the side as a short row of small warm points, with the black of the house beyond. The far end of the wing is darkness.

This is not a square-on, centred view from far back.""",
  real="The scale must read as real: the stool and the table, close to the camera, are the size of real furniture; each fold of the curtain is wider than a person; the bands of the rock and the folds of the curtain grow finer as they rise and fade into the dark. It must not look like a miniature, a scale model or a render.",
)
W["ENV_aethelgard.md"] = dict(
  choice_edits=[
    ("- **The smoked glass becomes two rows of tall fins** that petitioners walk between. One of them, close to the lens, is the edge that steals Cael's reflected eye.",
     "- **The smoked glass becomes two rows of tall fins** that petitioners walk between, and one more that stands "
     "alone within arm's reach of his chair. That one carries his reflection: your bible asks for it offset by a "
     "fraction, as in the double portrait it points to."),
    ("- **The master looks straight at the door,** because that is the hall at its strongest. Cael's portraits are taken from the side, with the door at screen left as the bible has it; each first frame says so.",
     "- **The camera has moved, after the frames you sent me to study.** It stood on the centre line and looked "
     "straight at the door: square-on, centred and far, which is how a wide comes out looking like a toy. Now it stands "
     "beside his chair and looks down the hall at an angle: the sheet of smoked glass near at the right edge, then the "
     "table and the crown, then the long pale path, with the blade of light and the door far away in the left third, "
     "where the bible puts the door.\n"
     + SEATED + "\n"
     "- **A bare wall stands behind his chair,** plain stone of one tone, as in the box test your bible points to: "
     "nothing behind his face."),
  ],
  look=[
    "Is it beautiful: a black hall, and far off at the left one thin blade of cold light from floor to roof with the door at its foot; its light running the length of the floor to a crown on blue wool.",
    "What is in front of what: the smoked glass near at the right edge, then the table, the crown and the chair, then the path and the fins, then the blade of light. If it comes back with the door dead centre, like a stage seen from the stalls, it has failed and I will say so.",
    "One light: cold blue-grey dusk through the slot. No fire, no warmth, nothing from above.",
    "The scale reads as real: the door as tall as four men and still small, the glass beside the chair five metres tall, the chair the size of a real chair. Not a model.",
    "The chair is empty. No people, no text.",
    "The reflection in the near glass: dim, and a little displaced.",
  ],
  light="THE LIGHT COMES FIRST. One source. Cold blue-grey dusk enters through a single tall open slot in the far end wall, above the door. It falls as one narrow blade of light down the length of the floor, along the worn path, and catches the edge of each glass fin, the rim of the crown and one arm of the chair. Everything outside the blade is deep slate shadow. The sun has set. There is no fire, no torch, no lamp, no candle and no warm light anywhere.",
  light_edits=[],
  geo=[
    "the hall is a long, narrow, very tall space cut straight into the rock: about fourteen metres wide, eighty long and forty high",
    "in the far end wall, on the centre line, a slot runs the full height of the hall, three metres wide",
    "the lowest sixth of the slot is closed by a door: one slab of dark bronze, shut",
    "above the door the slot is open to the sky: cold cloud and the far line of a snow ridge can just be seen through it",
    "a path worn pale in the floor runs from the door down the centre of the hall",
    "on each side of the path a row of five tall fins of smoked glass stands upright from the floor, edge-on to the path; each fin is five metres tall, one metre wide and a hand thick",
    "at the inner end of the hall, to one side of the path, stands one block table of grey stone; on it a folded square of blue wool with a plain crown resting on it",
    "a heavy plain chair stands behind the table, pushed back, empty, its back to a bare wall of plain stone",
    "one more fin of smoked glass stands alone beside the chair, within arm's reach of it; it holds a dim reflection of the blade of light and of the chair",
    "the floor is otherwise bare: a person walks the path from the door between the glass fins to the table, and a camera can stand anywhere beside it",
  ],
  other=[
    ("none; only the bounce of the blade off the pale path", "none; only the bounce of the blade off the pale path, and its dim reflection in the glass"),
    ("the two rows of smoked-glass fins, each set into a bronze shoe in the floor;", "the two rows of smoked-glass fins and the one beside the chair, each set into a bronze shoe in the floor;"),
  ],
  comp="""The camera stands at the inner end of the hall, beside the table and a few metres off the path, and looks down the hall toward the door at an angle, so that nothing is centred.

One fin of smoked glass is the nearest thing in the frame. It stands at the right edge, very close, dark, running out of the top and the bottom of the frame, and carries a dim, slightly displaced reflection of the blade of light. Just beyond it, in the right third, are the stone table with the crown on blue wool and the empty chair; the cold light catches the rim of the crown and one arm of the chair.

The slot and the door are far away, in the left third of the frame: a thin vertical blade of pale light rising from the small dark door and out of the top of the frame. From it the worn path and the light of the blade run across the floor toward the table as one long pale diagonal. The two rows of glass fins stand along the path in the distance, each a dark upright with one bright edge.

More than half of the frame is deep slate shadow: the side wall of the hall, plain and dark, fills the centre and the upper right.

This is not a square-on, centred view down the middle of the hall.""",
  real="The scale must read as real: the door is as tall as four men and is only a sixth of the height of the slot; the chair, close to the camera, is the size of a real chair, and the glass beside it is five metres tall; the wall joints and the far glass fins shrink with distance; cold haze softens the far end of the hall. It must not look like a miniature, a scale model or a render.",
)
W["ENV_kwind15.md"] = dict(
  choice_edits=[
    ("- **The rain stays on the lattice,**",
     "- **The view stays square and centred, because your bible asks for it** (\"Keep that axis\"), **but the camera "
     "comes in.** It stood twenty metres off with the desk small: square-on, centred and far, which is how a wide comes "
     "out looking like a toy. In the frame your bible points to, the camera is close. Now it stands four metres from "
     "the desk: the desk wide and near, the stool behind it, then nothing for twenty-five metres, then the lattice "
     "running out of the frame.\n"
     "- **A dark floor panel lies under the desk and the stool,** from that same frame: dry, matt iron on a wet floor.\n"
     + SEATED + "\n- **The rain stays on the lattice,**"),
  ],
  look=[
    "Is it beautiful: one green-lit desk and an empty stool, near, and far behind them a copper lattice that fills the frame and rises out of sight.",
    "What is in front of what: the wet floor and its green reflection, the dark panel, the desk, the stool, steam, the lattice. If the desk comes back small and far, like a stage seen from the stalls, it has failed and I will say so.",
    "One light: steady green from the glass. No amber, no white, no blue, no red points.",
    "The scale reads as real: the stool the size of a real stool, hundreds of lattice squares behind it, the rivets shrinking to points. Not a model.",
    "The stool is empty. No people, no text, nothing written on the glass.",
    "The stool dead centre on the dark floor panel, square to the camera, as his portraits are.",
  ],
  light=None, light_edits=[],
  geo=[
    "the room is the bottom of an upright cylinder about fifty metres across: the hollow core of the tower",
    "its wall, all the way round, is a lattice of copper bars with a round rivet at every crossing; it rises straight up out of sight",
    "the lattice is open to the weather: beyond it there is only night, rain and drifting steam",
    "the floor is a disc of dark iron plates, wet, with round drain gratings",
    "at the exact centre of the floor lies one rectangular panel of darker iron, matt and dry, about three metres by four",
    "on the panel stands one desk with one stool behind it, empty; both face the camera squarely",
    "set in the desk's top: one pane of receiver glass, blank and glowing; beside it four faders, three small needle meters, a brass key, a small amber lamp that is not lit, and a microphone on a short stalk with a round grille",
    "a narrow cot with a folded grey blanket stands at the foot of the lattice, far to the left",
    "a walkway of iron plates leads from the desk to a low hatch in the lattice at the right",
  ],
  other=[],
  comp="""The camera stands on the floor about four metres in front of the desk, on its centre line, and faces the desk and the stool squarely. The axis is kept: the stool is exactly centred in the frame.

The camera is close. The desk is wide in the lower middle of the frame, about a third of the frame's width, its top seen at a low angle: the pane of glass is a thin, bright green shape, the microphone stands up on its stalk at one side, the faders and the meters are dark. The empty stool stands behind the desk, centred, lit green from in front and below. The dark floor panel under them runs out of the bottom of the frame. On either side of it the wet floor carries a broken green reflection toward the camera.

Behind the stool there is nothing for twenty-five metres. Then the copper lattice fills the whole frame from edge to edge as a regular field of small squares and rivet points, dim green near the floor, and rises out of the top of the frame into black. Low steam drifts between the desk and the lattice.

The cot is only a dim shape at the far left.

This is not a view from far back: the desk is near and the wall is far.""",
  real="The scale must read as real: the desk and the stool, close to the camera, are the size of real furniture; each square of the lattice is an arm's length wide and there are hundreds of them; the rivets shrink to points with height; steam softens the far wall. It must not look like a miniature, a scale model or a render.",
)

for name, w in W.items():
    p = R / name; t = p.read_text(encoding="utf8")
    # header: the author's instruction, and the status
    first_para_end = t.index("\n\n", t.index('The author, 15 December'))
    t = t[:first_para_end] + "\n\n" + STUDY + t[first_para_end:]
    t = one(t, "Not made. Waits for the author's go.", STATUS)
    for a, b in w["choice_edits"]: t = one(t, a, b)
    t = between(t, "## What to look for when it comes back\n\n", "\n\n## The prompt", bullets(w["look"]))
    if w["light"]:
        i = t.index("THE LIGHT COMES FIRST."); j = t.index("\n", i); t = t[:i] + w["light"] + t[j:]
    for a, b in w["light_edits"]: t = one(t, a, b)
    t = between(t, "Include:\n\n", "\n\nThe geography must be easy", bullets(w["geo"]), after="# SPATIAL GEOGRAPHY")
    for a, b in w["other"]: t = one(t, a, b)
    t = between(t, "Create a useful master environment reference.\n\n", "\n\nPrefer:", w["comp"], after="# COMPOSITION")
    t = one(t, EYE_OLD, EYE_NEW)
    i = t.index("The scale must read as real:"); j = t.index("\n", i); t = t[:i] + w["real"] + t[j:]
    prompt = re.search(r"```text\n(.*?)\n```", t, re.S).group(1)
    t, n = re.subn(r"\*\*The prompt is long\*\* \([\d,]+ characters", f"**The prompt is long** ({len(prompt):,} characters", t)
    assert n == 1
    p.write_text(t, encoding="utf8")
    print(name, len(prompt), "chars")
