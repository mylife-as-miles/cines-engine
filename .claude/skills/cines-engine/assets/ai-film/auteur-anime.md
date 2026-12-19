<!--
AUTEUR ANIME: the author's AUTEUR VIDEO PROMPT for 2D anime made on a video model.
The author, 19 December 2026: "create Autuer Anime abd remove Kling auteur". It replaces the Kling 4.5 template that
was drafted for Princes Without Kingdoms (ai-film/princes-without-kingdoms/prompts/AUTEUR_KLING_4_5.md, now removed;
it is in git history).

Built from three things:
  1. The author's AUTEUR sections in their order: scene intent, global locks, colour key, voice DNA, audio design,
     opening layout, cut by cut with STATE OUT, performance arc, structural logic, the three kinds of locks, the
     priority order, final state.
  2. The author's 2D rule (auteur-video-prompt-2d.md): 2D words only, no camera, lens or film words.
  3. How THE FISH ARE FLYING was made: a public Higgsfield project by animationkodoga, an 89.7 s anime short for the
     Runtime Sakuga hackathon (December 2026), made from 17 Kling 4.5 Preview takes. The author asked me to study it on
     19 December 2026. Its prompts and takes were read and measured; none of its text is copied here.
-->
# AUTEUR ANIME

The video prompt for a 2D anime sequence: one generation of up to 45 seconds with many hard cuts, made from reference sheets.

## Sending it: Kling 4.5 Preview on Higgsfield

Read from Higgsfield's model page, and measured on THE FISH ARE FLYING's takes. "Ours" marks what we have tried ourselves.

| What | How it works |
| --- | --- |
| Model | `kling_4_5_preview`, `prompt_mode` `director`. The Fish team also tried `precision` with the same prompt and did not use the result. |
| References | Up to 10 images in the `image_references` role. The prompt names them `<<<image_1>>>`, `<<<image_2>>>` and so on, in the order sent. They cannot be combined with a start or end frame. The Fish team sent 4 to 6: one empty background plate per place, a three-view turnaround per character, a prop sheet and a bag sheet. |
| Length | 3 to 45 seconds. 16:9 for anime (21:9, 4:3, 1:1, 3:4 and 9:16 are also offered). |
| Draft, then final | Make every take as a 480p draft (`draft: true`). Finish only the keepers at 1080p by passing the draft's job id as `draft_job_id`. The 1080p take is the same take, frame for frame and the same length (checked on two pairs), at 1888×1072. |
| Cost | About 1 credit a second for a 480p draft and 2.5 a second at 1080p. These rates fit the Fish project's total of 821 credits, and ours on Princes Without Kingdoms. A 45 s scene is about 45 as a draft and 112.5 to finish. |
| Cuts | Kling kept the cut times. In the Fish team's 45 s train take, 17 of the 18 cuts were found, each 0.2 to 0.4 s before the second written, and the take ran 44.67 s. Their density: 19 cuts in 45 s, 8 in 22 s, 6 in 27 s. |
| The opening board | 3 of the 11 Fish takes opened on the reference images laid out as a still board, held 1.7 to 3 s before the scene began, and the edit cut it off. All three prompts spoke of a first frame that was not sent, or of the references not appearing. That is my guess at the cause, not a tested one. So: never write "first frame" in a reference prompt, never mention the reference images appearing, and make cut 1 a cheap 2 to 3 s cut the edit can lose. |
| Prompt size | The Fish prompts were 9,500 to 18,500 characters, and our 16,230-byte JSON was accepted (KW1_test, ours). |
| Language | The Fish prompts were written in Chinese (Kling is made by Kuaishou), with the Japanese lines in 「」 and their start times. We write in English. A Chinese translation is untested by us, so try it on a short draft before relying on it. |
| Sound | Voices and effects come from the model; music and lettering are added in the edit. The Fish team added two music tracks, ten flashback sound effects and English subtitles. |

Before sending, check that:
- the cut times tile 0 to the duration with no gap;
- every line of dialogue sits inside its cut;
- every `<<<image_N>>>` matches the images in the order sent;
- no camera, lens or film word appears outside the negatives;
- the words "first frame" appear nowhere.

Show the whole package and the quote, then wait for the author's go.

## The references to make first

