# AI Film: films made with video generation models

Films whose picture comes from generation models (Seedance, MAGI-2, Kling, Cinema Studio, MiniMax, Wan and others). Treat the models as a camera crew that cannot hear you twice the same way: what makes a good AI film is the paperwork around them. Lock the look and the references before generating any video, keep every prompt, show the author everything before a credit is spent, and keep sound, text and finishing in our own hands.

Contents: 1 Tools and the route · 2 Workflow and the approval package · 3a The author's templates · 3 Prompting · 3b References · 4 Continuity · 5 Review: the critics' standard · 6 Edit · 7 Sound · 8 Finish, free fixes and credits · 9 Honesty and rights · 10 Folder layout · 11 The three films and what each taught

The films this page was learned on: **The Weight of Heaven** (live action, Seedance 2.5, on hold at cut 32), **TWELVE** (live action, a challenge film, completed 1 December 2026) and **The D-Word: Employee of Eternity** (2D cel animation, final v4 of 2 December 2026). Their full lessons, with file pointers, are in `ai-film-weight-of-heaven.md`, `ai-film-twelve.md` and `ai-film-d-word.md` (§11). Read this page first, then the case file closest to the new film.

## 1. Tools in this environment

- **Higgsfield MCP** (`mcp__Higgsfield__*`): `models_explore` (list/get/recommend; always `get` a model before using it, parameters change), `generate_image` / `generate_image_batch` (keyframes, character sheets, plates), `generate_video` / `generate_video_batch`, `jobs_wait`, `show_generations` / `show_generation_by_ids`, `estimate_video_cost` / `estimate_image_cost`, `balance`, `transactions`, `media_upload` + `media_confirm` (own stills as references), reference elements (consistent characters and objects), `upscale_video`, `reframe` (16:9 to 9:16), `video_deflicker`, `sync_so` (lip-sync to our own voice track), `voice_change`, `separate_stems`, `generate_audio` (Seed Audio voices). Read `get_preset_instructions` / the workflow instructions before a multi-step video job and before character sheets.
- Video models offered (check `models_explore list type=video` for the current set): Seedance 2.0 / 2.0 Mini / 2.5 / 2.5 Flash (start and end frames, image, video and audio references; 2.5 has a draft mode and extension), Kling 3.0 / 3.0 Omni / 4.0 / 4.0 Flash (elements for consistent characters, multi-shot), Cinema Studio 3.0 / 4.0 (genre, camera model, up to 4K), MiniMax H3 / H3 Max, Wan 2.6, Grok Video 1.5, FLUX 3 Video and Video Edit, Kling Omni Edit. Utility: Topaz, Bytedance Video Upscale, Reframe, Video Background Remover, Deflicker, Sync Lipsync.
- **MAGI-2** (`magi_2`, Sand AI, on Higgsfield): 4 to 30 s at 1080p only (2206×946 at 21:9, 1920×1080 at 16:9), 25 frames a second, with sound; 75 credits for 30 s; refused jobs uncharged. Five ways in: a **first frame** (holds the approved picture and a fixed camera, does one small action on time: the still-first method), **first and last frame** (does the one difference, in order; whatever is the same in both stays frozen), **reference images** (composes from sheets and places; held lines word for word in The D-Word and TWELVE), a **video reference** (a remake, never an upscale: it drifts and invents shots after about 18 s and keeps the reference's faults; 30 s at most), an **audio reference** (holds a voice; say it is the voice only). Takes with speech go to 24 fps by dropping frames (`fps=24`); wordless takes may play frame for frame, 4 % longer. Its content filter reads every word, Voice DNA included. How this studio uses it, with the call, the prompt rules, the frame-0 placement check and the mistakes: `ai-film/MAGI2.md`, and the cross-film table at the end of `ai-film-twelve.md`. Read both before the first MAGI-2 take of any film.
- **Reference libraries**: StillsLab (stillslab.com galleries of film frames) and the FrameThrower connector (`mcp__Framethrower__*`: film, animation and commercials libraries). For study only, never attached to a generation: `research.md` says how to use both, and the composition lists.
- **Local**: ffmpeg for the edit and finish, `scripts/contact_sheet.py` for reviewing takes, the sound pipeline in `sound.md` (score in code, Stable Audio effects, earshot), `scripts/canvas_render.js` for titles and captions, Whisper (through `transformers`, no key) for word checks of every take.

**Credits are the author's money.** Quote with `estimate_video_cost` before any take and say the total; draft tiers find the prompt. Never spend free or unlimited allowances without the author's say-so (the tools ask; pass the answer back).

### The route as practised (November–December 2026)

- **Seedance 2.5 on fal** first (The Weight of Heaven): about USD 0.22 a second; a 25 s take was USD 5.51. On 29 November the fal account answered "User is locked. Reason: Exhausted balance"; nothing was retried or switched until the author typed "Now use higgsfield instead".
- **Seedance 2.5 on Higgsfield** since then: `seedance_2_5`, mode `omni_reference`, 480p draft, 21:9, sound on, reference images as `image_references`; the same prompt and images returned the same kind of take. Quotes run below what the balance falls by (three takes quoted 117 credits, balance down 185, and it moved between readings when nothing was sent): **plan on about 4.7 credits a second** and tell the author the quote and the balance readings both. After a worker restart, `show_generations` with `only_completed: false` shows which jobs were really sent, so nothing is sent twice. Seedance 2.5 720p cost 210 credits for TWELVE's take 6.
- **MAGI-2** at 1080p (the author: "Use Magi 2..1080", the only model the never-1080p rule was lifted for): 12.5 credits for 5 s, 75 for a 30 s take; refused jobs are not charged. First frame (`start_image`, optional `end_image`) or reference images, not both.
- **Stills**: Seedream 5.0 Pro (`seedream_v5_pro`, 21:9, 2K, 2.5 credits each) held a ship's design from one view of its sheet; its edit mode changed the one thing asked but re-toned the whole picture.
- **The author's CapCut takes**: for TWELVE and The D-Word the author generated most takes themselves in CapCut, on CapCut's free credits, from the packages written here, and sent them in. This session takes them in, paints out the CapCut mark and fixes them for free; MAGI-2 redraws only what CapCut got wrong. Credit it on screen (§8).
- **Content filters**: TWELVE's take 4 was refused four times (MAGI-2 twice, Seedance 2.5 720p twice, the second without the hand image) and never made. A refused job is not charged; do not rephrase around a filter to sneak a subject through: tell the author and let them decide.
- **The author's Gemini key** (Lyria music, Gemini TTS, listening and watching checks) is billed to them and has a monthly spending cap (an HTTP 429 on 28 November was a temporary throttle). Measure locally first; keep a model's ears or eyes for what cannot be measured; one forced-choice question with a good and a bad control; never retry after a cap message. Say in the record when a check was not made.
- **Google Drive connector**: refuses any upload over about 4.2 MB (about 3.1 MB of file; re-save 4K JPEGs at quality 90–92). Downloads are not capped: a link-shared file comes down from `https://drive.usercontent.google.com/download?id=<file id>&export=download&confirm=t`; try that before saying a Drive file cannot be fetched. Every connector call asks the author unless the session is in Auto mode: say so in one line before a batch.

## 2. Workflow

1. **Treatment and decisions** (`design/TREATMENT.md`, `design/DECISIONS.md`, a film bible): logline, length, aspect ratio (16:9, 2.39:1 letterboxed, or 9:16 for Shorts), the look in words (palette, lens, film stock or grade, era, lighting; for 2D: line, fill, colour key, timing), the characters, what the film never shows, and the films named as references for each part (TWELVE: "Athena for the police part / Get Out for Daniel's part ... Then use prisoner"). The author approves before anything is generated.
2. **Shot or take plan** (`design/SHOTS.md` or a take plan): one row per take or shot. Live action: shots of 3 to 10 s, one clear action each. A dialogue film can plan takes of about 30 s, each a short scene with its lines numbered (The D-Word: fourteen takes of about 30 s, a line book numbered L01–L62). Columns: shot, length, framing, move, action, lines, sound, transition, continuity, model, prompt file, chosen take, why.
3. **Reference images, before any video** (the author's templates, §3a): a **character sheet** per character from the author's reference photo or art; an **environment reference** per location; a **prop reference** per recurring story object. One candidate each, shown first (§2 approval). Save the filled prompt and the chosen job id in `prompts/refs/`. Clean labels and stray text off any sheet before it goes to a model (`ai-film/d-word/tools/clean_sheet_labels.py`). Upload the cleaned sheets to the author's Drive folder when they ask (connector limits in §1).
4. **Free previs**: boards and an animatic per sequence (The Weight of Heaven's `tools/board_q*.py`, `animatic_q*.py`) to settle staging, physics and timing before money is spent. Never attached to a generation.
5. **Prompts**: one **auteur video prompt** per sequence or take in `prompts/<SEQ>.md` (§3a), with its references, model, parameters, the per-take reference frames from StillsLab and FrameThrower (§3b), a check against the critics' standard (§5) and a take log beneath it.
6. **The approval package, then one take** (below). Log each job ID, quote, balance before and after, and verdict in the prompt file as it lands, and the running spend in `STATUS.md`.
7. **Review and select** (§5), **edit** (§6), **sound** (§7), **finish** (§8), **deliver** with `README.md` and `STATUS.md` written; keep `LESSONS.md` as a running table while the film is made (§11).

### The approval package (before every paid generation)

The author's words, 25 November 2026: "you have to show me everything till I approve it", "No only one candidate", "We are not generate to 1080p". On 1 December: "Never assume again".

1. **Show everything, then end the turn**: the board and animatic, the references in `@Image` order, the exact prompt that will be sent (the author's own AUTEUR template, every section in order, not a shortened or block-out format), the model and parameters, and the cost in credits (quote and planning rate). Generate nothing until the author says go. An approval covers only the package that was shown.
2. **One candidate** per reference or take. Video at 480p draft and never completed to 1080p, except MAGI-2.
3. **Never assume.** Check every part of a paid call against the author's exact words; where any part is your own reading (which take, how many runs, what the run is for), ask one short question about that part. Another person's plan (a third party's generation pack) does not change the author's method, and a tap on an option you wrote is thinner consent than the author's typed words: keep new kinds of spending out of "Recommended" options.
4. **Free fixes before paid ones.** Never pay a model for what can be fixed here for free: grade, colour, red drained, a ghost patch, marks and watermarks, cards, joins, counters and signs redrawn. Paid runs are for what must be drawn again and cannot be painted (a wrong photograph in someone's hands). "Use your edit" means the free edit here, never a paid model's edit mode (30 November). TWELVE's mistake: take 1 re-run on MAGI-2 for 75 credits to fix a coat, cards and grade that were already fixed for free; the author: "Wait why are you doing this isn't it something you can color grade for free!?".
5. **Free previs first, image references only.** Test staging and timing in boards and animatics; never attach the previs video to a take (26 November: a take made with the previs attached copied its crude framing and flat light; "Pls don't do that again", "Only use image references").
6. **Test the untried in a short take.** Anything the model has not yet done on this production goes alone into a 4–6 s take first (about a dollar). Keep the number of reference images to what has held (four to seven on The Weight of Heaven; a 25 s take with eight references, a first frame, lamplight, low cameras and a travelling shot came back with every line replaced by one sentence nobody wrote). Listing a risk to the author is not removing it.
7. **Keep the model's sound on** (a take silenced on our own call had to be bought again); it is a guide track and sometimes the voices (§7).
8. **Read the prompt against the template file itself**, section by section, for what each section is for: FINAL STATE is one or two sentences of the feeling the audience carries into the next cut, never the last picture (about thirty prompts in a row got this wrong before the author asked "Are you still using this my prompt!?").
9. **First-frame stills only for a wide or aerial shot** whose problem is where the camera stands (a still with the subject already in it, composed for that camera; then the prompt describes the still as it came back). For people, generate from the approved references: a take copies a first frame's light whole, and a hand-cut-out figure on black comes back pasted ("But why didn't you [use] the reference instead!? Cause this looks bad"). Never slip shot stills into a reference list (TWELVE, 30 November: "Did I ask for stills").
10. **When a take comes back**: transcribe its words with more than one model (Whisper locally) before judging the picture; watch it playing at full size through each action, not only frames a second apart; report what it looks like, not only what measured well; report a failed take plainly with what it cost.

## 3a. The author's templates (use these)

`assets/ai-film/` holds the author's own prompt templates. Use them as written; fill every bracket from the film bible and the scene; never pad them with generic prose.

| Template | For | Output |
| --- | --- | --- |
| `environment-reference.md` | A location's master reference: identity, spatial geography, architecture, materials, production design, colour identity, light, camera/optics, composition, atmosphere, realism, continuity and negative locks | One wide or medium-wide eye-level still that later wides, mediums, close-ups, reverses, entrances and exits can all be generated from |
| `character-sheet.md` | A three-panel character sheet from the author's reference image: front full body (head omitted), rear full body (scale-locked to the front), three-quarter face close-up, on #808080 | The character's identity and wardrobe reference |
| `prop-reference.md` | One exact object in four views (hero 3/4, front, side, back, optional detail) on #808080, with material, colour, wear, identity markers, components, scale, state and physics locks | The prop's identity reference |
| `auteur-video-prompt.md` | One generated sequence: title, references, mode/duration/shot count/2.35:1, scene intent, global locks (identity with explicit wardrobe override, location, props and temporal state), movie colour (influences with purpose, camera package), immutable voice DNA, audio design, first-frame anchor, shot by shot (TIME, CAM, BLOCK, ACT, DIALOGUE/V.O., SFX, STATE OUT), performance arc, thematic logic, physics, audio and continuity locks (POSITIVE / NEGATIVE), generation priority order, final state | The video generation prompt |
| `auteur-video-prompt-2d.md` | The same sequence prompt for 2D cel animation: the same sections in the same order, written in 2D terms (model sheet, layout, painted background, colour key, cuts, timing on twos, animation locks), with no live-action, 3D, camera, lens or film words | The video generation prompt for a 2D animated film |

- **References in plain syntax**: `@Image 1`, `@Image 2`, `@Video 1` — never markdown links. Pass the files to the model's reference slots (`image_references`, `video_references`; the start frame also as `start_image` when the shot must open on it) in the same order as their numbers, and list what each number is under the prompt's title.
- **The film bible**: the environment and prop templates were written for *YELLOW* and carry its locks — palette (muted yellow, softened lime, warm cream, desaturated olive, restrained amber, warm-neutral blacks; felt, never neon, never teal-and-orange), soft low-contrast motivated light, ARRI Alexa XT, 2.35:1, restrained 1.5× anamorphic, Cooke Speed Panchro-inspired rendering. For another film, keep the structure and swap those blocks for that film's bible, recorded in its DECISIONS.
- **2D films** (the author, 1 December 2026: "This is not 3D. This thing is 2D. So we will use 2D terms, not 3D terms, not 3D or camera and film terms in this"): use `auteur-video-prompt-2d.md`. Framing is said by what fills the frame and where the horizon line sits; Camera package becomes Layout and timing, MOVIE COLOR becomes Colour key, [CAM] becomes [LAYOUT], shots become cuts, PHYSICS LOCKS becomes Animation locks. The live-action light and lens measurements of §5 do not carry over as written.
- **2.35:1**: the video models render 21:9 (2.33:1) at most (Seedance 2.0/2.5, Kling 4.0, Cinema Studio 3.0/4.0 and MiniMax H3 offer 21:9). Generate at 21:9 and matte to 2.35:1 in the finish (1920×817 picture, or bars inside a 1920×1080 frame); compose with the matte in mind.
- **Voice DNA is immutable** and **wardrobe overrides are explicit**: copy a character's voice paragraph unchanged into every sequence; if they wear something other than their sheet, say exactly what replaces it.
- **STATE OUT** of the last shot of one sequence is the **first-frame anchor** of the next.
- Image models for the sheets: ask `models_explore` (`action: recommend`, `type: image`, `input: image`) for one that holds identity from a reference; upload the author's reference with `media_upload` first; quote cost and wait for the author's yes.

## 3. Prompting (single inserts and general rules)

The auteur prompt (§3a) is the standard for every sequence. For a single insert or a b-roll clip, write a short prompt in the same order every time, so shots read as one film:

```
[subject and who they are] [the one action, as it unfolds over the clip]
[setting, time of day, weather]
[camera: shot size, lens, height, the move and its speed]
[light: key, direction, quality, practicals]
[look string — identical in every prompt of the film]
[sound cue, only if the model generates audio and you intend to keep it]
```

- **One action per clip**, described over time ("she lifts the cup, pauses, sets it down untouched"), not a list of events.
- **Camera language** the models understand: locked-off, slow push in (dolly in), pull out, truck left/right, pedestal up/down, crane up, orbit left/right, handheld, Steadicam follow, whip pan, rack focus from X to Y, low angle, high angle, top-down, over-the-shoulder, extreme close-up, close-up, medium, wide, extreme wide; lens in mm (24 mm wide, 50 mm natural, 85 mm portrait, 135 mm compressed). Give the move a direction, a speed and an end point.
- **The look string** is a fixed sentence appended to every prompt (for example: "35 mm film, Kodak Vision3 500T, soft halation, muted teal and amber, shallow depth of field"). Changing it mid-film breaks the film.
- **Start and end frames** give the strongest control (but see §2 rule 9 on first-frame stills): use the last frame of one clip as the start frame of the next for continuous action. A start-frame opening lingers (6.7 s asked 5.7) and is matched in look, not pixel: give it nothing to do, trim it, register the join on matched features, and never reopen a sequence on the previous one's last shot.
- **Say what is seen, not only what must not happen.** Keep the template's NEGATIVE locks, but do not rely on them ("No speech", "no drone", "his head up off the ground" all failed on The Weight of Heaven): write actions and limits as pictures ("we see only the back of his head, his left ear and the line of his cheek", "a hand's breadth above the paper; the palm never comes lower").
- **No on-screen text from the model.** Models misspell; titles, captions and signs that must read go on afterwards (§8).
- **Never name lighting gear** ("softbox", "key light on a stand"): models draw the equipment. Describe the light as it falls on the subject ("soft window light from the left, warm on her cheek, the far side in shadow"), and give every light a source the audience understands (§3b, light belongs to the location).
- **Don't add extras** (falling dust, shudders, crowds tripping) to a prompt for a model that overdoes what it is asked.
- **The screenplay is not law.** Before packaging, ask of every action and line whether it reads well at this scale and whether each line still has what it answers; cut falls and stumbles, rows of extras and a man reciting from a doorway, and say what was changed in the package (the author, 27 November: "Remove what is not good. You are smart"; "Look at Dune's own screenplay, look at Dune's own frames"). A sequence can be a montage with voices heard off-screen.
- Describe a reference look in words; never feed another person's frame or face in as a reference.
- Length is not the problem; vagueness is. A long auteur prompt where every line names this film's people, places, objects, light and sound holds; generic or poetic prose drifts. Write in the user's language.
- **The rules learned take by take** (timing, staging, scale, performance, text and props, sound in takes, model quirks) are in `ai-film-weight-of-heaven.md`; MAGI-2's own prompt rules are in `ai-film/MAGI2.md`.

**Seedance in practice** (from MengTo's digital-twin and making-of work, and The Weight of Heaven): pass the start still both as `start_image` and as an image reference; **draft at 480p**; for faces, 85 mm at eye level for close shots and 50–65 mm for mediums, with a very slow push-in, a slow lateral slide or a locked-off camera. Seedance re-voices an audio reference, so it cannot hold an external voice-over's timing: lip-sync our own track afterwards (`sync_so`) or cut away. Do not switch models mid-film without the author's say-so.

Take log beneath each prompt (`prompts/Q04.md`, after the auteur prompt):

```markdown
# Q04 — Kitchen, dawn: she finds the phone (12 s, 3 shots)
Model: seedance_2_5 omni_reference · 21:9 · 480p draft · 12 s · @Image 1 refs/CHAR_amara.png · @Image 2 refs/ENV_kitchen.png · @Image 3 refs/PROP_phone.png
Prompt: (the auteur video prompt above)
Approved: "Go" (date), quote 36 credits
Takes:
- t1 job 1a2b… quote 36, balance 2,505 → 2,452 — hand warps at 3 s; lines word for word (Whisper small + medium). Kept 0–8 s.
```

## 3b. References in a package

Each take's package names the films it learns from and, per shot, the reference frames studied (StillsLab galleries, FrameThrower frames, a composition from the composition lists), with links recorded in `design/REFERENCES_*.md`. These frames are for study only: never attached to a generation, never committed. How to find and record them: `research.md` (StillsLab, FrameThrower, composition lists, studying a reference video). How each of the three films used them: the case files (§11).

Every package keeps two lists apart:

1. **References, in this order**: what is attached as `@Image N`: the film's own sheets, plates and earlier frames. Images only (an attached previs video made the model copy its grey block-out; The Weight of Heaven, lesson 38).
2. **Inspiration for each cut (study only, never attached)**: frames from other films, with their links; in a table per cut (The D-Word's `| Cut | StillsLab | FrameThrower (animation library) |`, The Weight of Heaven's "What recurs in his frames | In Qnn").

- **Study before the board**, and say in the package what was looked at (the author once asked "Did you search stills ... for inspiration!?" and the answer was no; WoH lesson 103). A summary of a look is not a look: study again for each package.
- **The Influences line** in each prompt names each film with what it lends, and ends "Grammar, never imitation."
- **A composition per shot**, named on purpose from the composition lists (`research.md`) and said in picture terms in [CAM] and [BLOCK]: "on the left third, looking into the empty right of the frame". A person in every shot, or a written reason for none; each wide's horizon height written; parallels planned across packages. The model drifts to the symmetrical frame its reference suggests: if off-centre matters, draw it and attach it (WoH lesson 108). Never use the lists to re-frame existing shots.
- **Before showing a take**, put its frames beside the frames it claims to follow (WoH lesson 40).
- **New influences from the author replace the old** (TWELVE, 1 December: Cameron, Cuarón and Sicario out when the author named Athena, Get Out and Prisoners).
- **Name the director's frame the take must stand beside** (The Weight of Heaven: Denis Villeneuve for the camera, James Cameron for the storytelling, Dune for scale and sound) and judge the picture against it before showing it.
- **Light belongs to the location** (TWELVE, from a text on Roger Deakins' *Prisoners* the author pasted, 1 December 2026): every light has a source the audience understands and each place its own; ordinary things are shot as seriously as the plot; the place of safety stays warm; darkness keeps the information (name the few things that must be read and light them on purpose).
- **Research a named reference's real making before building.** An Arcane music sequence is a scene chosen and storyboarded for its song, with pictures made for it; it is not a beat recut of old shots (27 November).
- **No substitute for a named reference.** When the author names what something should be like and the tools at hand make a different kind of thing, say what the real thing needs and its price; do not build a stand-in.

## 4. Continuity

- Lock characters with their approved character sheet (and, where the model supports them, reference elements: Kling elements, Higgsfield reference elements), locations with their environment reference, recurring objects with their prop reference — cited as @Image N in every sequence they appear in.
- Same wardrobe, same props, same time-of-day words across a scene: the GLOBAL LOCKS and CONTINUITY LOCKS blocks of the auteur prompt carry them; keep a continuity line per scene in `SHOTS.md` so every sequence copies the same words.
- A **geography line** in every package: what is on each wall, who stands where, each shot's screen direction.
- Chain clips through shared frames (end frame → next start frame) where action continues across a cut.
- Grade every select to the same look in the finish rather than hoping the model matched it (TWELVE's four grade presets, §8).

## 5. Review and selects: the critics' standard

- Pull a contact sheet of every take (`python3 scripts/contact_sheet.py take.mp4 sheet.jpg --n 8`) and watch the full clip at speed. Check hands, faces and eyes, physics (liquids, cloth, collisions), morphing, flicker, accidental text, and whether the move ends where the cut needs it. Usable portions count: a 6 s clip with 3 good seconds is a select.
- **Machine tells** to look for in every take before cutting: writing that redraws itself or reads as Latin capitals, props that appear and vanish, one repeated frame in every four, hair or coat or face changing inside a shot, over-acted mouths and brows, a far figure without a head.
- **A wide must not look like a toy** (30 November: "how do that look cinematic at all? ... as if it is just toy"): put a wide beside the last frame of the scene before and the director's frames, and ask what is in front of what. A stage seen from the stalls (square on, far back, centred, a row of small figures) is not ready, however well it measures.

**The critics' standard** (The Weight of Heaven, 28 November 2026: three critics on light, composition and direction scored two scenes 3.5 to 5 of 10 against Villeneuve's films; the author: "And pls learn all of this critics cause we will use it in all future scenes"). Most faults had been written into our own prompts, so the take gave what was asked.

- **Light**: one light plan per scene, written before its first shot is prompted and stated the same way in every prompt and reference of that scene. A face lit by one source from the side its eyes go to, never like a portrait sitting. A face in a dark room about five stops under the sky seen through the opening; white costume a stop under the face; a back against the sky is a silhouette; the same hour in every take of a scene; sky rolls off softly; black neither zero nor grey; grain over everything.
- **Frame**: every scene has one frame with size, and it is the scene's longest shot (camera low and far, square to the main wall or on the room's axis, architecture running out of the top, the figure a fifth of the frame or less, held five seconds or more). Nobody looks into the lens or turns out to the camera; listeners in profile or from behind a shoulder. The one who reveals a thing stands beside it, not in the middle of it. No frontal figure centred on black. A close shot has a place in it and sits off the centre line. Camera locked or barely moving, horizon level.
- **Staging and continuity**: the geography line; one coat, one head of hair, one face per person per scene; each shot one action with an end, nobody standing on a mark; the thing the scene is about is seen lit at least once.
- **Cut**: no shot under about 1.25 s unless it is half of a cut on action; no framing used twice; the wide longest; a match cut is measured (eye position and head tilt) or not called a match; with the sound off each picture must still tell its part.
- **How to use it**: design every new package against it and include the check in the package. **Never re-cut existing scenes on it**: a re-cut on the critics' "free fixes" read to the author as "so rushed as if it's a trailer ... full of cuts", and the old cut was restored. On an existing cut the critics justify invisible work only (a grade, a sound fix, something the author asked to be gone); any change to lengths, order, speed or where a line is heard is shown as a separate version beside the untouched one.

**Before a fix goes in or a cut goes out**:

- **Check the design before removing** what a reviewer calls an artefact: the "stilts" two critics wanted painted out were the flying boat's landing skids on its approved sheet; mend what makes it read wrongly (height, shadow, scale), not the thing.
- **Verify every edit enlarged**: the cut-out or mask alone, the changed area at several moments, two frames differenced to see which way a laid-in thing travels; look at what a tracker found before using its number. When the author asks for something to be gone, cut on the last frame that shows none of it and confirm on the finished file.
- **Hands at the cut's framing**: a hands sheet (every prominent hand at its tightest framing, at the start and end of each move); a hand with no arm leading into it reads as placed.
- **A fresh reviewer after fixes** (one who has seen neither the first version nor the first reviews): fixes leave their own marks (a halo from a soft grade box, a blur that made a landscape a miniature, a glow that never changed). Grade through a key that follows the thing; fill the least that hides a fault; nothing laid in stays constant for a whole shot.
- Give reviewers only frames, the clip and the reference frames it must stand beside, not your opinion; ask for pixel areas and frame numbers and for what editing cannot fix. The lower score counts.

## 6. Edit

- Keep an edit list (`edit/edit.json` or `edit/cut_*.json`: clip path, in, out, transition, cards, notes) and build the cut with ffmpeg from it, so the edit is repeatable: conform every clip first (`fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p`), then trim/concat. Number cuts (The Weight of Heaven's `tools/combine_film_v*.py`, cut 32 at the hold).
- **Scenes play whole and direct**: each take's shots at their own length and speed, people speaking on camera, in order, like the council scene the author loves ("so natural, so direct"). Do not chop paid takes into fragments, lay lines off-screen over other pictures, slow shots down, mirror or re-frame them for reviewers. When a take of the speaker saying a line exists, show the speaker. When the author says they prefer "the old version", restore it exactly first.
- **Transitions are cuts**: join scenes through a shared image with a straight match cut, the object registered in the same place on both sides (26 November: "The transition of the cups should be a cut... Put the positions of the cup in the same place"). No dissolve, no fade to black, no black title card; a time or place super sits on the new scene's establishing wide, on a dark plain part of the frame.
- **A "music montage" is the normal edit with music carried over it**: the music enters softly under the end of the scene before, rises slowly, and carries on under dialogue; never beat-cut, sped-up or zoomed recuts of old shots ("Ahhh this is bad... This isn't what I mean by montage"). Levels in `sound.md`.
- Solve joins between places with footage that already exists (open the new place on its wide) before proposing a new generation; after a failed take, first see what the edit can make of the clips already paid for.
- Generated clips often start and end slow: trim the first and last half second where the cut allows.
- Vertical versions: re-generate with `aspect_ratio: "9:16"` for hero shots, use the Reframe model, or crop with a keyed pan (`crop=ih*9/16:ih:x='…'`) — never letterbox a 16:9 into a Short.

## 7. Sound

Model-generated audio is a guide track at most, but keep it on in every take: in TWELVE and The D-Word the takes' own voices were the film's voices, and a paid re-voice of all 42 lines of The D-Word was rejected ("This new voices are bad... Pls I prefer the old"). Effects are made locally with Stable Audio (the author: "I prefer you generate with your own stable audio"), score with Lyria or in code (TWELVE's whole score is made in code), voices from the takes or Gemini TTS, mixed with the music leading. Everything, with commands and numbers: `sound.md` §12 (score and sound made in code) and §13 (what the three films taught).

## 8. Finish, free fixes and credits

- **Upscale before text.** Upscalers and enhancers rewrite fine text (a FloWell upscale turned "1,000 ppm" into "1.000 ppn"). Upscale and deflicker the clean picture, then lay titles, captions and graphics on top (`motion-graphics.md` §9 for the repair recipe).
- **The grade is free; use it first.** TWELVE's `tools/look_grade.py` (presets `corridor | press | street | house`, a *Prisoners* base with reds and golds kept a little warmer, `--festive 0.30`) graded MAGI-2, Seedance and CapCut takes into one film. Add grain last so it unifies clips from different models. In a 2D film the author may want the takes' own colours ("I prefer the original color"): no grade at all.
- **Free fixes catalogue** (all in the films' `tools/`): the CapCut watermark inpainted from a mask, then un-blended where the smudge shows (`ai-film/d-word/tools/remove_watermark.py`, `clean_mark.py`); a wrong colour recoloured inside a key (`recolour_horns.py`); counters, clocks, badges and signs redrawn in code (`fix_counter.py`, `fix_k##.py`); stray tails and props painted out from a clean plate (`paint_out_tail.py`); red drained and ropes and marks mended (TWELVE); a 2D cel pass on strict twos with re-inked lines (`cel_look.py --full --no-grade`); cuts from another take or a redraw spliced in (`splice_takes.py`). Details per tool in the case files.
- **Re-encodes must not drift.** The D-Word found every re-encode in its tools (OpenCV frames to yuv420p) darkening the picture by about 2 L, three times over on one take; in-between files are now yuv444p and the final encode uses accurate conversion (`ai-film/d-word/design/DECISIONS.md`, Colour). Compare a re-encoded frame with its source before trusting a tool. Join parts by stream copy from parts encoded at identical x264 settings (identical SPS/PPS): `ai-film/d-word/tools/assemble_film.py` caches each part and joins with `concat -c copy`; The D-Word's finals were a concat-demuxer list of parts encoded at the first merge's settings, with the sound made separately (`final_fast.py --audio-only`) and muxed on. Never re-run a whole pass for a small fix: lay the fixed pixels in and stream-copy the rest. Check each part's frame count and the join frames.
- Titles, captions and end cards from `assets/gfx_template.html` via `scripts/canvas_render.js`, or the film's own credits tool (`ai-film/d-word/tools/make_end_credits.py`).
- **The author's end credits** (2 December 2026): every credit Osita Miles; the line "Made with free credits from @CapCut." on screen when CapCut's credits made it; the film's partner as "In association with …" (TWELVE: Contra; The D-Word: Fairground AI TV; ask which for a new film); end on "A Cines Production". TWELVE's credits moved, at the author's word, from the silent tail onto the film's last held picture (take 6's five rings, 19.8–27.0 s): "CapCut presents / A Cines Production / In association with Contra / A Osita Miles Film / TWELVE", white serif low in the frame, 0.3 s fades, then 7 s of black. These are credits the author asked for, not labels.

## 9. Honesty and rights

- Do not generate real, identifiable people (or their voices) without their consent; no imitation of a specific film, studio style or copyrighted character; reference frames from other films are studied, never fed in or committed.
- **No on-screen labels in the author's films**: no source tags, citations, "AI-generated" or "Reconstruction" tags; attribution goes in the narration or the description, and a platform's disclosure goes in the platform's own setting (YouTube's altered or synthetic content disclosure for realistic footage). Corporate and product work keeps its notice card (the FloWell "Visual simulation notice" pattern) when the client wants it.
- Product claims in AI footage follow `motion-graphics.md` (every claim sourced; illustrative shots labelled as such).
- A challenge film follows the challenge's rules and deadline (TWELVE: Contra's "4K for Seedance 2.5", closing 07:59 UTC on 1 December 2026).

## 10. Folder layout

`ai-film/<slug>/`: `README.md`, `STATUS.md` (what exists, where, what was spent, what is open), `LESSONS.md` (a running table, one row per lesson with its evidence), `design/` (TREATMENT.md, DECISIONS.md with the film bible, BIBLE.md, SHOTS.md or the take plan, REFERENCES_STILLSLAB.md and REFERENCES_FRAMETHROWER.md), `prompts/` (one auteur prompt per sequence or take with its take log; `prompts/refs/` the filled reference prompts with chosen job ids), `refs/` (the approved sheets, if they may be committed; never other films' frames), `edit/` (cut lists as JSON, reviews), `tools/` (boards, intake, fixes, grade, assembly, mix), `audio/`, `out/` (ignored: generated clips, renders). Start it with `scripts/new_production.py ai-film <slug> "<Title>"`.

## 11. The three films and what each taught

| Film | What it is | Read | The lessons in one line |
| --- | --- | --- | --- |
| The Weight of Heaven | Live-action epic on Seedance 2.5 (fal, then Higgsfield); on hold at cut 32 | `ai-film-weight-of-heaven.md`; the film's own `ai-film/the-weight-of-heaven/LESSONS.md` | The approval package, the critics' standard, scenes played whole, match cuts, and the prompting rules learned take by take |
| TWELVE | Live-action short for Contra's "4K for Seedance 2.5" challenge; completed 1 Dec 2026 | `ai-film-twelve.md`; `ai-film/twelve/STATUS.md` | Three models in one film held together by a free grade; light belongs to the location; never pay for what a grade fixes; the score made in code |
| The D-Word: Employee of Eternity | 8:44 2D cel-animated office comedy from the author's CapCut takes and MAGI-2 redraws; final v4, 2 Dec 2026 | `ai-film-d-word.md`; `ai-film/d-word/STATUS.md` | 2D terms in the prompt, per-take StillsLab and FrameThrower references, free fixes and a cel pass in code, the music leading, and the old voices kept |
