#!/usr/bin/env python3
"""Build the six generation prompts of the fourth plan (12 December, 22:00 UTC).

The author asked for B1-1, B1-2, B1-3 and B2-2 to be generated on their own,
three of them with a video reference for camera and motion. This script writes
the four new single-shot prompts, and derives the two long takes from the two
beat prompts as they stood (prompts/archive/), dropping the shots that are now
made separately, renumbering the rest and moving their times.

    python3 tools/build_shot_prompts.py [dir]      # writes prompts/G*.md (and bare .txt copies in dir)

Every prompt keeps the author's style block word for word and every section of
the AUTEUR VIDEO PROMPT template, in order.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT / "prompts" / "archive"
OUT = ROOT / "prompts"

STYLE = ("Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film "
         "aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human "
         "silhouettes, ancient brutalist architecture, monumental environmental scale, extreme "
         "human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual "
         "staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft "
         "highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, "
         "authentic skin pores and imperfections, subtle photochemical film grain, physically grounded "
         "materials, architectural symmetry, intentional negative space, restrained cinematic color grading, "
         "timeless atmosphere, sophisticated high-fashion editorial direction.\n\n"
         "Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic "
         "fantasy aesthetics, artificial glow and conventional vintage overlays.")

AETHELGARD = ("THE ARMY OF AETHELGARD: the seamless black stone-like shell over a straight earth-brown robe, "
              "as {img}.")
HELMET = ("{img} shows two bare-headed officers. Every soldier of the line wears their armour and robe with a "
          "smooth, faceless black helmet shaped like the head of an ancient statue, with no crest, brim or "
          "visor, and carries a long, seamless rifle of black metal with a blade beneath the muzzle.")
SOLFORIZ = ("THE ARMY OF SOLFORIZ exactly as {img}: hoods, pale ceramic masks with one slit, sandstone robes, "
            "a long deep-green stole on every man; spears, curved blades, cloth-wrapped rifles, flame lances; "
            "long narrow deep-green banners on tall poles.")
GUNS = ("THE HEAVY GUNS: long, plain, seamless black barrels on low carriages with solid disc wheels.")
CROWD = ("Crowds are separate men with real weight, never a liquid or a texture; no men merging or appearing.")
FIRE = ("The arcs are heavy molten glass on slow ballistic curves, with no smoke trail, bursting into falling "
        "sparks: never beams or rockets. Gunfire is muzzle flash and white smoke at the gun; nothing glows in "
        "flight. Explosions differ in size and timing; smoke rises in columns and low uneven banks, never "
        "round puffs.")
VIDEO_RULE = ("Take nothing else from it: not its figures, their kit or weapons, its machines, its ground, "
              "weather, light, colour or grade, and no text or mark in it.")


def prompt(title, refs, mode, intent, ident, wardrobe, location, props, colour, influences, camera, voice,
           audio, anchor, shots, arc, theme, physics, audio_locks, pos, neg, priority, final):
    lines = lambda xs: "\n".join(f"- {x}" for x in xs)
    order = "\n".join(f"{i}. {x}" for i, x in enumerate(priority, 1))
    return f"""# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — {title}

References: {refs}

{mode}

---

## SCENE INTENT

{intent}

---

## GLOBAL LOCKS

**Character identity** — {ident}
**Wardrobe override** — {wardrobe}

**Location / environment continuity** — {location}

**Props and temporal state** — {props}

---

## MOVIE COLOR

{colour}

{STYLE}

**Influences, each with its purpose** — {influences} Grammar, never imitation.

**Camera package** — large-format 65 mm film look · 2.35:1 · 24 fps, 180-degree shutter · {camera}

---

## VOICE DNA (immutable)

{voice}

---

## AUDIO DESIGN

{audio}

---

## FIRST-FRAME ANCHOR

{anchor}

---

## SHOT-BY-SHOT BREAKDOWN

{shots}

---

## PERFORMANCE ARC

{arc}

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

{theme}

---

## PHYSICS LOCKS

{physics}

---

## AUDIO LOCKS

{audio_locks}

---

## CONTINUITY LOCKS

**[POSITIVE]**
{lines(pos)}

**[NEGATIVE]**
{lines(neg)}

---

## GENERATION PRIORITY ORDER

{order}

---

## FINAL STATE