1. **One turnaround per character.** Three views (front, three-quarter, back or side), full body, flat colour, white background, on model.
2. **One background plate per place.** Empty, in the film's own light and drawing style. This plate is the style and light master: the characters are drawn in its light, not in the turnaround's flat light. The Fish team tested which image should be the master on two 5 s drafts before the long takes. Do the same.
3. **A prop sheet,** and a costume or bag sheet where those recur.
4. In the prompt, say for each image what to take and what not to take: never its white background, its neutral light or its sheet poses.

## Rules

- **Production-specific and continuity-heavy.** Every line names this film's characters, places, objects, light and sound.
- **2D words only.** Use layout, held layout, painted background, a pan of the background, overlay, layer, horizon line, line, flat fill, shadow tone, rim tone, key pose, inbetween, timing on ones, twos and threes, hold, moving hold, smear, drag, lip sync, cut, background animation (the place turning round a character, redrawn by hand every drawing), impact frames, hitstop.
  - Say framing by what fills the frame, where each thing sits as a percentage of the frame, and where the horizon line is.
  - Leave out: camera, lens, mm, focus, depth of field, dolly, push-in, tracking, handheld, photoreal, 3D, CG, render, grain, motion blur. The Fish prompts used lens sizes and focus pulls; we do not.
- **Cuts enter and leave mid-action.** Time never stops at a cut, only the layout changes. Only a written hold stops.
- **Every action has a cause.** Write "because" into the beats: cause, then eyes, then head, then body.
- **Each character has their own timing,** for example a quick one on twos and a slow one on threes, with fast action on ones.
- **The timeline is in seconds to one decimal, holds are in frames,** and every line of dialogue has its start time.
- **Recurring layouts are named once and reused by name.** For example THE BENCH LAYOUT: from where, facing which way, who is on the left and who on the right, where the light comes from.
- **Voice DNA is immutable:** copy it unchanged into every prompt where that character speaks.
- **Name no film, director or studio.** What is borrowed is written as grammar.
- **The audio section opens with the author's Kling tip, word for word:** "No background music. Immersive environmental sound design only." The score and subtitles are laid in the edit.
- **One file per generation in `prompts/<SEQ>.md`:** my choices, the references in order, the settings, the exact text sent, and a take log (job id, cost, verdict).

## The template

Fill every `[...]`. Delete a part only where its note allows. Send the text between the fences as it stands.

