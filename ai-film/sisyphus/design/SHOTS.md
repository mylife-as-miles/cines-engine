# SISYPHUS: the shot and take plan

## Two beats on HappyWan (the plan since 12 December)

The author: "We will use HappyWan and 2 beat if 45s each." HappyWan (Alibaba, released 8 December 2026) makes up to 45 s in one pass and cuts between shots inside it, keeping people, props and place the same across the cuts. So the film is two generations of 45 s, each holding its shots as hard cuts, and the 2 s title made here. The split is at the cut from 06 to 07, inside the drawn section: each beat holds one return of the medium (beat 1: live into ink; beat 2: ink back into live).

The author's times are kept, with one change: 06 runs a second longer and 07 a second shorter, so the beats split at 0:43 and beat 2 fills its 45 s exactly.

| Beat | Film time | Generate | Shots | Package |
| --- | --- | --- | --- | --- |
| 1 · The climb | 0:00–0:43 | 45 s (the last 2 s are the drawn push held, a handle) | 01–06 | `prompts/B1_the-climb.md` |
| 2 · The fall and the return | 0:43–1:28 | 45 s | 07–13 | `prompts/B2_the-fall-and-return.md` |
| Title | 1:28–1:30 | made here | 14 | `tools/make_title.py` |

| Shot | Film | Beat time | Medium | Framing, lens, movement (the author's table) | The action |
| --- | --- | --- | --- | --- | --- |
| 01 | 0:00–0:05 | B1 0–5 | clay → live | Centred object, 50 mm, locked | The clay ball as given; in place it becomes real weathered rust stone |
| 02 | 0:05–0:12 | B1 5–12 | live | Low-angle medium, 35 mm, slow dolly backwards | Two hands land on the stone; the pull-back shows its size and him leaning into it |
| 03 | 0:12–0:20 | B1 12–20 | live | Full-body profile, 35 mm, slow lateral tracking | The ascent on the diagonal, left to right; he low in frame, the stone above |
| 04 | 0:20–0:27 | B1 20–27 | live | Ground-level close-up, 85 mm, restrained handheld | The foot searches, slips, plants in the worn groove, trembles, drives |
| 05 | 0:27–0:33 | B1 27–33 | live | Extreme facial close-up, 100 mm macro, slow push-in | Face to the stone, sweat, the jaw, the eye fixed uphill; the breath catches |
| 06 | 0:33–0:43 | B1 33–43 (+2 s held) | ink | Matched perspective, then fixed profile | Hard match cut to the same eye in black brush ink; it opens out to the drawn push |
| 07 | 0:43–0:50 | B2 0–7 | ink | Distorted animated wide | The white stone swells to two-thirds of the frame; he shrinks beneath it |
| 08 | 0:50–0:57 | B2 7–14 | ink → abstract | Fixed profile framing | White mass, black arc, diagonal, figure; anatomy breaks; the stone tips back and falls left onto the slope |
| 09 | 0:57–1:03 | B2 14–20 | live | Impact match cut, 35 mm, static | The real stone hits the slope at the same place, rolls away left; dust |
| 10 | 1:03–1:09 | B2 20–26 | live | Static medium, 50 mm | Hands held where the stone was; they drop; he looks down the path; the breath settles |
| 11 | 1:09–1:17 | B2 26–34 | live | Extreme wide, 24 mm, locked | He walks down right to left, under a tenth of the frame's height; stops; his palm; on |
| 12 | 1:17–1:23 | B2 34–40 | live | Rear medium-wide, 35 mm, static | From behind him: the stone at the foot of the slope, the track up to the ridge; he sets his feet in the grooves |
| 13 | 1:23–1:28 | B2 40–45 | live | The opening composition, 50 mm, locked | The stone where 01 had it; his hands at 02's placement; a breath; pressure; cut before it moves |
| 14 | 1:28–1:30 | here | title | Black | `SISYPHUS` |

**Joins.** The cut between the beats (06 → 07) is a straight cut between two drawn shots; beat 2 takes beat 1's last frame as its first reference so the drawing carries on. Both beats are forced to pure black and white in the ink shots by the free ink pass, which also evens their line weight. The opening frame: if HappyWan's first frame is not exactly the clay image, the film opens on the clay image itself and cuts to the take on a matching frame (free).

**What has not been tried** (anything a model has not yet done on a film is tried short first): a change of medium inside one HappyWan generation. `prompts/TX_media-switch.md` is a 12 s test at 480p of both changes (live eye → ink, ink fall → live impact) to run before the two 45 s beats.

## The per-shot plan (the fallback)

If a beat fails in one place, that shot is made again alone from its own package (`prompts/V01`–`V13`), and cut into the beat. The rest of this file is that per-shot plan, as written before the change to HappyWan.


Each shot is one Weave video node (`V##`), apart from 14, the title, which is made here. The still nodes (`R##` references, `K##` endpoint frames) are in `WEAVE_WORKFLOW.md`. The film is 16:9, 24 fps, and 90 s: 88 s of picture and a 2 s title.

"Generate" is the length to ask the node for. It is longer than the screen time, because generated clips start and end slow and the cut needs handles. If the model only offers fixed lengths (Veo 3.1: 4, 6 or 8 s), take the nearest length at or above the screen time.

| Shot | Film time | Screen | Generate | Medium | Node | Opens on | References (@Image order) | Composition | The one action, with its end | Sound | Out |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 0:00–0:05 | 5 s | 5 s | clay → live | V01 | the clay image as given (start frame); K01 as the end frame | start: clay; end: K01 | Centre | The untouched clay holds about 1.5 s; its skin hardens into weathered rust stone and the pale ground into dusty ash-grey rock; the sphere never moves | near silence; distant wind fades in; a faint rumble | cut |
| 02 | 0:05–0:12 | 7 s | 8 s | live | V02 | (references) | R03 Sisyphus, R05 slope, R01 boulder | Insert, then Negative Space | Cut 1: two weathered hands enter from frame left and settle flat on the stone. Cut 2 (low angle): he is behind it, feet braced; shoulders lean in; nothing moves; he exhales and pushes again | palm on stone; one controlled inhale; grit under a bare foot | cut |
| 03 | 0:12–0:20 | 8 s | 10 s | live | V03 | R04 (start frame: the profile push) | R04, R03, R05, R01 | The Diagonal, Negative Space; a whole figure a third of the frame's height, the stone upper right | He drives the stone uphill, left to right; it moves less than a fifth of its width; he pauses without letting go, his weight still on it | low rolling friction; breath and scrape set a rhythm | cut |
| 04 | 0:20–0:27 | 7 s | 8 s | live | V04 | (references) | R03, R05, R01 | Ground level, Rule of Thirds | His right foot searches, pebbles shift, the heel slides back, plants again in the worn groove, trembles, drives forward | a sharp slip of gravel; a heavy exhale | cut |
| 05 | 0:27–0:33 | 6 s | 8 s | live | V05 | (references) | R03, R01, R05 | Close shot off centre; ends on the eye at the left-third power point | Face pressed to the stone, sweat crossing the temple, jaw tightening; a slow push in until the eye and iris dominate; the breath catches at the top | breathing in the foreground; no music | **T1**: its last frame makes K06 |
| 06 | 0:33–0:42 | 9 s | 10 s | 2D ink | V06 | K06 (start frame: the drawn eye) | K06, R06 ink sheet | Match on the eye, then the push drawn | The drawn eye on the same pixel; the drawing draws back to show him pushing: back compressing, elbows straightening, stroke thickening where his weight goes; foot digs in; the stone turns uphill | the caught breath completes across the cut; the scrape keeps its rhythm, drier | cut |
| 07 | 0:42–0:50 | 8 s | 10 s | 2D ink | V07 | V06's last drawing (start frame) | V06 last, R06 | Subjective scale | The slope becomes one rising stroke; the stone swells until its white nearly fills the frame; his torso contracts, stretches and bends; heavy strokes alternate with thin trembling ones as he strains, slips, pushes again; the ridge stays just out of reach | faster, ragged breath; the stone's rumble close | **T2** |
| 08 | 0:50–0:59 | 9 s | 10 s | abstract ink (ending in the fall) | V08 | V07's last drawing (start frame) | V07 last, R06 | The Arc | Detail goes: a white mass in a black arc, one rising line, a man of a few strokes whose silhouette collapses and reforms with each effort; he reaches toward the lip; the stone hesitates, tips back, his grip opens, the arc rolls left and meets the slope on the last frame | stark breath and friction with silences between; the first impact begins on the cut | **T3**: its last frame makes K09 |
| 09 | 0:59–1:03 | 4 s | 5 s | live | V09 | K09 (start frame: the real stone at the moment of impact) | K09 (R01, R05 if the node takes both) | The Diagonal, reversed | The stone strikes the slope moving left and down, bounces once and rolls out of frame left; dust drifts and settles; his figure is left above and right, bent | one heavy impact (carried over the cut); the rumble recedes into the valley; his breath stops for a beat | cut |
| 10 | 1:03–1:09 | 6 s | 8 s | live | V10 | (references) | R03, R05 | Negative Space, figure right of centre | Still bent forward, hands held where the stone was; slowly they drop; he looks down the worn path; his chest rises, falls and settles | the last distant echo fades; wind; a small breath; quiet | cut |
| 11 | 1:09–1:17 | 8 s | 10 s | live | V11 | K11 (start frame: the walk-back wide) | K11, R03, R05 | Negative Space, small figure; horizon at two-thirds | Static wide: he walks down right to left, small against the mountain; stops; looks at his worn palm; closes his fingers, opens them; walks on | unhurried footsteps; one long exhale; room for silence | cut |
| 12 | 1:17–1:23 | 6 s | 8 s | live | V12 | (references) | R03, R05, R01 | Leading lines | The stone rests where the ascent began; he arrives from the right without hurry and plants his feet in the familiar grooves at its left (downhill) side, in full view | the last two footsteps; fabric; wind holds | cut |
| 13 | 1:23–1:28 | 5 s | 6 s | live | V13 | K13 (start frame: the opening frame as stone, he set at its left) | K13 (R03, R01 if the node takes both) | Centre, matched to 01 | From his still stance his hands rise and settle where they did in 02; he breathes in; pressure builds; we cut before the stone moves | the opening breath motif repeated; cut on the pressure | cut to black |
| 14 | 1:28–1:30 | 2 s | — | title | made here | — | — | Title | `SISYPHUS`, centred, off-white on black | a short tail of wind, then silence | end |

**Continuity line, every live take.**
- One overcast midday, brighter at upper screen-left, soft shadows down and to the right (`BIBLE.md` §2).
- One ash-grey mountain, slope rising left to right at about 25°.
- He faces right going up and shows his right side. He faces left coming down and shows his left side, with the knot at his left hip toward the camera.
- The same rust boulder, about 2 m across.
- The same knee-length charcoal-brown wrap.
- Bare feet.

**Continuity line, every ink take.**
- Black ink on white paper only.
- The stone is a white mass inside a weighted black ring.
- The slope is one rising stroke, lower left to upper right.
- Brow, nose, beard and hip knot are kept while detail remains.
- The palms stay on the stone; the force runs up and to the right.

**Total to generate:** 13 video nodes, 106 s at the lengths above, plus 6 reference stills and 5 endpoint stills. Re-rolls are the author's call per node, within the bible's credit envelope (`WEAVE_WORKFLOW.md`).