{final}"""


def shot(n, name, time, cam, block, act, sfx, out, dialogue="none"):
    return (f"### SHOT {n} — {name}\n**[TIME]** {time}\n**[CAM]** {cam}\n**[BLOCK]** {block}\n"
            f"**[ACT]** {act}\n**[DIALOGUE] / V.O.** {dialogue}\n**[SFX]** {sfx}\n**[STATE OUT]** {out}")


NIGHT = ("A cold, desaturated, low-key night{fire}: charcoal #101A20 in armour and deepest shadows; steel grey "
         "#35464D on moonlit dust; smoke blue #526B7D in haze and smoke; {accents} Fire is the brightest thing "
         "in frame, never saturated; it lights the smoke and men near it.")

G1 = prompt(
    title="B1-1 · CAEL ALONE",
    refs="build and costume only: @Image 1 — CAEL · armour and robes only: @Image 2 — THE MEN OF AETHELGARD",
    mode="Reference-to-video · 5 s · one shot, no cut · 2.35:1",
    intent=("The last night of a long war, before the last assault. King Cael of Aethelgard walks alone up a "
            "lane through his own army, thousands standing silent on either side of him. Seen from straight "
            "above he is one small figure drawing one red line through a black field of men: power as ritual."),
    ident=("CAEL as @Image 1 in build and costume: a king of about forty-five, tall and heavy, short greying "
           "hair; a long black robe under one seamless shell like carved black basalt; a blood-red mantle whose "
           "train lies many metres behind him; bare-headed, no crown. " + AETHELGARD.format(img="@Image 2")),
    wardrobe=HELMET.format(img="@Image 2"),
    location=("The pictures are guides, never frames: they give build and costume only, never their poses, "
              "framing, backgrounds or light. THE PLAIN: a vast flat of pale dust at night. THE ARMY: two great "
              "square blocks of soldiers in perfect ranks, thousands of men, with one straight lane of open "
              "dust between them and small torches on poles along its edges."),
    props=("Night. The assault has not begun: no fire but the torches, no smoke, no fighting. Aethelgard's "
           "banners are bound in black on their poles: the only red is Cael's mantle and train."),
    colour=NIGHT.format(fire="", accents=("ember orange #F4B477 only in the small torch flames; blood red "
                                          "#791E17 only in Cael's mantle and train. No green in this shot.")),
    influences="formations as mathematical patterns; a lone figure in a red train between ranks: power as ritual.",
    camera=("one composed aerial frame with a very slow drift; no shake. Cold moonlight from a thin crescent "
            "moon; the men's shadows short and soft on the dust."),
    voice="No one speaks.",
    audio=("Effects only: the silence of thousands; wind over the plain; slow steps on dust; heavy cloth "
           "dragging; torch flames in the wind."),
    anchor=("From directly above, at night: a straight lane of pale dust runs up the centre of the frame "
            "between two black blocks of soldiers in perfect ranks, small torches along its edges. One small "
            "figure in black walks up it, a long blood-red train straight behind him."),
    shots=shot(1, "CAEL ALONE", "0.0–5.0 s",
               "God's-eye view, straight down from very high, 50 mm; a very slow drift up the lane at his pace. "
               "Symmetric.",
               "The lane vertical through the centre; a black block of ranks on each side, the helmets a fine "
               "woven texture; Cael small at the centre, his train a straight red line several times his length.",
               "He walks slowly up the frame, alone, upright. No soldier moves. Torch flames lean in the wind.",
               "Wind; slow steps on dust; cloth dragging.",
               "Cael near the head of the lane, still walking."),
    arc="CAEL: a slow, even walk, alone, upright; he looks neither left nor right. THE ARMY: perfectly still.",
    theme="The top view is an emperor's power. The red line is him.",
    physics=("The ranks are thousands of separate men with real weight, each casting a shadow, never a "
             "texture or a pattern painted on the ground; no man moves, merges or appears. The train is heavy "
             "cloth dragging straight behind him on the dust. Torch flames lean with the wind."),
    audio_locks="No speech, no words, no music, no choir.",
    pos=["Night; one unbroken shot, straight down, the lane straight and centred.",
         "Red only in Cael's mantle and train."],
    neg=["No copy of any picture's pose, framing, background or light.",
         "No daylight, no fighting, no fire but the torches, no smoke, no ships, no red banners, no green.",
         "No crested, brimmed or visored helmets, no rivets, no steampunk.",
         "No camera shake, no cut, no slow motion, no text or logos, no speech, no music.",
         "No morphing, no second Cael."],
    priority=["One unbroken god's-eye shot, straight down, symmetric.",
              "Scale: thousands of men, one small figure.",
              "The straight red train.",
              "The stillness of the ranks.",
              "Colour: cold night; red only on Cael.",
              "Sound: effects only."],
    final="Dread held perfectly still: an army of thousands silent around one man walking.")

G2 = prompt(
    title="B1-2 · THE WAR FROM ABOVE",
    refs=("camera and motion only: @Video 1 — TWO ARMIES CLOSING ACROSS A LANE · armour and robes only: "
          "@Image 1 — THE MEN OF AETHELGARD · costume and weapons only: @Image 2 — THE SOLDIERS OF SOLFORIZ"),
    mode="Reference-to-video · 6 s · one shot, no cut · 2.35:1",
    intent=("The last assault, witnessed from above. Two armies of thousands run at each other across a lane "
            "of open ground and collide under bombardment; in six seconds the order of both is gone."),
    ident=AETHELGARD.format(img="@Image 1") + " " + SOLFORIZ.format(img="@Image 2"),
    wardrobe=HELMET.format(img="@Image 1"),
    location=("@Video 1 gives the camera and the motion only: the height and angle of the view, the camera's "
              "path and speed, the lane of open ground on the diagonal between two masses of men, and the way "
              "the two masses surge toward each other and close it. " + VIDEO_RULE + " @Video 1 runs 3 s and "
              "this shot runs 6 s: the camera carries on along the same path at the same speed, and the "
              "fronts, which only close in the video, meet and break here. The pictures give armour, robes "
              "and weapons only: never their poses, framing, backgrounds or light. THE PLAIN: a vast flat of "
              "pale dust at night. On the left of the lane, Aethelgard: black blocks in ranks. On the right, "
              "Solforiz: a looser tide under green banners. Behind Aethelgard's blocks, at the lower-left "
              "corner, " + GUNS),
    props=("Night. Both armies carry small torches. Aethelgard's banners stay bound in black: no red anywhere "
           "in this shot."),
    colour=NIGHT.format(fire=" with warm fire",
                        accents=("Solforiz's muted sacred green, #29483F in the dark and #2A7A50 in firelight, "
                                 "only on their stoles and banners; ember orange #F4B477 in fire alone: "
                                 "torches, the arcs, muzzle flashes in white smoke, bursts, embers. No red in "
                                 "this shot.")),
    influences="formations as mathematical patterns, then order destroyed by bombardment.",
    camera=("the camera of @Video 1, composed and steady while the world breaks; no shake. Cold moonlight "
            "from a thin crescent moon; haze thickens with distance."),
    voice="No one speaks.",
    audio=("Effects only: the roar of two armies running; a volley; the heavy guns; the hiss of the arcs and "
           "their bursts; the crash of the fronts meeting, like surf."),
    anchor=("From high above at night, at the angle of @Video 1: a lane of pale open dust on the diagonal "
            "between two dark masses of thousands of men, torches glinting in both, both already moving "
            "toward it."),
    shots=shot(1, "THE WAR FROM ABOVE", "0.0–6.0 s",
               "The camera of @Video 1: a high oblique aerial looking steeply down, drifting slowly forward "
               "and down along the lane; carried on at the same speed to the end of the shot.",
               "The lane on the diagonal through the frame; Aethelgard's black blocks on its left, Solforiz's "
               "tide under green banners on its right; smoke drifting low.",
               "0.0–3.0 s: as in @Video 1, both armies surge into the lane from both sides at a run; a volley "
               "ripples along the black front in flash and white smoke; arcs of molten glass climb from the "
               "green side. 3.0–4.0 s: the fronts meet along the whole lane at once; the front ranks buckle "
               "and a wave runs down the line. 4.0–6.0 s: the arcs fall and burst among the ranks, some small, "
               "one very large, at uneven moments; the heavy guns' shells burst deep in the green tide; men "
               "are thrown down; the blocks break into irregular knots; smoke spreads unevenly.",
               "The roar; the volley; the guns; the arcs' hiss and burst; the crash.",
               "One broken line under smoke; the order gone."),
    arc="Two disciplined bodies of men become one chaos: the run → the impact → the breaking.",
    theme="The top view is an emperor's power: men as a pattern, and the pattern destroyed.",
    physics=CROWD + " " + FIRE,
    audio_locks="No speech, no words, no music, no choir.",
    pos=["Night; fire the only warm light.",
         "One unbroken shot; the camera of @Video 1 throughout.",
         "Green only on Solforiz; no red."],
    neg=["Nothing of @Video 1's picture: only its camera and motion.",
         "No copy of any picture's pose, framing, background or light.",
         "No daylight, no ships, no red, no violet, no lasers, no tracer streaks.",
         "No knights, no horses, no crested, brimmed or visored helmets, no rivets, no steampunk.",
         "No camera shake, no cut, no slow motion, no text or logos, no speech, no music.",
         "No morphing."],
    priority=["The camera and the surge of @Video 1, carried on to six seconds.",
              "Two armies that truly meet: the impact and the breaking.",
              "Explosions and arcs, uneven in size and timing; uneven smoke.",
              "Crowds as separate men; each army's costume.",
              "Colour: cold night, ember fire; green only on Solforiz.",
              "Sound: effects only."],
    final="Awe and horror at once: from this height the dying looks like a pattern coming apart.")

G3 = prompt(
    title="B1-3 · INTO THE WAR",
    refs=("camera and motion only: @Video 1 — RUNNING INTO FIRE · armour and robes only: @Image 1 — THE MEN "
          "OF AETHELGARD"),
    mode="Reference-to-video · 5 s · the camera and the cuts of @Video 1 · 2.35:1",
    intent=("From witnessing the war to being inside it. We are on the ground behind Aethelgard's soldiers as "
            "they run into the bombardment: smoke lit from inside, fire crossing overhead, then a heavy gun "
            "struck and bursting, and men running on in silhouette against the fire. This is what an "
            "emperor's order costs his people."),
    ident=AETHELGARD.format(img="@Image 1"),
    wardrobe=HELMET.format(img="@Image 1"),
    location=("@Video 1 gives the camera and the motion only: where the camera stands and how it moves, its "
              "swing upward and its cut to the wide, at the same times; how the men run; where the fire "
              "crosses the sky; when and where the great burst comes; how the smoke closes. " + VIDEO_RULE +
              " The picture gives armour and robes only: never its pose, framing, background or light. "
              "THE PLAIN: a vast flat of pale dust at night under drifting smoke. " + GUNS),
    props="Night. Aethelgard's banners stay bound in black: no red anywhere in this shot.",
    colour=NIGHT.format(fire=" with warm fire",
                        accents=("ember orange #F4B477 in fire alone: the arcs, the bursts, embers, and the "
                                 "smoke they light from inside. No red and no green in this shot.")),
    influences="ground-level war with depth: silhouettes close to the lens, smoke lit from inside, fire beyond.",
    camera=("the camera of @Video 1: low and close behind running men, a swing up into the lit smoke, then a "
            "low wide that travels with the runners. Cold moonlight lost in smoke; haze thickens with distance."),
    voice="No one speaks.",
    audio=("Effects only: boots on dust and hard breath, close; the arcs' hiss overhead; one great burst "
           "arriving a moment late, then a smaller one; the roar of the battle under everything."),
    anchor=("Night, at ground level: close behind three of Aethelgard's soldiers running away from us, dark "
            "against bright smoke; more men running ahead of them."),
    shots=shot(1, "INTO THE WAR", "0.0–5.0 s",
               "The camera of @Video 1 throughout: low and close behind the runners; a swing up into the "
               "smoke; a cut to a low wide across the dust that travels with the running line.",
               "First the backs of three soldiers close to the lens, others ahead of them in the smoke. Then "
               "the smoke overhead. Then the wide: open dust, a row of the heavy guns far off, a line of "
               "soldiers running across the frame.",
               "0.0–0.7 s: the three run from us into the smoke, rifles in hand. 0.7–1.7 s: the camera swings "
               "up: arcs of molten glass cross the smoke overhead, near and far, lighting it from inside. "
               "1.7–3.5 s: the wide: far across the dust an arc falls on one of the heavy guns and it bursts "
               "in a great fireball; the line of soldiers runs on in silhouette against the fire. 3.5–5.0 s: "
               "the fire sinks into rolling smoke; a second, smaller burst among the runners throws men down; "
               "smoke closes over them.",
               "Boots; breath; the arcs' hiss; the great burst, a moment late; the smaller burst.",
               "Smoke closing over the runners."),
    arc="THE SOLDIERS: a hard, tired run that does not stop, even when the men beside them fall.",
    theme="The ground is his people's suffering: the same war as the pattern seen from above, at the height of one man.",
    physics=CROWD + " " + FIRE + " Men run with weight, heavy in armour; the thrown fall and stay down.",
    audio_locks="No speech, no words, no music, no choir.",
    pos=["Night; fire the only warm light.",
         "The camera, the swing and the cut of @Video 1, at its times.",
         "Every soldier in Aethelgard's faceless helmet and black shell."],
    neg=["Nothing of @Video 1's picture: only its camera and motion: no modern soldiers, packs or kit, no "
         "aircraft, no ships.",
         "No copy of the picture's pose, framing, background or light.",
         "No daylight, no red, no green, no violet, no lasers, no tracer streaks.",
         "No crested, brimmed or visored helmets, no wooden rifles, no rivets, no steampunk.",
         "No slow motion, no text or logos, no speech, no music.",
         "No morphing, no extra limbs."],
    priority=["The camera and motion of @Video 1.",
              "Depth: silhouettes close to the lens, lit smoke, fire beyond.",
              "The great burst and the men running against it; uneven fire and smoke.",
              "Aethelgard's armour and helmets.",
              "Colour: cold night, ember fire.",
              "Sound: effects only."],
    final="Fear in the body: breath, boots and fire, and nobody stopping.")

DAWN = ("Dawn after fire: a muted blue-grey sky #829498; sandstone #B6A58A in stone and dust; obsidian black "
        "#171713 in the ships' undersides and in space; earth brown #68513D in the land; Solforiz's muted "
        "sacred green #2A7A50 only on the torn banners of the ruin. No red in these shots. From orbit the "
        "world's edge is a thin line of pale blue-grey light; space is black, with few stars.")

G5 = prompt(
    title="B2-2 · THE RUINED KINGDOM, THEN THE WORLD",
    refs=("camera and motion only: @Video 1 — A PUSH TOWARD A VAST SHAPE, THEN A WORLD FROM ORBIT · geometry "
          "only: @Image 1 — THE CITY BEFORE IT FELL · design only: @Image 2 — A SHIP OF THE FLEET"),
    mode="Reference-to-video · 10 s · 2 shots, one hard cut at 4.0 s · 2.35:1",
    intent=("Dawn after the fall of the Crown. First, what the war has left: the ruined kingdom, still "
            "smoking. Then the whole world seen from above it, and what is arriving: a fleet beyond counting, "
            "coming out of the dark and down toward the surface. The victory is one morning old and already "
            "small."),
    ident=("No person is seen close. THE FLEET: every ship as @Image 2 in design: a colossal hull like a "
           "stepped temple turned upside down, dark weathered stone, ringed by three hoops of polished silver, "
           "a round clear lens in its keel; among them, fewer, long silver hulls ringed with hoops."),
    wardrobe=("None. The few soldiers in shot 1 are small dark figures seen from behind, in smooth, faceless "
              "black helmets shaped like the heads of ancient statues."),
    location=("@Video 1 gives the camera and the motion only: in its first part, a slow push forward past dark "
              "shapes close to the lens toward one vast shape beyond; in its second, a slow drift high above a "
              "world's lit edge while a craft falls toward the surface. Take nothing else from it: not its "
              "trees, snow, mountain or buildings, its station or craft, its light, colour or grade, and no "
              "text or mark in it. @Video 1 runs 3 s and this sequence runs 10 s: each of its two moves is "
              "carried on, slower, for the time stated. @Image 1 gives the city's geometry only, as it stood "
              "before it fell: never its framing, its light or its whole summit. @Image 2 gives a ship's "
              "design only, never its place. THE RUIN: the mountain of stepped sandstone terraces of "
              "@Image 1, broken: the summit gone, the great dark ring fallen, the upper terraces slid away "
              "into rubble, smoke rising where the Crown stood, torn green banners; the plain before it "
              "strewn with broken stone and the dead. THE WORLD, from orbit: a pale, dust-coloured world of "
              "plains and bare mountains under thin cloud, with one thread of smoke where the kingdom was."),
    props=("Dawn: the first sun at the world's edge. Nothing on the ships glows but small sparks of heat at "
           "the keels of those entering the air."),
    colour=DAWN,
    influences=("a still wide after battle: grief, not spectacle; then a cut to the scale of a world: a fleet "
                "seen from afar, arriving."),
    camera=("the two camera moves of @Video 1, slow and composed; no shake. A low sun rakes the ruin from the "
            "side; the same sun, small and white, stands at the world's edge."),
    voice="No one speaks.",
    audio=("No music. Wind over the ruin and stone settling far off; then, at the cut, near silence and one "
           "vast low hum growing as the fleet comes: no engines."),
    anchor=("Dawn. Past dark, broken shapes close to the lens (a leaning banner pole, the helmets of a few "
            "soldiers standing with their backs to us), the ruined city fills the middle of the frame under "
            "smoke and low cloud, its summit gone."),
    shots=shot(1, "THE RUINED KINGDOM", "0.0–4.0 s",
               "The first move of @Video 1: low, 35 mm, a slow push forward past dark foreground shapes toward "
               "the ruin; steady.",
               "Close to the lens at left and right, dark and soft: a leaning pole with a torn green banner, "
               "broken stone, the helmets and shoulders of a few of Aethelgard's soldiers standing with their "
               "backs to us. Beyond them, vast, the ruin: broken terraces, the summit gone, smoke climbing "
               "into low cloud; the low sun raking it from the left. No ship in the sky.",
               "Nothing moves but the smoke, the torn banner and the camera.",
               "Wind; stone settling far off.",
               "The ruin, vast and silent.") + "\n\n" +
          shot(2, "THE WORLD, AND WHAT COMES", "4.0–10.0 s",
               "The second move of @Video 1: from orbit, 50 mm, a slow drift; the curved edge of the world low "
               "across the frame, the small white sun at the right.",
               "The world's lit edge curving across the lower frame, dawn along it, night still on most of its "
               "face; one thread of smoke at the dawn line where the kingdom was. In the foreground, vast, one "
               "ship of the fleet seen from behind and above; beyond it, rank beyond rank into the distance, "
               "hundreds more, small and pale, all pointed at the world.",
               "4.0–7.0 s: the fleet slides toward the world, slowly, all together. 7.0–10.0 s: far ahead, "
               "the leading ships tip down and sink toward the surface along the dawn line, small sparks of "
               "heat at their keels as they enter the air; one ship far ahead of all the rest, already low "
               "over the thread of smoke.",
               "Near silence; a vast low hum growing.",
               "The fleet coming down on the world."),
    arc="From stillness and grief to scale and dread: the ruin holds; the world turns; the fleet arrives.",
    theme=("What one king destroyed in a night is a thread of smoke on a world; what answers it fills the sky "
           "above that world."),
    physics=("The ships are as heavy as mountains and move slowly; no engines, no lights, no beams: only "
             "small sparks of heat at the keels of those entering the air. Far ships are small, pale and soft "
             "with distance. The world is a real sphere seen from orbit: a thin band of air at its edge, "
             "cloud and land below; no borders, no city lights. Smoke rises slowly."),
    audio_locks="No speech, no words, no music.",
    pos=["Dawn in both shots.",
         "One hard cut at 4.0 s; the two camera moves of @Video 1.",
         "The ruin's summit gone; no whole Crown."],
    neg=["Nothing of @Video 1's picture: only its camera and motion: no trees, no snow, no wheel-shaped "
         "station.",
         "No copy of @Image 1's framing or light; no ship over the ruin in shot 1.",
         "No violet, no coloured beam, no lasers, no engines or lights on the ships, no city lights on the "
         "world.",
         "No camera shake, no slow motion, no text or logos, no music, no words.",
         "No morphing."],
    priority=["Two shots with one hard cut at 4.0 s.",
              "The two camera moves of @Video 1.",
              "Scale: the ruin vast; the world vast; the fleet beyond counting, arriving.",
              "The ships' design.",
              "Colour and light: dawn.",
              "Sound."],
    final="Grief, then vertigo: the kingdom is a thread of smoke, and the sky above the world is full.")


# The retake of G5 (13 December): the author found the first take "nothing like the reference I gave you".
# The first prompt took the video's camera and motion and nothing else. This one follows its framing, camera
# and action shot for shot and puts this film's ruin and ships where the video has its building and craft.
G5R = prompt(
    title="B2-2 · THE RUINED KINGDOM, THEN THE WORLD",
    refs=("framing, camera and action: @Video 1 — A VAST SHAPE SEEN FROM LOW THROUGH DARK FOREGROUND, THEN A "
          "WORLD FROM ORBIT · geometry only: @Image 1 — THE CITY BEFORE IT FELL · the ships' shape from every "
          "side, for spatial understanding only: @Image 2 — THE FIRST SHIP, SEEN FROM FOUR SIDES"),
    mode="Reference-to-video · 10 s · the 2 shots of @Video 1, one hard cut at 4.0 s · 2.35:1",
    intent=("Dawn after the fall of the Crown. First, what the war has left: the ruined kingdom, towering "
            "and still smoking, seen from low among the wreck of its banners. Then the world seen from "
            "orbit, and what is arriving: a ship of the fleet already hanging over it, and THE FIRST SHIP "
            "sweeping in past us, engines burning, and away down toward the surface where the kingdom was."),
    ident=("No person is seen. THE FIRST SHIP and every ship of the fleet are the one ship @Image 2 shows from "
           "four sides: a colossal hull like a stepped temple turned upside down, square and flat on top, of "
           "weathered mid-grey stone blocks, a thick upper course over shallow steps down to a flat keel; "
           "narrow doubled silver bands, two on each face, each arching free above the top edge and running "
           "down the face to meet beneath the keel; one round clear lens on its front corner, just above the "
           "keel. The lens corner is its bow; the corner opposite is its stern."),
    wardrobe="None: no person is in either shot.",
    location=("@Video 1 gives the framing, the camera and the action of both shots; follow them closely, at "
              "its pace slowed to fill the times stated (@Video 1 runs 3 s; this sequence runs 10 s). Put "
              "this film's world where @Video 1 has its own: where it has dark trees close to the lens, "
              "here are torn green banners on leaning poles and broken columns; where it has a vast "
              "building high in cloud, here is THE RUIN; where it has a station in orbit, here a ship of the "
              "fleet hangs still; where its craft sweeps in from the left edge of the frame, engines "
              "blazing, passes the station and flies away down toward the planet, here THE FIRST SHIP does "
              "exactly that. Take none of @Video 1's designs: not its trees, snow, mountain or building, its "
              "wheel-shaped station or its craft, and no text or mark in it. @Image 1 gives the city's "
              "geometry only, as it stood before it fell: never its framing, its light or its whole summit. "
              "@Image 2 is a sheet of one ship seen from four sides on grey: use it only to understand the "
              "ship's shape in space, so that it holds true from whatever angle this shot sees it; never copy "
              "its views, its layout, its grey ground, its studio light or the angles it is seen from. THE "
              "RUIN: the mountain of stepped "
              "sandstone terraces of @Image 1, broken: the summit gone, the great dark ring fallen, the "
              "upper terraces slid away into rubble, smoke rising where the Crown stood. THE WORLD, from "
              "orbit: a pale, dust-coloured world of plains and bare mountains under thin cloud, with one "
              "thread of smoke where the kingdom was."),
    props=("Dawn: the first sun at the world's edge. THE FIRST SHIP's engines burn orange at its stern, the "
           "corner opposite its lens, as it arrives: @Image 2 shows the ship unlit and without engines, and "
           "the fire comes only from that back corner. Nothing else on any ship glows."),
    colour=DAWN.replace("in the ships' undersides", "in the shadows under the ships"),
    influences=("a ruin seen from low, through the wreck in front of it: grief, not spectacle; then a cut to "
                "the scale of a world, and one small fire falling toward it."),
    camera=("the two shots of @Video 1, framed and moved as it frames and moves them; no shake. A low sun "
            "behind haze lights the ruin's cloud from within; the same sun, small and white, stands at the "
            "right, beyond the world's edge."),
    voice="No one speaks.",
    audio=("No music. Wind in torn cloth and stone settling far off; then, at the cut, near silence; the "
           "roar of engines sweeping past from left to right and falling away; a low hum."),
    anchor=("Dawn, from low to the ground, looking up: dark torn banners and broken columns close to the "
            "lens at left and right, soft and out of focus; between and above them the ruined city towers, "
            "its broken summit half lost in bright smoke and low cloud."),
    shots=shot(1, "THE RUINED KINGDOM", "0.0–4.0 s",
               "The first shot of @Video 1: low to the ground, looking up, 35 mm, drifting slowly sideways and "
               "forward so the dark foreground slides across the vast shape beyond; steady.",
               "Close to the lens at left and right, dark and soft: torn green banners on leaning poles, "
               "broken columns. Between and above them, filling the upper frame as the building does in "
               "@Video 1, the ruin: broken terraces climbing out of sight, the summit gone, smoke and low "
               "cloud wrapped around it, lit from within by the low sun. No ship in the sky. No person.",
               "The banners stir in the wind; the smoke climbs slowly; the foreground slides past as the "
               "camera drifts.",
               "Wind in torn cloth; stone settling far off.",
               "The ruin, towering and silent.") + "\n\n" +
          shot(2, "THE WORLD, AND WHAT COMES", "4.0–10.0 s",
               "The second shot of @Video 1: from orbit, 50 mm, almost still; the world's lit edge a bright "
               "arc from the lower left up to the right, the small white sun at the right.",
               "As @Video 1 frames it: the world fills the lower frame, night still on most of its face, a "
               "thin bright line of air along its edge, one thread of smoke at the dawn line where the "
               "kingdom was. A ship of the fleet hangs still, large, at the centre left, where @Video 1 has "
               "its station, seen from the side and a little above. No other ship until THE FIRST SHIP "
               "arrives.",
               "The arrival of @Video 1's craft, at this pace. 4.0–4.8 s: stillness. 4.8–5.6 s: THE FIRST "
               "SHIP sweeps in from the left edge of the frame, close to us and enormous, blurred with "
               "speed, its lens corner leading, its engines blazing orange at its stern. 5.6–6.6 s: it "
               "passes beyond the hanging ship and turns down toward the world. 6.6–10.0 s: it flies away from us toward the world's bright edge, "
               "shrinking fast to a small orange spark above the thread of smoke; the hanging ship does not "
               "move.",
               "Near silence; the engines' roar sweeping past and falling away; a low hum.",
               "A spark falling on the world."),
    arc="From stillness and grief to scale and dread: the ruin holds; the world turns; one ship goes down.",
    theme=("What one king destroyed in a night is a thread of smoke on a world; what answers it is already "
           "above that world, and on its way down."),
    physics=("The ships are as heavy as mountains; the hanging ship does not move. THE FIRST SHIP crosses "
             "the frame fast because it passes close to us, then shrinks steadily with distance; its "
             "engines are steady orange flame, never a beam. The world is a real sphere seen from orbit: a thin band of air at its edge, "
             "cloud and land below; no borders, no city lights. Smoke rises slowly."),
    audio_locks="No speech, no words, no music.",
    pos=["Dawn in both shots.",
         "The two shots of @Video 1, framed and moved as it frames and moves them; one hard cut at 4.0 s.",
         "The ruin's summit gone; no whole Crown."],
    neg=["None of @Video 1's designs: no trees, no snow, no wheel-shaped station, none of its craft; no text "
         "or mark from it.",
         "No copy of @Image 1's framing or light; no ship over the ruin in shot 1; no person in either shot.",
         "No swarm of ships: two ships only, the one that hangs still and the one that arrives.",
         "No copy of @Image 2's views or layout: no grey ground, no studio light, no ship shown twice.",
         "No violet, no coloured beam, no lasers, no city lights on the world.",
         "No camera shake, no slow motion, no text or logos, no music, no words.",
         "No morphing."],
    priority=["The framing, camera and action of @Video 1's two shots, with one hard cut at 4.0 s.",
              "This film's ruin and ships in place of the video's building, station and craft; the ships' "
              "shape true to @Image 2 from every angle.",
              "Scale: the ruin towering over the lens; the world vast; the ship colossal.",
              "The arrival: the ship sweeping in from the left, engines blazing, and away down to the surface.",
              "Colour and light: dawn.",
              "Sound."],
    final="Grief, then dread: the kingdom is a thread of smoke, and something is already coming down to it.")


# ---------- the two long takes, derived from the beat prompts as they stood ----------

def body(path):
    return re.search(r"```text\n(.*?)\n```", path.read_text(), re.S).group(1)


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, ("expected once", text.count(old), old[:80])
        text = text.replace(old, new)
    return text


def retime(block, delta):
    def f(m):
        a = float(m.group(1)) - delta
        assert a >= 0, block[:60]
        s = f"{a:.1f}"
        if m.group(3):
            s += f"–{float(m.group(3)) - delta:.1f}"
        return s + " s"
    return re.sub(r"(\d+\.\d)(–(\d+\.\d))? s\b", f, block)


def reshoot(text, keep, delta_for):
    """Keep the shots in `keep` (old numbers), renumber from 1, move each one's times."""
    head, rest = text.split("### SHOT 1", 1)
    rest = "### SHOT 1" + rest
    cut = rest.index("\n---")
    shots_text, tail = rest[:cut], rest[cut:]
    blocks = [b.rstrip("\n") for b in re.split(r"(?=### SHOT \d)", shots_text) if b.strip()]
    out = []
    for b in blocks:
        n = int(re.match(r"### SHOT (\d)", b).group(1))
        if n in keep:
            b = retime(b, delta_for(n))
            b = re.sub(r"### SHOT \d", f"### SHOT {keep.index(n) + 1}", b, count=1)
            out.append(b)
    return head + "\n\n".join(out) + "\n" + tail


