# Set builders' brief, V2 (22 December 2026)

Read `scenes/AGENT_BRIEF.md` first: its hard rules, conventions and lessons still hold. This page wins where they differ.
The film is now the author's V2 script (`design/script/v2/`, about 5 minutes, four chapters). The plan is
`design/SHOTPLAN_V2.md`: read your stage's rows under "Stage requests" and every shot that uses your cameras. The old plan,
`people.py` and the old chapter numbers are history.

## People: `scenes/cast_link.py`, never `people.py`

The new cast (real draped clothes, strand hair) are finished `.blend` files outside Git. `cast_link.place(cid, pose, loc,
turn_deg)` brings one in, in the stone look, and returns the furniture they were draped against. Never re-pose, scale or
re-dress them; build your furniture to `who.furniture`'s sizes (or raise the person and their furniture together on nothing:
keep feet on z = 0). Never write their geometry, measurements or a `.blend` into the repository. The teen: call
`cast_link.check_teen` for every camera that sees her, and enlarge her head in every final to confirm that no facial feature
shows.

## Bright enough for a phone

The author watches on a phone, and most of the first sets were far too dark. Measure every graded final (8-bit luma):
**mean 30 to 50, 90th percentile at least 60, 99th percentile 110 to 190.** A night frame reaches that with brighter
practicals, moonlight that models forms, wet or pale surfaces that catch light and a sky lighter than the roofline, not with
flat fill. The subject must read at 480 px wide. Nothing important may sit below luma 12.

## Amber must survive the grade

The grade cuts saturation to 55 %, which turned the old amber into beige. Use a deeper amber in the raw frame so that the
graded signal reads clearly as amber (graded roughly R 190-235, G 120-165, B 40-90). Everything that is not the signal stays
cold.

## What the critics said about the first sets, again and again

- Flat, clean, untextured CG: ground without aggregate or edges, wood without grain, roofs as plain planes. Surfaces near the
  camera need real detail at two scales, wear and roughness variation.
- Toy wides: square-on, far back, centred, objects 40 to 80 px. Get low and close, put something in the foreground, let the
  subject fill the frame.
- No idea in the light. One motivated source that shapes the frame, with falloff.
- Bodies and props floating: contact shadows under everything.

## Budget and hand-over

- Render only through `scenes/shoot.py` (it queues on a lock). Previews `--res 960x540 --spp 24`; at most 20 renders a stage,
  finals included, several cameras in a batch. Finals `--res 1920x1080 --spp 96`, named exactly as the plan's `plates` names
  them (`final_<cam>[_<state>].png` in `out/stages/<stage>/`); render a camera that frames a screen with its corners file.
- Paired states (car 0/1, phone on/off) share camera, lens and seed and must register to the pixel.
- Commands over ten minutes go in the background. Never write a machine-wide `pkill`; stop only what you started. If the free
  disk falls under 3 GB, stop and say so. Keep finals and at most two previews; delete the rest of your own previews.
- Do not commit, push or edit another stage, `shoot.py`, `cast_link.py`, `noir-kit/` or the plan.
- Look at every final at full size before you hand over, as a stranger would, and fix what you see. Then report, short: each
  final's path, its three luma numbers, what is weak, and what you did not check.
