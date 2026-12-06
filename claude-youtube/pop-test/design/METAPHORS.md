# Brain Dose: the visual grammar

**The rule above all the others:** the narrator explains the idea, and the animation shows what it feels like. Never animate the words literally. Animate their meaning.

This came from the author's outside review of the round-3 sample (2026-12-06), and it matches how the sample was built. This page keeps the grammar the channel already uses, the metaphor ideas worth building next, and what each one costs in the kits.

## The rules already in use (round 3)

| Rule | What it means on screen | Built with |
|---|---|---|
| **Colour means "here"** | Attention leaving drains a person to outline in steps: the hand, the legs, then all but the mouth. | `POPP.figure({absent: 'hand' \| 'legs' \| 'allButMouth', absentFill})` |
| **The pop is coming back** | One squash-and-stretch drawing as the colour snaps back, with a burst of white lines and a lopsided deadpan hold after it. The brightest sound in the mix. | `pose: 'pop'`, `POPW.fx.burst` |
| **Stillness carries the joke** | The narrator's full-stop pauses are held still; the gag fills a silent window. Few, big moves. | timing from `tools/brain_time.py` |
| **Words label, they don't repeat** | On screen: a term card ("phubbing"), a source card (the study), a speech bubble. Never the narration as text. | `POPW.label`, `POPW.bubble` |
| **One set, reframed** | A whole sequence in one place, kept alive by reactions, props and a slow push or a cut to a closer two-shot, not a new set every few seconds. | `POPW.dining`, page camera |
| **Re-stage for vertical** | Shorts re-stage one or two characters close up. Never a centre crop of a wide shot. | `out/brain_short_*` |

## Metaphors to build next

These are proposed in the review, with the cost in today's kits.

| Inner experience | The picture | Cost in the kits |
|---|---|---|
| Emotional exhaustion | Colour drains from a person over a scene | **Built** (absence in steps; palette maps) |
| Loneliness | Thin threads join everyone's hands or heads, except one person's | **Page only:** lines between the anchors `POPP.figure` returns |
| Emotional suppression | A character keeps swallowing their own speech bubbles | **Small:** a swallow pose and a bubble that shrinks into the mouth |
| Procrastination | A doorway slides further away with every step | **Small:** a door prop and a camera push against the walk |
| Rumination | The room turns into a conveyor belt that brings the same moment round again | **Small:** a conveyor place. Stage it as a loop of objects passing a person who stays put, never one figure travelling across a scrolling horizon (banned in round 2). |
| Overthinking | A head unfolds into more heads, each talking | **Small to medium:** a `heads` option in POPP (copies of the head offset along an arc) |
| Social pressure | Characters reshape themselves to match the people around them | **Medium:** blend a figure's proportions toward another cast member's |
| Cognitive dissonance | One body tries to walk in two directions at once | **Medium:** split the rig at the waist, with two leg sets |
| Anxiety | A character's shadow grows far bigger than they are | **New part:** the look has no shadows yet. A solid black shadow shape would be the one place the style allows one. |
| Nostalgia | Objects turn into younger versions of themselves | **New props:** an old and a young version of each object |

The episode ideas in `CONCEPTS.md` each lean on one of these:
- *Your Brain Has Too Many Tabs Open*: outline copies doing each unfinished task;
- *You Got Home. Who Was Driving?*: the absence device flipped;
- *The Party Version of You*: a costume worked from inside;
- *Burnout Doesn't Look Tired. It Looks Faded.*: colour draining.

## Avoid

- Smooth, floaty, AI-looking motion. Keep everything on 2s, with smears and holds.
- Realistic anatomy, 3D shading or gradients.
- Busy backgrounds. The line art stays sparse, with lots of empty field.
- Constant camera movement. One slow push or a cut, then stillness.
- Generic explainer characters. Polite, symmetrical stock poses are corporate Memphis; every pose needs attitude.
- Literal illustration of the narration.
- Anything of the reference's characters, scenes, title or lettering (see the banned list in `DECISIONS.md` and the round-2 notes).