def build_g4():
    t = body(ARCH / "B1_the-war.md")
    t = sub(t, [
        ("BEAT 1 · THE WAR, AT NIGHT", "BEAT 1 · THE WAR, AT NIGHT, FROM THE GROUND"),
        (" · spatial guides only: @Image 6 — THE WAR FROM ABOVE · @Image 7 — THE CITY AND THE CROWN · "
         "@Image 8 — THE ARCH AND THE GREAT STAIR",
         " · spatial guides only: @Image 6 — THE CITY AND THE CROWN · @Image 7 — THE ARCH AND THE GREAT STAIR"),
        ("Reference-to-video · 45 s · 8 shots, hard cuts", "Reference-to-video · 30 s · 5 shots, hard cuts"),
        ("as a tragic visual opera: we witness the war from above, then we are inside it, then we understand "
         "what it destroyed. King Cael of Aethelgard walks alone through his army; two armies of thousands "
         "meet under bombardment and their order breaks; when Cael's raised hand falls",
         "as a tragic visual opera: we are inside it, then we understand what it destroyed. The soldiers of "
         "Aethelgard run into the bombardment; when King Cael's raised hand falls"),
        ("@Images 6–8 are spatial guides only", "@Images 6–7 are spatial guides only"),
        ("No shot stands where @Image 7 stands", "No shot stands where @Image 6 stands"),
        ("THE PLAIN: a vast flat of pale dust; from above it is laid out as @Image 6: Aethelgard's black "
         "square blocks lower left, Solforiz's looser tide upper right, one diagonal between them, the heavy "
         "guns at the lower-left corner.",
         "THE PLAIN: a vast flat of pale dust under smoke, the two armies broken into knots of fighting men "
         "across it."),
        ("THE CITY (geometry as @Image 7)", "THE CITY (geometry as @Image 6)"),
        ("THE ARCH (geometry as @Image 8)", "THE ARCH (geometry as @Image 7)"),
        ("far nearer and lower than @Image 7", "far nearer and lower than @Image 6"),
        ("several times farther than @Image 7", "several times farther than @Image 6"),
        ("The Crown is whole until shot 5, burns from shot 5, falls in shot 8.",
         "The Crown is whole until shot 2, burns from shot 2, falls in shot 5."),
        ("formations as mathematical patterns, then order destroyed by bombardment; a lone figure in a red "
         "train between ranks: power as ritual; ground-level war with depth: silhouettes, smoke lit from "
         "inside, something monumental through it.",
         "ground-level war with depth: silhouettes, smoke lit from inside, something monumental through it; "
         "then stillness: one hand, one unmoved back, one held wide."),
        ("slow aerial drifts, one controlled descent, one restrained hand-held track, then locked-off frames.",
         "one restrained hand-held track, then locked-off frames."),
        ("From the silence of thousands (shot 1) to the full roar of the war (shots 2–4), then quieter with "
         "each shot,", "From the full roar of the war (shot 1), quieter with each shot,"),
        ("From directly above, at night: a straight lane of pale dust runs up the centre of the frame between "
         "two black blocks of soldiers in perfect ranks, small torches along its edges. One small figure in "
         "black walks up it, a long blood-red train straight behind him.",
         "Night, at ground level in drifting smoke: dark silhouettes of running soldiers close to the lens; "
         "beyond them, through the smoke, enormous and pale, the burning terraces of the city with the Crown "
         "above them."),
        ("CAEL: a slow walk alone → one raised hand,", "CAEL: one raised hand,"),
        ("The top view is an emperor's power; the ground is his people's suffering; the hand is his burden. "
         "The red line is him; the green that burns is what he destroys.",
         "The ground is his people's suffering; the hand is his burden. The green that burns is what he "
         "destroys."),
        ("- Night in all eight shots;", "- Night in all five shots;"),
        ("- Hard cuts at 5, 11, 15, 21, 28, 33 and 38 s.", "- Hard cuts at 6, 13, 18 and 23 s."),
        ("1. Eight separate shots at the stated times, night throughout.",
         "1. Five separate shots at the stated times, night throughout."),
        ("2. Scale and composition: god's-eye order, the descent, depth at ground level, symmetry.",
         "2. Scale and composition: depth at ground level, symmetry, the held wide."),
    ])
    t = reshoot(t, [4, 5, 6, 7, 8], lambda n: 15.0)
    assert "@Image 8" not in t and "WAR FROM ABOVE" not in t
    return t


