CHANGES = [
 "Continued the interrupted 4 Dec build (house_exterior.py plus its _set, _mats, _far and _cars helpers) instead of starting over; rewrote house_exterior.py around the dials TIME, AMBER and CARS, with per-camera lens shift, far clip, moon and amber trims and a fixed seed of 0, so dial pairs register.",
 "Far view (house_exterior_far.py): three separate hill layers (crests about 10-24, 40-62 and 105-135 m high) and a valley floor replace the single hill ring; aerial haze is mixed into every material except the light-emitting ones by camera ray length (no volume, no Z pass, no parallax layers); the road_far camera sits low on a bench, 135 mm, house a third of the way in, hills topping out about a third down the frame.",
 "Vectorised the shrub builder (a numpy copy of one icosphere per shrub). This fixed a bug in my own helper that piled every shrub at the origin into tall columns, and cut the build from 221 s to 3-4 s.",
 "road_far foreground: sage thinned near the camera and the sightline to the house kept clear; a new juniper shape (egg mass, offset crown, side lobe); junipers within 560 m buried below the ground rather than removed, so the RNG stream and everything after it stay put; a bench fence of thin steel T-posts with two wooden posts and fine wire; tall dry grass in the first metres.",
 "Verges: a soft, patchy scatter (_scatter_soft) for the south and north verge grass, so the high has no ruled dark band; grass kept off the basement window; a dark grass tuft group under it.",
 "Set and materials: concrete stoop with broom finish, cracks and grime; door mat; darker, crusted ground; a finer dust film with drips on the basement glass; the amber is the 30 W glow in the basement plus a 9 W spill, the only amber in the stage; far houses got panes, sills and doors, and two of them were moved off the frame edge and off the house's line.",
 "Afternoon (09-01, 09-03): streetlamp and yard lights off, parked vehicle hidden, no amber, front door open 72 degrees, a soft 15 W daylight fill in the entry so the doorway reads as an empty hall, not a black hole; no people; CARS=0.",
 "road_far amber trim raised from x3 to x14 and road_far amber1 re-rendered: at x3 the basement window was a 5x2 px point at raw (73,49,24) against a wall of (45,49,55) and the grade desaturated it into the wall; at x14 it is raw (153,102,48), graded (100,82,61), a faint warm point. The amber0 frame is unaffected (the amber lights are hidden there), so the pair still registers.",
 "Deleted all previews (the finals replace them); batch script checks for more than 1 GB free before each render.",
]
WEAK = [
 "road_far amber1: the amber is a 5x2 px point at 1280x720; it reads on a careful look or a 2x crop, not at a glance. If 05-12 needs it to read on first viewing, a slow push-in or a crop in the edit will do more than more light.",
 "road_far: the house is one of a row of similar small far houses on the valley floor; without the amber point it does not single itself out as 'the' house, and the cut has to rely on the amber1 frame or the voice-over to say which one.",
 "road_far: the middle-distance sagebrush reads as scattered round pebbles, the junipers at the right are smooth egg shapes, and the out-of-focus T-posts at the right read as a bundle of sticks. It no longer looks like a toy, but it is not photographic.",
 "Siding is clean and even. In flat afternoon light (wide_afternoon, door_afternoon) the house reads slightly CG: no streaks under the sills, no paint wear, no dirt line at the foundation.",
 "high: very dark (moon trimmed to x0.5 on purpose); the lot reads, but most of the frame is near black and the house's moon shadow is a hard dark slab.",
 "window: what is behind the glass is soft and generic (a pipe highlight, a shelf edge); in amber0 the frame is a dark pane in a dark wall, which is intended but low in information.",
 "door night: the moon's diagonal shadow across the door and siding is strong and graphic; some may find it too designed.",
 "Far houses are simple boxes with panes; the propane tank beside the house (from the 4 Dec build) is a plain untextured capsule, readable in the afternoon wide.",
]
NOTCHK = [
 "No people in this stage, so there were no faces or hands to check.",
 "Looked at every graded final at 1280x720 by eye for legible text, logos or numbers and found none; no OCR was run.",
 "Registration checked by pixel diff (amber pairs) and edge cross-correlation (door and wide, night vs afternoon) only; frames were not checked cut together in the animatic or against neighbouring stages' grade.",
 "CARS=1 was not rendered or looked at (the shot plan forbids patrol cars at the house). The afternoon variants of approach, window, high and road_far build but were not rendered.",
 "Not compared against real eastern Oregon reference photos in this run; worked from the brief and DECISIONS.md.",
 "house_exterior_cars.py was not changed and only checked through the frames it appears in (the dark parked vehicle at night).",
 "No moving-camera or temporal checks; stills only.",
]
HELP = [
 "shoot.py: a comma list of cameras writes <out>_<cam>.png, so variant names (amber0/amber1, night/afternoon) need a rename step outside shoot.py; a --suffix or name template would remove it.",
 "The machine-wide render lock is a plain flock, not a queue: with about eight stages waiting, a 30-second road_far render was stopped after 90 minutes without getting the lock, and its second try waited 4173 s. A FIFO queue or a printed queue position would help.",
 "shoot.py's grade (hue s=0.55 plus curves) flattens small warm points: a far amber light needs a far brighter source than looks right in the raw to survive it.",
 "Disk: other agents' files took / down to 13 MB during this run (it later recovered to 11-12 GB); there is no per-agent quota or clean-up.",
]