```text
【TITLE】 [FILM · PART · SCENE]

【FORMAT】 2D hand-drawn anime, drawn frame by frame. [N] cuts, hard cuts only, only at the times written. [D] seconds, ending exactly at [D] s. 16:9, 24 frames a second. [Spoken in LANGUAGE | No dialogue]. Native sound: voices and effects, no music. No title card, no text.

【REFERENCES】 [N] reference images, for designs and look only.
<<<image_1>>> = [PLACE], the master for style and light. Take: the structure of the place, [its fixed pieces], the light [source, colour, the shapes it throws], and how the whole picture is drawn (line, flat fills, colour). Do not take: its framing as a fixed layout. Every layout is this same place in this same light, seen from a new position.
<<<image_2>>> = [NAME]'s turnaround, three views. Take: face, eyes, hair, [accessories], costume, proportions, exactly. Do not take: the white background, the neutral light, the sheet's poses.
<<<image_3>>> = [NAME]'s turnaround, three views. Take / do not take as above.
<<<image_4>>> = props sheet. Take: what each object looks like ([list]). Do not take: the arrangement or the white background. [Only these objects appear: ...]
[<<<image_5>>> = ...]
What no image shows ([the walls behind them, the doors, every pose, every state change]) is drawn from the words below.

【SCENE INTENT】 [Two or three sentences: who wants what, what changes, what the audience must understand or feel by the last drawing.]

【STYLE】 Every frame is a finished colour drawing from a Japanese TV anime, in <<<image_1>>>'s way of drawing. Line: [thin, even, never changing weight; closed outlines; COLOUR in this light, never pure black]. Fills: flat cel colour, one lit colour and one hard-edged shadow colour for each colour[, LIGHT as a third, brighter value]. Shadows are a few large flat shapes. Faces simple and clean; hair in large flat locks with few strand lines. Backgrounds simpler than the characters: flat painted shapes. Live line: retraced every drawing with a faint boil, the weight unchanged. Clean colour, no noise or grain. The characters' designs are as in their turnarounds; their drawing style is the background's: one picture. Never 3D, CG, thick paint or photoreal.

【RULES IN EVERY FRAME】
1 One of each: every character and every prop appears once in a drawing. A reflection is a mirror image of the same design.
2 Bodies: every character always has one head, two arms and two legs, joined in order, from any side.
3 Contact: two people may touch or overlap, but outlines never cross; a hand on a hand is two separate shapes, fingers resting on the surface.
4 Hands: five fingers, one thumb and four fingers, the same count in every drawing; a held object and the hand are two shapes, fingers wrapped round it.
5 Props: one of each, whole, as in their sheet; they move only along the action's path and stay where they are put until picked up.
6 Designs: faces, hair, colours, costumes and accessories as in the turnarounds in every cut; only the state changes written below happen.
7 Cuts: hard cuts only, no dissolves or fades. The first drawing of a cut is already finished and on model.
8 Space: the place's layout is fixed (see BACKGROUND AND SPACE); a new layout is the same place seen from a new position, with lines meeting in perspective and sizes unchanged.
9 No text, subtitles, logos or watermarks anywhere; the writing and corner marks in the reference images are not drawn.

【CHARACTERS】
[NAME]: [one line of character as behaviour: how they move, where feeling shows first (fingers, eyes, mouth), how they talk].
LOCK [NAME]: 1 [face: shape, eyes and their colour and pupil shape, brows, marks]. 2 [hair: colour, cut, length, what is in it]. 3 [accessories]. 4 [costume, each piece with its colour], nothing added, nothing missing. 5 [build and proportions]. 6 State by cut: [from cut N ...; wounds, make-up, damage, what is in which hand]. 7 Expressions may push off model for two or three drawings, then return to the design. The turnaround is more exact than these words.
[Repeat for each character.]

【BACKGROUND AND SPACE】 Left and right are the frame's left and right; (a,b) is a% of the frame's width from the left and b% of its height from the top. [The place, its fixed geography, which way things face, where the light comes from, where each character is and stays, where each bag or prop sits, which hand holds what.]
[THE ___ LAYOUT: from where, facing which way, who is left and who is right, where the light falls. Define each recurring layout once here; cuts call it by name.]

【PROPS AND STATE】 [Each object, whose it is, its state now, and when that changes.]

【COLOUR KEY】 [Palette as named colours.] One light: [source, side, colour]. Lit side: [colour shift, rim tone]. Shadow: [warm dark colours, never black]. [If backlit: the figures facing away from the light are filled in shadow colour, faces still readable, and only the edges facing the light and whatever reaches into the light change to lit colours, with a hard edge.] Light and shadow are hard-edged flat shapes. Each cut has one brightest point. [If the light moves: what passes, how often, how fast.]
Influences, each with its purpose: [grammar only: staging, timing, acting, layout. No titles named.]

【LAYOUT AND TIMING】 What moves are drawings. Most cuts are held layouts[, shaking one pixel with the PLACE]. Moves happen only where written, and only moves 2D animation can make: the whole drawing slides or tilts; a short pan of the background, redrawn every drawing; layers sliding at different speeds; a layer drawn soft as flat colour shapes, the sharp layer changing from one layer to another. [BACKGROUND ANIMATION, only where a cut's MOVE names it: the place turns around a character who stays in the frame; the whole background ([its pieces]) is redrawn by hand every drawing, on ones, its perspective changing drawing by drawing; fast at first, easing to a stop; the character on model throughout. Never a 3D or CG model of the place.] [For action: Impact grammar: two tight anticipation poses before a strike, then explosive spacing. SMEAR: a limb off model for one or two drawings, snapping back at contact. STRETCH: a smear pulled long along the arc. DRYBRUSH: a jagged wedge of opaque colour. IMPACT FRAMES: drawings in pitch black, white and one accent colour only, hard flat shapes and speed lines radiating from the impact, then full colour snaps back. HITSTOP, only at the HIT: the drawing holds on the contact, impact frames follow, colour snaps back, the drawing shakes twice, smaller the second time, and holds.]

【ANIMATION MODE】 Hand-drawn, frame by frame: key poses first, then inbetweens; every frame a whole new drawing. Full-limited: [NAME] on twos, quick and sharp; [NAME] on threes, small and half a beat late; fast action on ones with one or two smear drawings. Never smooth and floating like AI: a little stepped rather than too smooth. Every movement travels on an arc, with anticipation and a held breath before it, a snap into the next pose, overshoot and settle, follow-through and overlap; drawings close together near the key poses, far apart between. The whole body acts: shoulders, hands, fingers, toes. Drag: [hair X drawings behind the head, swinging back once or twice; accessory Y two drawings behind]. Moving holds: the body still, only hair, cloth and light moving. Mouths: five or six simple shapes on the spoken vowels; eyes and brows change first, the mouth two or three drawings later; no mouth movement without words. Blinks are few, each with a reason. Breath only where written.

【UNBROKEN ACTION】 Each action is the result of the one before and the cause of the next. A cut changes the layout, not the time: the first drawing of a cut is mid-action, and the last leaves an action unfinished. Only a written hold stops. A thought comes first: the cause, then the eyes, then the head, then the body; eyes always have a target. When one character touches or speaks, the other's body answers. [Gaze rules, said once: who looks at whom, when, and where their eyes meet.]

【VOICE DNA】
[NAME]: [language, age in the voice, pitch, pace, texture, how feeling leaks]. Copied unchanged from the voice bible.

【AUDIO DESIGN】 No background music. Immersive environmental sound design only. [The place's sound: what is heard, from which side and how near; each source; what is silent on purpose; the shape across the sequence.]

【OPENING LAYOUT】 The first drawing is already cut 1: [what fills the frame, where each thing sits, the action already under way].

【CUTS】
CUT 1 (0.0–[x.x] s) | [short title]
ENTER: [the action already under way in the first drawing]
LAYOUT: [named layout, or what fills the frame, positions as (a,b), horizon line height; brightest point; darkest point]
STAGING: [where each character and prop is; who faces whom; entrances and exits]
LIGHT: [what the light does in this cut]
WANTS: [NAME] wants [...]; [NAME] wants [...].
EMOTION: [NAME] [feeling] (weak | medium | strong | strongest, hidden or shown); [NAME] [...].
ACTING:
[a.a–b.b] s ([on ones | on twos | on threes]): because [cause], [action, with the hands as mechanics: which hand, which fingers, what touches what]. [Line placed on the action.]
[b.b–c.c] s (hold [N] frames): [what holds; what still moves].
DIALOGUE: [NAME] at [s]: 「[exact words]」 ([delivery within the voice DNA]) | none
SFX: [each sound, its source, its moment, how near]
STATE OUT: [the unfinished action the cut leaves on, and how everything stands: positions, props, state]
MOVE: [held | the 2D move, from LAYOUT AND TIMING]

CUT 2 ([x.x]–[y.y] s) | ...

【PERFORMANCE ARC】 [NAME]: [start → turn → end, as poses and expressions that can be drawn].

【STRUCTURAL LOGIC】 [Only where it applies: the motif, the repeated layout, the rule broken once on purpose.]

【ANIMATION LOCKS】 Volume and weight; nothing passes through anything; five fingers. [Hair, cloth and accessories drag as written]. Whatever the place does (shake, braking, wind) passes into props, hair and bodies. Dropped things bounce once and settle; soft surfaces give. On model in every drawing; no morphing between drawings; no motion blur, no glow, no flare.

【AUDIO LOCKS】 Lip sync to the exact words only, each line spoken once, by its named speaker only. These words only, verbatim, in [LANGUAGE]: 「[line]」 ([NAME], [s]) 「[line]」 ([NAME], [s]) ... No other words. Breaths and laughs are sounds, not syllables. No music, no narrator, no sound without a source.

【CONTINUITY LOCKS】
POSITIVE: [designs and colours as the turnarounds; the state changes and when they happen; where everything sits; the light's side and colour; screen direction].
NEGATIVE: two of one character, or two of one prop; bodies crossing or merging; extra, missing or fused fingers; props appearing, vanishing or doubling; changes to faces, hair or costume except as written; white backgrounds or sheets from the reference images; dissolves; a look out at the viewer; 3D, CG or photoreal rendering; text, subtitles or logos; [what this sequence in particular must not do].

【GENERATION PRIORITY ORDER】
1 [The 2D style and every character on model]
2 [The place and its one light]
3 [Acting and timing: the beats, holds and cuts at their times]
4 [Layout and staging]
5 [Colour key]
6 [Sound and lip sync]

【FINAL STATE】 [The feeling the last drawing leaves, in one or two sentences: what the audience carries into the next cut.]
```

## A shorter prompt for a single insert

For a 3 to 5 s insert, keep this order and drop the rest:
1. FORMAT
2. REFERENCES
3. STYLE
4. RULES IN EVERY FRAME
5. the CHARACTERS LOCK lines for whoever is in it
6. ANIMATION MODE
7. AUDIO DESIGN
8. one CUT
9. AUDIO LOCKS
10. CONTINUITY LOCKS