def build_g6():
    t = body(ARCH / "B2_the-fleet.md")
    t = sub(t, [
        ("Reference-to-video · 45 s · 8 shots, hard cuts", "Reference-to-video · 35 s · 7 shots, hard cuts"),
        ("as both armies turn from the ruined city: far across the open plain a fleet stands along the whole "
         "horizon, coming.",
         "as both armies turn from the ruined city and look up: far across the open plain a fleet is coming "
         "down out of the dawn sky, along the whole horizon."),
        ("on the side opposite the ruin: hundreds of ships in ranks along the whole horizon, rank above rank,",
         "on the side opposite the ruin: hundreds of ships come down out of the dawn sky and stand in ranks "
         "along the whole horizon, rank above rank,"),
        ("reaches the city, in shot 3.", "reaches the city, in shot 2."),
        ("stay bound in black until shot 8. The pillar of pale light stands at the arch from shot 3.",
         "stay bound in black until shot 7. The pillar of pale light stands at the arch from shot 2."),
        ("in shot 8, the opened banners", "in shot 7, the opened banners"),
        ("a composed camera: locked-off frames and one slow upward tilt.", "a composed camera: locked-off frames."),
        ("Shallow focus only in shots 4–7.", "Shallow focus only in shots 3–6."),
        ("turn away from the ruin, toward us, looking far past the camera.",
         "turn away from the ruin, toward us, and lift, looking up and far past the camera."),
        ("Both armies still, their backs to the ruin, looking far past us.",
         "Both armies still, their backs to the ruin, looking up and far past us."),
        ("**[CAM]** As shot 5, 100 mm, locked off.", "**[CAM]** As shot 4, 100 mm, locked off."),
        ("- Dawn in all eight shots;", "- Dawn in all seven shots;"),
        ("- Hard cuts at 6, 16, 23, 27, 32, 34.5 and 36.5 s.", "- Hard cuts at 6, 13, 17, 22, 24.5 and 26.5 s."),
        ("1. Eight separate shots at the stated times, dawn throughout.",
         "1. Seven separate shots at the stated times, dawn throughout."),
    ])
    t = reshoot(t, [1, 3, 4, 5, 6, 7, 8], lambda n: 0.0 if n == 1 else 10.0)
    return t


PROMPTS = {
    "G1_B1-1_cael-alone": G1,
    "G2_B1-2_the-war-from-above": G2,
    "G3_B1-3_into-the-war": G3,
    "G4_B1-4-8_the-war-from-the-ground": None,
    "G5_B2-2_the-ruin-then-the-world": G5,
    "G6_B2_the-fleet": None,
    "G5R_B2-2_the-ruin-then-the-world_retake": G5R,
}

# Higgsfield uploads, by the name used in the packages below.
IMG = {
    "cael_night": "CAEL, the night grade of R01 (upload 48403d21-1af9-433d-8678-ddd029c3b114)",
    "liora_night": "LIORA, the night grade of R02 (upload ad6b8e2d-822f-4f16-9dba-2df0e4a2633e)",
    "boy_night": "THE BOY, the night grade of R03 (upload 179dd956-9914-423f-ae5e-86709372d59a)",
    "men_night": ("THE MEN OF AETHELGARD, the night grade of R04 cropped to the captain and the standard-bearer "
                  "(upload dd5a645c-94a4-4391-87b5-0292c547a68c)"),
    "solforiz_night": "THE SOLDIERS OF SOLFORIZ, the night grade of R10 (upload fafdca85-7805-4ce7-bc04-9cf9f293b830)",
    "city_night": "THE CITY AND THE CROWN at night, R05 (job c8e1e94b-1c22-46f7-97f9-f49e97bf3332)",
    "arch_night": "THE ARCH AND THE GREAT STAIR at night, R14 graded (upload 96a6b8f9-5dbd-40b6-80b5-7f195270516a)",
    "cael_dawn": "CAEL, R01 (job a0c3dca4-4c34-4c52-a364-d67c6a07fb47)",
    "men_dawn": ("THE CAPTAIN (left) AND THE STANDARD-BEARER (right), R04 cropped to the two of them "
                 "(upload 3e5967f5-a18b-4831-811c-d9bd5f74459d)"),
    "liora_dawn": "LIORA, R02 (job 2985b8cd-170d-4a5f-87cf-42a64f1841aa)",
    "boy_dawn": "THE BOY, R03 (job 0bec4227-2d7f-40d8-91c6-f61f60fb0d7a)",
    "solforiz_dawn": "THE SOLDIERS OF SOLFORIZ, R10 (job c5dc3ba2-17b6-4447-be7a-c58c79c2d7b2)",
    "city_dawn": "THE CITY BEFORE IT FELL, R05 at dawn (job 495e8c9c-a08d-475d-a1d3-f3c83be7ebc1)",
    "arch_dawn": "THE ARCH AND THE GREAT STAIR at dawn, R06 (job 79f43fbe-3d01-4083-bd7b-7fc1783b63c8)",
    "ship": ("THE FIRST SHIP, R07 cropped to the ship alone (`out/refs/crop/R07_ship_only.jpg`, "
             "upload 17d5e7c0-b2ff-4da1-ba32-86b3d0820487)"),
    "ship_sheet": ("THE FIRST SHIP, SEEN FROM FOUR SIDES: the sheet R15 (job 9bf323b3), with its straight-up "
                   "view painted out with the grey ground (`out/refs/R15/R15_t1_no_view4.png`, upload "
                   "f88fbd17-1361-4aed-bdcc-e65136980501)"),
}
VID = {
    "clash": ("VIDEO: the first 3.0 s of the author's upload of two armies closing (upload "
              "45d4dd51-843a-49c5-9a6b-9fdfba1076a3; 1280×720, no sound, no mark on it)"),
    "ground": ("VIDEO: the first 5.0 s of the author's upload of the effects reel (upload "
               "1f8053e8-7f4d-4f20-b016-a0a7b1c1eafb; letterbox cropped, the maker's handle blurred out)"),
    "planet": ("VIDEO: 3.05–6.0 s of the author's third upload, turned upright (upload "
               "f1e6b463-e05b-4f34-9491-9d205599b386; the maker's handle blurred out)"),
}
OTHERS = ("The video is another artist's work. The prompt takes its camera and motion only; the copy given to the "
          "model stays out of the repository and off the page.")

# (title, film slot, seconds, credits at 720p, quote, intro, references, readings, what to look for, edit)
PACKAGES = {
    "G1_B1-1_cael-alone": (
        "G1 · B1-1 · Cael alone", "0:00–0:05", 5, 10, "quote:OWm_JxxQKaVkjPStQwYjjA",
        "The film's first shot, generated on its own as the author asked on 12 December (\"B1-1 cael alone "
        "separately\"). Straight down, at night: Cael walks alone up the lane between his army's black blocks.",
        [IMG["cael_night"] + ": build and costume only", IMG["men_night"] + ": armour and robes only"],
        ["No video reference: the author named none for this shot."],
        ["**One shot, no cut,** 5 s, night.",
         "**Straight down:** the lane, the black blocks rank on rank, torches along the lane, one red line behind him.",
         "**No soldier moves.** Only Cael walks, and the mantle follows.",
         "**Colour:** red only on Cael. No text anywhere.",
         "**Sound:** effects only, no voices, no music."],
        "Film 0:00–0:05, whole."),
    "G2_B1-2_the-war-from-above": (
        "G2 · B1-2 · The war from above", "0:05–0:11", 6, 12, "quote:0pUO58sBU3ddwU9gB_cxAA",
        "The war seen from above, generated on its own with the author's video of two armies closing as its "
        "reference for the camera and for how the masses move and collide (\"use that video I sent of people "
        "clashing ... for the camera angle and collusion simulation with its first 3sec ... extend to match our "
        "duration ... Don't forget the explosions\").",
        [VID["clash"] + ": camera and motion only",
         IMG["men_night"] + ": armour and robes only", IMG["solforiz_night"] + ": costume and weapons only"],
        ["**\"Extend to match our duration\"** is read as one 6 s generation: the camera of the 3 s reference "
         "carries on along the same path, and the fronts, which only close in the video, meet and break here. "
         "The other reading is the model's own extend mode on a 3 s take, which costs a second generation.",
         "**The bible's rules hold against the video:** night, the two armies of this film, arcs of molten glass "
         "and shell bursts for the explosions, no tracer streaks.",
         OTHERS],
        ["**The camera of the video:** a high, steep, oblique aerial drifting forward over the lane. One shot, no cut.",
         "**0–3 s:** the two masses surge; a volley; arcs climb. **3–4 s:** the fronts meet along the lane. "
         "**4–6 s:** arcs fall and burst, the heavy guns' shells burst, the blocks break into knots of men.",
         "**Separate men with weight,** never a liquid or a texture.",
         "**Nothing else from the video:** no medieval kit, no daylight, none of its ground or colour.",
         "**Colour:** green only on Solforiz's banners; no red in this shot. No text anywhere.",
         "**Sound:** effects only."],
        "Film 0:05–0:11, whole."),
    "G3_B1-3_into-the-war": (
        "G3 · B1-3 · Into the war", "0:11–0:15", 5, 10, "quote:3mmOPR3EiAa-kg81C0Iebg",
        "The third shot, generated on its own with the first 5 s of the author's effects reel as its reference "
        "for camera and motion (\"B1-3 the descent we will use RJT Vfx video ... the first 5sec\").",
        [VID["ground"] + ": camera, cuts and motion only", IMG["men_night"] + ": armour and robes only"],
        ["**The shot is no longer a descent from the air.** The reference is at ground level: behind running "
         "soldiers, a swing up into fire overhead, then a low wide with a great burst and men running in "
         "silhouette. The shot follows it.",
         "**It is generated at 5 s and cut to its 4 s slot** in the edit (the last second, where the smoke closes, goes).",
         "**The great burst is one of Aethelgard's heavy guns struck by an arc.** The reference shows a craft "
         "exploding; there are no ships in Beat 1.",
         "**No tracer streaks or lasers** (the reference has them): arcs of molten glass overhead instead. "
         "No modern soldiers or kit.",
         OTHERS],
        ["**0–0.7 s:** close behind three runners of Aethelgard. **0.7–1.7 s:** the swing up, arcs overhead. "
         "**1.7–3.5 s:** the low wide, a heavy gun bursts, men run in silhouette. **3.5–5 s:** a smaller burst; smoke closes.",
         "**Soldiers of Aethelgard:** statue helmets and long seamless rifles; no modern kit.",
         "**No craft, no ship, no streaks of light.** No handle, mark or text from the video.",
         "**Night,** fire the only warm light.",
         "**Sound:** effects only."],
        "Film 0:11–0:15: the take's first 4 s."),
    "G4_B1-4-8_the-war-from-the-ground": (
        "G4 · B1-4 to B1-8 · The war from the ground", "0:15–0:44", 30, 60, "quote:lgihWBIMIpQV0EzC_OPNKg",
        "The rest of Beat 1 in one take of five shots: among the soldiers, the last salvo, the city burning, the "
        "last civilians, the fall of the Crown. It is Beat 1 as it stood, without the three shots now made on "
        "their own and with every time moved 15 s earlier.",
        [IMG["cael_night"] + ": face, build and costume only", IMG["liora_night"] + ": face, build and costume only",
         IMG["boy_night"] + ": face and clothes only", IMG["men_night"] + ": armour and robes only",
         IMG["solforiz_night"] + ": costume and weapons only", IMG["city_night"] + ": spatial guide only",
         IMG["arch_night"] + ": spatial guide only"],
        ["**The hand in the salvo shot is the order.** It is held open for two seconds, drops, and the guns fire "
         "half a second later. (The author asked of the previs: \"why is he raising his hand throughout the whole shot?\")",
         "**The plan-view still of the war is no longer a reference:** the shot it guided is now G2.",
         "**A 30 s take of five shots is untried.** The longest tried is 21 s with five shots, which cut where written."],
        ["**Five shots, hard cuts** at about 6, 13, 18 and 23 s. Night in every one.",
         "**Among them (0–6 s):** depth in three layers; explosions light the smoke from inside; the city and the Crown through it; the camera steady.",
         "**The last salvo (6–13 s):** his right hand alone, five fingers, the bandage; held 6–8 s, drops at 8 s, the guns fire at 8.5 s, fire blooms inside the Crown at 10 s.",
         "**The city burns (13–18 s):** over his still shoulder; the green banners burning; the red mantle.",
         "**The last of them (18–23 s):** Liora's face and green stole; the boy; the arch and its lamp.",
         "**The fall (23–30 s):** held wide; the Crown and the upper terraces slide down with weight; the sky beginning to thin.",
         "**Soldiers of Aethelgard:** statue helmets and long seamless rifles.",
         "**Colour:** red only on Cael; green only on Solforiz; no violet, no lasers, no tracer streaks.",
         "**No copy of a still.** No text anywhere. **Sound:** effects only."],
        "Film 0:15–0:44: the take's first 29 s."),
    "G5_B2-2_the-ruin-then-the-world": (
        "G5 · B2-2 · The ruined kingdom, then the world", "0:50–1:00", 10, 20, "quote:3b5quIGqyayOMXCoYMjQew",
        "The author's change to the story, generated on its own: \"it will show the ruin kingdom then it will "
        "show the view of the planet with the arrival of the ship on the surface of the planet\", with the "
        "author's third video as its reference (\"the inverted video ... in duration 00:02...00:06\").",
        [VID["planet"] + ": camera and motion only",
         IMG["city_dawn"] + ": geometry only, to show what stood where the ruin is",
         IMG["ship"] + ": the ships' design only"],
        ["**\"Inverted\" is read as turned upright.** The clip lies on its side in the vertical video; turned a "
         "quarter turn, the mountain and the planet are the right way up. It is not played backwards.",
         "**\"00:02–00:06\" is used as 3.05–6.0 s.** The second before that is a title card with words on it, "
         "and a different shot; it is left out.",
         "**Two shots, one hard cut at 4.0 s:** the ruin for 4 s, the world from orbit for 6 s.",
         "**The ships are this film's ships** (the stepped dark hull ringed in silver), not the craft in the video. "
         "The leading ships sink toward the surface with small sparks of heat at their keels; one is far ahead.",
         OTHERS],
        ["**Shot 1 (0–4 s), the ruined kingdom:** a slow push past a torn green banner and soldiers' helmets toward "
         "the ruin of the city, the Crown gone. Dawn. No ship in the sky.",
         "**Hard cut at 4.0 s.**",
         "**Shot 2 (4–10 s), the world:** the planet's lit edge from orbit; one vast ship in the foreground, "
         "hundreds beyond in order; from 7 s the leading ships sink toward the surface.",
         "**The ships as their still:** the stepped dark hull, the silver hoops. No engines' glow, no lights, no lasers.",
         "**Nothing else from the video:** no handle, mark or text, none of its craft or colour.",
         "**Sound:** effects only; no voices, no music."],
        "Film 0:50–1:00, whole, between the first and second shots of G6."),
    "G6_B2_the-fleet": (
        "G6 · Beat 2 · The fleet, at dawn", "0:44–0:50 and 1:00–1:26.5", 35, 70, "quote:JjLl0zZ4gge37Y8XLblb3Q",
        "The rest of Beat 2 in one take of seven shots, with the film's three spoken lines: they turn, the ward, "
        "his face, the shaking hand, the captain, the closed hand, the banners. It is Beat 2 as restaged to the "
        "author's notes on the previs, without the fleet shot (now G5) and with the later times moved 10 s earlier.",
        [IMG["cael_dawn"] + ": face, build and costume only", IMG["men_dawn"] + ": faces and costume only",
         IMG["liora_dawn"] + ": face, build and costume only", IMG["boy_dawn"] + ": face and clothes only",
         IMG["solforiz_dawn"] + ": costume only", IMG["arch_dawn"] + ": spatial guide only",
         IMG["ship"] + ": the ship's design only"],
        ["**The fleet does not come from the burning city** (the author's note on the previs). It has come down "
         "out of the dawn sky and stands far off along the open horizon, opposite the ruin. In the first shot both "
         "armies turn from the ruin and look up.",
         "**Only the first ship, far ahead of the rest, reaches the city,** for the ward over the arch. Without "
         "it there is no ward; that is the alternative.",
         "**The hand hangs at his side and shakes,** then closes into a fist. It is not raised (the author asked "
         "why it was raised).",
         "**The banners are Aethelgard's own,** raised to face the fleet (the author asked whose they were).",
         "**A 35 s take of seven shots with three spoken lines is untried.**"],
        ["**Seven shots, hard cuts** at about 6, 13, 17, 22, 24.5 and 26.5 s. Dawn in every one.",
         "**They turn (0–6 s):** the wrecked field; the fighting stops; both armies turn from the ruin and look up.",
         "**The ward (6–13 s):** the arch cracks; four glints of the mirror; a pale, colourless pillar of light; "
         "the stones stop above their heads; Liora's green stole; the boy.",
         "**His face (13–17 s):** Cael's own face; pores and dust; only the eyes move.",
         "**The shaking hand (17–22 s):** at his side, five fingers, the bandage near-black; the trembling small "
         "and real; the fleet far off beyond.",
         "**The captain (22–24.5 s):** the line exact, \"We started this. Let's end this.\", in sync, from 22.0 s.",
         "**The closed hand (24.5–26.5 s):** the fingers close; \"Raise the banners.\" at 25.0 s, quiet.",
         "**The banners (26.5–35 s):** enormous blood-red silk opening down both rows; \"Vael-bryna!\" at 27.8 s "
         "from the standard-bearer, then from some of the men; Cael does not turn.",
         "**Colour:** red only on Aethelgard; green only on Solforiz; no violet.",
         "**Sound:** only the three lines; no music; no other words. No text anywhere."],
        "Film 0:44–0:50: the take's first 6 s. Film 1:00–1:26.5: the take from 6 s to 32.5 s. The song stops "
        "dead at take 22.0 s (film 1:16); the subtitle *Burn the sky!* goes under \"Vael-bryna!\"."),
    "G5R_B2-2_the-ruin-then-the-world_retake": (
        "G5R · B2-2 · The ruined kingdom, then the world (retake)", "0:50–1:00", 10, 20, "quote:GyQc9VAQTWqSLRrdwdnb3w",
        "A retake of G5, because the author said of the first take: \"50s to 1:00 is nothing like the reference "
        "I gave you\". The first prompt took the video's camera and motion and nothing else. This one follows "
        "the video's framing, camera and action shot for shot, with this film's ruin and ships in place of the "
        "video's building, station and craft. Revised on 13 December after the author asked that the ships "
        "\"use the ship sheets for spatial understanding\" and chose to have a sheet made first: the ship "
        "reference is now the sheet R15 in place of the R07 crop.",
        [VID["planet"] + ": framing, camera and action",
         IMG["city_dawn"] + ": geometry only, to show what stood where the ruin is",
         IMG["ship_sheet"] + ": the ships' shape from every side, for spatial understanding only"],
        ["**\"Like the reference\" is read as its framing, camera and action, not its designs.** The ruin is seen "
         "from low, looking up through dark foreground, towering into cloud, as the video's building is. In orbit, "
         "a ship of the fleet hangs still where the video has its station.",
         "**The ship arrives as the video's craft does** (the author, of the video: \"You can see how the ship "
         "arrived here... That's how I want it\"): the first ship sweeps in from the left edge of the frame, close "
         "and enormous, engines blazing, passes the hanging ship and flies away down to the surface, shrinking to "
         "a spark.",
         "**The video's own designs are still forbidden** (its trees, building, wheel-shaped station and craft): "
         "they are another artist's work. If the take copies them anyway, as G3 copied its reel, I will say so.",
         "**No swarm.** The first take showed hundreds of ships. This one shows two, the one that hangs and the one "
         "that arrives, because the video shows one station and one craft.",
         "**Engines burn orange** on the arriving ship, as in the video. The first prompt forbade engines. The "
         "sheet shows none: the author chose \"fire in the video only\", from the back corner, opposite the lens.",
         "**The sheet's straight-up view is painted out** (free): it put the bands' meeting point at the keel's "
         "centre on a riveted plate and lost the lens, against the other views and R07. The level side view, "
         "whose middle bands run straight down, is kept for the profile.",
         "**The ship's bow is its lens corner,** so the stern is where the fire is: the prompt says so.",
         "**No soldiers' helmets in the first shot.** The foreground is torn banners and broken columns.",
         "**\"Inverted\" is still read as turned upright,** not played backwards; 3.05–6.0 s of the upload.",
         OTHERS],
        ["**Shot 1 (0–4 s), the ruined kingdom:** from low, looking up; dark torn banners and broken columns "
         "close to the lens, sliding past; the ruin towering beyond, its broken summit in bright smoke and cloud.",
         "**Hard cut at 4.0 s.**",
         "**Shot 2 (4–10 s), the world:** the bright arc of the world's edge, the small sun at the right; a ship "
         "hanging still at centre left; at about 5 s the first ship sweeps in from the left, engines blazing, "
         "passes it and flies away down to the surface, shrinking to a spark.",
         "**This film's designs,** not the video's: no trees, no wheel-shaped station; no handle, mark or text.",
         "**Two ships only.** No person in either shot.",
         "**Sound:** effects only; no voices, no music."],
        "Film 0:50–1:00, whole, in place of G5's first take."),
}

# What came back (13 December 2026). All six were run on the author's go ("Yh") at 720p, one take each,
# from quotes renewed that morning (the first had lapsed after two hours): 10 + 12 + 10 + 60 + 20 + 70 = 182
# credits quoted and 182 charged (balance 543.58 to 361.58). Takes are 1470x630, 24 fps, with sound.
TAKES = {
    "G1_B1-1_cael-alone": [
        "t1 (job 1fa81510, 5.04 s, 10 credits): **passes.** One shot, straight down, night: the lane, the black "
        "blocks, torches, one red train. Its sound is very quiet (-29 LUFS). In the cut as it is."],
    "G2_B1-2_the-war-from-above": [
        "t1 (job 6c4ad5d9, 6.04 s, 12 credits): **passes.** One continuous shot. For about 2.5 s it follows the "
        "clash video's high oblique view of a lane between two masses, as its own picture; the lane closes at "
        "about 2.2 to 2.8 s with a volley of flash and white smoke; the camera sinks; green banners; a crescent "
        "moon. Short of the prompt: the arcs have smoke trails and the bursts are round fireballs. The video "
        "reference gave camera and motion and nothing of its picture. In the cut as it is."],
    "G3_B1-3_into-the-war": [
        "t1 (job e41aacee, 5.04 s, 10 credits): **fails; not in the cut.** A near frame-for-frame copy of the "
        "effects reel, graded darker: the same soldiers in packs and modern helmets, the same red tracer streaks, "
        "the same craft exploding and craft in the air, a cut at 4.0 s. It breaks the look's rules and it is "
        "another artist's shot. The same kind of reference that gave G2 camera and motion alone gave this its "
        "whole picture.",
        "Stand-in (free): the second test's descent (TX2 take 1, 4.04 to 7.04 s, our own references, 480p), "
        "an angled aerial sinking into the fighting with the burning city beyond, ending in smoke over the lens; "
        "slowed from 3 s to 4 s with motion interpolation (`out/takes/G/G3_standin.mp4`). It was in the "
        "first cut sent to the author.",
        "**In the cut at the author's instruction (13 December):** shown the take beside the reel, the author "
        "wrote \"Replace 11s to 15s with it\". Frames 1 to 95 of t1 (its first shot; the take cuts to a "
        "second shot at frame 96) are film 0:11.00 to 0:14.96. The risk told to the author: the shot is "
        "recognisably the reel's."],
    "G4_B1-4-8_the-war-from-the-ground": [
        "t1 (job 5e7258de, 30.04 s, 60 credits): **passes, strong.** Five shots, cuts at 6.00, 12.92, 17.92 and "
        "22.92 s. Among them: runners close to the lens, two explosions, the burning city. The last salvo: the "
        "bandaged right hand raised at the right, five fingers, held, gone by 8.3 s; the guns fire at about "
        "8.3 s; fire in the Crown at about 11.5 s. The city burns over his shoulder. The last of them: civilians "
        "through the round arch, a woman in white with a long green stole, a child. The fall: the Crown and upper "
        "terraces come down in dust and the sky lightens. Short of the prompt: rockets with smoke trails, spoked "
        "wheels on the guns, brimmed helmets in places, a sliver of Cael's head at the left edge of the salvo. "
        "In the cut, 0 to 29 s."],
    "G5_B2-2_the-ruin-then-the-world": [
        "t1 (job 870de082, 10.04 s, 20 credits): **passes.** Two shots, cut at 4.04 s. The ruin at dawn past "
        "the helmets of Aethelgard's men, who clear the frame as the camera pushes in: the summit broken, rubble "
        "on the great stair, green banners, smoke. Then the world from orbit: the first ship close, hundreds "
        "more going down toward the surface, engines burning, a column of smoke rising from the world below. "
        "Both are its own pictures; from the reference it took the push past a foreground and the curve of the "
        "world with the sun at the right. In the cut as it is.",
        "The author's verdict (13 December): \"50s to 1:00 is nothing like the reference I gave you\". A "
        "retake that follows the reference shot for shot is package G5R."],
    "G5R_B2-2_the-ruin-then-the-world_retake": [
        "First package (04:23 UTC, R07 crop as the ship): shown, not run.",
        "Revised package (05:37 UTC, the sheet R15 as the ship): run on the author's \"Yes, make G5R\".",
        "t1 (job f5895d68, 10.04 s, quoted at 20 credits): two shots, cut at 4.04 s. Shot 1 is the city at dawn, "
        "with green banners and the summit whole with chimneys. Shot 2 follows the reference's action: the ship sweeps "
        "in huge from the left and falls toward the world. It kept the reference's wheel-shaped station and a "
        "second craft of the reference's own design. The author: \"Remove that giant rim and make that ship "
        "multiple...\" (\"Several ships arriving\"). Free edit in tools/g5r_free_edit/: the station and the "
        "second craft are out, and three copies of the ship follow it in. That is out/takes/G/G5R_t1_edit.mp4, "
        "in cut v6 at 0:50 to 1:00. The charge was not checked: the connector now opens a different account."],
    "G6_B2_the-fleet": [
        "t1 (job d8b94627, 35.04 s, 70 credits): **passes.** Seven shots, cuts at 6.04, 13.04, 17.04, 22.00, "
        "24.54 and 26.54 s. They turn: the fighting stops and both armies face the camera. The ward: the first "
        "ship's keel over the arch, the mirror flashed, the pillar of pale light, the stones held in the air. "
        "His face. The hand at his side, bandaged, shaking, the fleet far off; then closed. The captain speaks "
        "in sync. The banners: bound in black, opened red down both rows; Cael does not turn. **The three lines "
        "are word for word** (two local speech models agree): \"We started this.\" 22.2 to 22.95 s, \"Let's "
        "end this.\" 23.6 to 24.15 s; \"Raise the banners.\" 25.5 to 26.15 s; the standard-bearer's "
        "\"Vael-bryna!\" 31.7 to 32.65 s, about four seconds later than written; the army's roar 33.3 to "
        "34.8 s, fists raised from 33.5 s. No music in the take. Short of the prompt: the fleet on the horizon "
        "is a row of small dark shapes that can read as a tree line; the pale soldiers wear face masks. "
        "Because the cry came late, the ending is trimmed at shot boundaries to hold the roar in picture "
        "(see the edit note in `design/CUT.md`).",
        "Free edit (13 December): from film 1:04 a light, far-off fleet in the sky of the shaking hand, the captain, the closed hand and the banners, on the author's \"the sky supposed to be filled with the ships\" and \"go lighter and farther off\". tools/g6_sky_fleet/, out/takes/G/G6_t1_ships.mp4, in cut v7."],
}


# When a package was quoted, if not with the first six.
# G5R was first quoted at 04:23 UTC (quote:5ngbm6FPxgEI77TTDxzGLg, R07 as the ship), never run.
QUOTED = {"G5R_B2-2_the-ruin-then-the-world_retake": "13 December 2026 at 05:37 UTC"}


def package_md(name, text):
    title, slot, secs, credits, quote, intro, refs, readings, look, edit = PACKAGES[name]
    nvid = sum(r.startswith("VIDEO") for r in refs)
    kinds = (f"the video as `video_references` and the {len(refs) - nvid} picture"
             f"{'s' if len(refs) - nvid != 1 else ''} as `image_references`" if nvid
             else f"the {len(refs)} pictures as `image_references`")
    sound = ("`generate_audio` on: three spoken lines and effects. No music." if name.startswith("G6")
             else "`generate_audio` on, for effects only. No voices and no music; the song is laid in the edit.")
    lines = [
        f"# Crownfall: King of Kings · RUN:TIME · {title} · film {slot} (generate {secs} s)", "", intro, "",
        "Built by `tools/build_shot_prompts.py`; edit the script, not this file.", "",
        "Readings of mine, for the author to overrule:", *[f"- {r}" for r in readings], "",
        f"## References, in this order ({len(refs)})", "",
        *[f"{i}. {r}" for i, r in enumerate(refs, 1)], "",
        "## Settings", "",
        f"- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with {kinds}, in this order.",
        f"- **Format:** {secs} s, 21:9, 720p (recommended) or 480p: the author's choice. Never 1080p.",
        f"- **Cost:** quoted by Higgsfield on {QUOTED.get(name, '12 December 2026 at 22:20 UTC')} with this exact prompt and these "
        f"references: {credits} credits at 720p (`{quote}`). 480p was not quoted; it has been half.",
        f"- **Sound:** {sound}",
        "- **Candidates:** one.",
        f"- **Prompt length:** {len(text):,} characters (the limit set for this cut is 15,000).",
        f"- **In the edit:** {edit}", "",
        "## The prompt", "", "```text", text, "```", "",
        "## What to look for when it comes back", "", *[f"- {x}" for x in look], "",
        "## Take log", "", *[f"- {t}" for t in TAKES[name]], ""]
    return "\n".join(lines)


if __name__ == "__main__":
    PROMPTS["G4_B1-4-8_the-war-from-the-ground"] = build_g4()
    PROMPTS["G6_B2_the-fleet"] = build_g6()
    txt = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    for name, text in PROMPTS.items():
        assert STYLE in text or STYLE.replace("Style: ", "") in text, name
        assert "```" not in text, name
        (OUT / f"{name}.md").write_text(package_md(name, text))
        if txt:
            (txt / f"{name}.txt").write_text(text + "\n")
        print(f"{name}: {len(text)} characters")
