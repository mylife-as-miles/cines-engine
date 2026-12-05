# Research 01: The Weight of Heaven

For the explainer "How We Make Films with Claude: cines-engine", by Osita Miles (they/them).
Facts only, each with its source. Paths are relative to `ai-film/the-weight-of-heaven/` unless they start with `ai-film/`, `.claude/` or `claude-youtube/`.
Researched 3 December 2026 from branch `ccr-0244e8fe-7z8rbw`. Nothing was generated, committed or changed.

## 0. The film at a glance

- A live-action AI film by Osita Miles: a floating kingdom, sinking under its own weight, is brought down out of the sky by the admiral sent to save it (`README.md`).
- Planned length 6:40, 2.39:1, eleven scenes; cut so far 5:15.2 (cut v32), or 5:36.7 with the last scene's raw takes (`edit/film_v32.md`, `prompts/Q15.md`).
- Made in six days: first commit 25 Nov 2026 08:36 UTC (`4102c691`), put on hold 30 Nov 2026 12:38 UTC (`d0f65c0f`).
- 224 commits touch the folder; all are on `ccr-0244e8fe-7z8rbw`. None are on `origin/main` or `origin/ccr-a1ca9fd6-0m96vq` (`git log <ref> -- ai-film/the-weight-of-heaven`).
- Status now: on hold. The author paused it on 30 Nov ("Let's hold on this for now. We have another movie to work on... We will continue weight of Heaven later", `design/DECISIONS.md` row "The style experiment; the film on hold").
- The film's `README.md` still says "Status: pre-production". It is out of date.
- From memory (not the repo): the slate order on 1 Dec 2026 is TWELVE (done), then *D Word: Employee of Eternity*, then The Weight of Heaven resumes (memory note `project_film_slate_order.md`).
- Its method was copied from the author's earlier AI film *My Name Is Oren* (branch `ccr-a1ca9fd6-0m96vq`, `ai-film/my-name-is-oren/`), "followed exactly" (`design/DECISIONS.md`, row "Split into beats").

### Timeline (from `git log` and `design/DECISIONS.md`)

| Date | What happened |
| --- | --- |
| 24 Nov | The author's screenplay (third draft) and Visual Bible v1 are dated this day (`design/source/`) |
| 25 Nov | Production starts (`4102c691`). Location rounds 1 to 5, props, casting, character sheets; all 64 references locked (`7f8c5f47`). Voice bible, 6:40 cut plan, 42 beats, 26 generations (`6abf2adb`). First video take Q01 t1 (`a5597b00`). Q02 rejected. Movement I cut v1 to v5 |
| 26 Nov | Q03A t1 rejected: "not cinematic". New rules: images only, the author's auteur prompt sent as written. Sound audit; cut v9. Q04 to Q07 made. Cuts v10 to v16 |
| 27 Nov | Shot plates for Q07; Q08 refused twice, turned into a montage. Song demo 1 on Lyria 3.5. Cuts v17 to v22. Q09 and Q10 t1 |
| 28 Nov | Three critics score the hall 3.5 to 5 of 10. Their "free re-cut" (v23, v24) rejected as "a trailer"; cut v25 restores. Q10 t2, Q11, Q12 made. Odyssey composition reel, *The Sounds of Dune*. String theme. Gemini key hits its monthly cap |
| 29 Nov | fal balance exhausted; the author moves video to Higgsfield. Q13 made. Q14 made on MAGI-2. Cuts v31, v32 |
| 30 Nov | Q15 made. The author rejects its wide as "just toy" and pauses the film (`2cb287f4`). A style test (drawn look) is refused ("No not like this....") and the film goes on hold (`d0f65c0f`) |

## 1. The story

### Logline and premise

- Proposed logline (Claude's wording, from the author's script): "A floating kingdom is sinking under its own weight. Its Grand Admiral is sent down to take back the Weir that carries that weight away, or break it by the evening bell and drown a valley of forty thousand people. On the ground she learns that every warrant she ever sealed dropped a mountain on someone below. At the evening bell she does not fire: she lets go the anchors and brings heaven down." (`design/TREATMENT.md`)
- The spine: "Serath seals what she never reads. The film is the afternoon she reads it, and then chooses which weight to carry: the city's, or a valley of forty thousand." (`design/BEATS.md`)
- The hidden structure is hands: gloved it seals, bare it knows (on the shard), raised it could fire, flat it anchors; the girl's two bare palms on the stone close the set (`design/BEATS.md`, "The spine").
- The hymn "What heaven has raised, let no hand bring down" is sung, sent back as the Council's answer, then undone by Karst's "We would have you come down" (`design/BEATS.md`).

### How the story was written and changed

- The author wrote the screenplay. Title page: "Written by Osita Miles", "Third Draft, 24 November 2026" (`design/screenplay.txt`, PDF in `design/source/The_Weight_of_Heaven_Screenplay_Draft3.pdf`).
- The author also made the Visual Bible v1 (`design/source/The_Weight_of_Heaven_Visual_Bible_v1.pdf`; credit in `README.md`).
- The third draft lists what changed from the second, "from the two reviews": the fleet earns its refusal (terms sent "in clear", no gunner will be first); a harvest truce with ten seals of eleven; distinct voices; "an older hand" (a third script under the treaty); "scale that can be shot" (the four million felt, not counted) (`design/screenplay.txt`, last page).
- Claude's paperwork around the script (all proposals until the author approved):
  - `design/TREATMENT.md`: the film on one page (logline, look, people, what it never shows, eleven-scene structure).
  - `design/screenplay.txt` and `design/script.json`: the script numbered by Oren's parser (`tools/parse_script.py`): L01 to L45 dialogue, A01 to A121 action.
  - `design/BEATS.md`: 42 beats in eight movements ("a beat is one change").
  - `design/SHOTS.md`: 26 generations, Q01 to Q26, each to get one auteur prompt.
- Length: the bible's pace gave 14:05 and about 140 shots. The author cut it to "6:30 to 6:50", then "6:40" (25 Nov) (`design/DECISIONS.md`, rows "Running time", "Running time: final").
- Montages: the author asked for parts to become music-driven montages "in the manner of Arcane and the League of Legends cinematics: the technique only" (25 Nov). Plan: four montages, four held blocks; 37 of 45 lines kept, 12 trimmed, 8 cut (`design/CUT_PLAN.md`).
- Line trims for the council scene approved by the author on 26 Nov: "Approve the trims" (`design/DECISIONS.md`, row "The council's line trims approved").
- On set, the script bent to what works on screen:
  - Q08 (her arrival in the yard): two rounds of takes (about $10.67) refused. The author: "None of this thing looks good... Remove what is not good"; "this part could be a montage"; "it will be better in the off-screen voiceover"; "The screenplay may have them tripping, but remove that." (`design/DECISIONS.md` row "Q08: both rounds refused"; `LESSONS.md` 139)
  - Karst's line "We did not attack your city, Admiral. We stopped carrying it." answered an ultimatum of Serath's that the cut had removed. The author: "that dialogue feels so weird and nonsense" (`LESSONS.md` 138).
  - The author asked for a fall to be removed three times; the cut was ended on the last upright frame (`LESSONS.md` 157).

### The characters (`design/TREATMENT.md`; casting in `design/DECISIONS.md`, row "Casting (proposed)")

| Who | Role | Cast as (an original person, no real likeness) |
| --- | --- | --- |
| Grand Admiral Serath, 50s | The lead; long white coat, gold collar, gloved | 55, deep brown skin, cropped grey-black hair |
| Karst, 50s | Imperial engineer who went below; ink on his fingers | 56, South Asian, grey-black beard |
| Marl, 30s | Leader below, armour beaten from hull-plate | 34, light brown skin, freckles; recast younger with dark hair |
| Vice Admiral Cassiel, 60s | Her deputy; "never speaks" | 63, pale olive, silver hair |
| The Hierophant, 70s | Priest of Orison | 74, light brown skin, white beard |
| The Chancellor, 60s | Gives the order | 64, pale, freckled, grey braid |
| Flag Captain, Engineer, Farmer, Petal Girl (7), Gunner (19), Farmer's Daughter (6) | Supporting | Each cast in `prompts/refs/CHAR_*.md` |

- Rule from the casting: "the two peoples are told apart by weight, bearing, dress and hands, never by ethnicity; nobody resembles a real person" (`design/DECISIONS.md`).
- Voices: "Two registers, not two races": the high speech of Orison (soft, older Received Pronunciation) and the low speech of the ground; "Nobody shouts"; "Silence is a line" (`design/VOICE_BIBLE.md` §1). 45 lines, 8 speakers (`audio/lines.json`).

## 2. The look and cinematography

### The rule of the look

- "Light above, heavy below. Two worlds with opposite weight shot in two opposite ways" (bible p. 2, `design/DECISIONS.md`).
- The look paragraph, "used verbatim in every brief": "White marble in cloud, lit softly from every side: columns too thin to stand, petals falling too slowly, gloved hands. Below, grey daylight comes in low under a dark mass that fills the top of the frame: black basalt, bent backs, buttressed stone, bare hands. Wide frames, small figures, long holds. A gold collar, a red wax seal, one green valley, an amber dusk under the cloud, blue last light. Fine grain. No glow, no lens flare, and no gun ever fires." (`design/DECISIONS.md`)
- Palette by hex, each accent owned by one thing: gold #C8A45A (collar and cup), seal red #9E2A22 (her seal only), vale green #5D7A4A (Sarn Vale only), lamp amber #E0A050, dusk amber #D98A3D (scenes 8 to 10 only) (`design/DECISIONS.md`).
- Never: glow or beams for weight, gunfire, a low heroic angle on Serath, handheld (one exception), teal-and-orange, readable English on any prop (`design/TREATMENT.md`).
- Camera package words (proposed, used in prompts): "ARRI Alexa 65 large format, spherical large-format primes, clean high-resolving rendering, no flare, no bloom, fine even grain". The template's YELLOW package (Alexa XT, 1.5x anamorphic, Cooke Panchro) was swapped out (`design/DECISIONS.md`, "Open").
- Lenses proposed by the bible: 24 to 35 mm for columns, underside and fleet; 50 mm for the hall; 100 mm and up through the sighting glass. Camera above drifts slightly high; camera below is locked off and low "at the eye level of a bent back" (`design/DECISIONS.md`, "Proposed in the bible").
- Medium: "Live action: every reference and every shot is photoreal, as if photographed" (author, 25 Nov) (`design/DECISIONS.md`).

### Villeneuve for the camera, Cameron for the storytelling

- The author's instruction, 25 Nov, from the bible's own list (`design/DECISIONS.md` row "Villeneuve for the camera, Cameron for the storytelling"; `LESSONS.md` last section).
- Villeneuve: a human anchor (small figure, big frame); the held wide; designed frames; soft natural sources; a line timed to a reveal.
- Cameron: everything based on something real ("The barge releases like a ship's crane setting a load down on a quay"); cause then effect; borrowed movement; "white is never one white".
- "Method only, never a frame."
- After Q03A t1 the author said "watch how Denis shoot his film" (26 Nov). Claude studied his overcast exteriors: "exposed for the sky, so people are dark shapes against it; about a stop under; near-monochrome with one small warm thing ... a tiny figure off-centre in a great empty frame; mist between the planes" (`LESSONS.md` 42).
- Park Chan-wook: the author asked for the two cups to "transition together" like Park Chan-wook; they meant a straight match cut, cup in the same place (`design/DECISIONS.md` rows "Film cut v11", "Film cut v13"; `LESSONS.md` 93).

### The critics' standard (28 Nov)

- The author asked: "Do this fit a Denis or dune film... The cinematography, composition etc" (`edit/reviews/hall_v22_critics.md`).
- Three independent critics (light, frame, cut), each with about 240 frames of Dune 1 and 2, Blade Runner 2049 and Arrival. All three: "no, as cut it does not pass for a Villeneuve film". Scores: hall 4.5 / 5 / 4.5, yard 5 / 4 / 3.5 out of 10 (`edit/reviews/hall_v22_critics.md`).
- The author: "And pls learn all of this critics cause we will use it in all future scenes" (`LESSONS.md`, "The critics' standard").
- Its rules (`LESSONS.md` 1 to 24 of that section), for example:
  - "One light plan per scene, written before the first shot of it is prompted."
  - "A face is lit from the side its eyes go to, by one source."
  - "Every scene has one frame with size, and it is the longest shot of the scene" (camera low and far, figure a fifth of the frame or less, held 5 s or more).
  - "Nobody looks into the lens and nobody turns out to the camera."
  - "Nothing that will look cheap is staged because the script has it: falls, stumbles, ranks of extras..."
  - Machine tells to look for in every take: lettering that redraws itself, props that come and go, repeated frames, hair or coat changing inside a shot.
- Its limit, in the author's words on cuts v23 and v24: "this is just so rushed as if it's a trailer ... I love how the council own part was so natural, so direct ... this is money we are spending here." The rules design new takes; they do not re-cut takes that exist (`LESSONS.md` 161, 162).

### What made shots work or fail

- Failed: Q03A t1, made with the previs (block-out) video attached. The author: "I don't like how it looks it's not cinematic", "Pls don't do that again", "Only use image references" (26 Nov). The model copied the previs's centred frames and flat grey light (`LESSONS.md` 38; comparison `out/review/Q03A_t1_vs_previs.jpg`).
- Failed: Q07's aerial shots from eye-level master references. The author: "riding on the floor... not cinematic... look at dune or blade runner in stills" (`design/DECISIONS.md` row "Q07 shots 1 and 3"). Fix: a still ("shot plate") made for that shot's camera (`LESSONS.md` 118, 119).
- Failed: Q07's cutter read as "a toy boat on stilts" to two critics (`edit/reviews/Q07_reel_critics.md`).
- Failed: the Q15 wide (30 Nov). The author: "This part is bad..."; "how do that look cinematic at all? Like, how do that looks as if it is just toy and all, like your angle, your put" (`prompts/Q15.md`, last section).
  - Claude's own reading: "a stage, seen square on from far back: the wheel dead centre like a prop on a table ... Nothing is in front of anything". Claude had designed it ("square on", "radial balance", "symmetry") and judged the take by numbers (`prompts/Q15.md`; `LESSONS.md` 272).
  - Lesson: "Depth before symmetry: a foreground, an angle, a person near the lens" (`LESSONS.md` 272). Also in memory note `feedback_ai_film_wide_must_not_look_like_a_toy.md`.
- Worked: the council scene (Q04 to Q06), "close faces and stillness". The author: "so damn good" (`LESSONS.md` 139).
- Worked: the run from the falling mountain (Q03B shot 3): "the strongest shot below Orison at the first attempt", the only handheld shot in the film (`LESSONS.md` 53).
- Worked: a gloved hand taking the shard (Q13C, 5 s, first try) and the five MAGI-2 shots of the fleet (Q14), each from an approved still (`LESSONS.md` 201, 212 to 216).

### Light

- "The model takes its light from the plate." The locked Anvil Vale reference was flat and green, and so was the take. Fix: relight the reference free before attaching it (`tools/relight_ref.py`, `refs/relit/`) (`LESSONS.md` 41; before/after `design/boards/Q03A_v2_light_before_after.jpg`).
- Rule written the same day: "The world below is exposed for the pale band of sky under the mass: everything else a stop under, figures dark against the band, cold light from one side" (`design/DECISIONS.md` row "Q03A t1 rejected").
- "Light belongs to the location" is NOT in this film's files. It comes from a text on *Prisoners* the author pasted on 1 Dec 2026, for the next film TWELVE (`ai-film/twelve/design/BIBLE.md` line 61; memory note `reference_ai_film_light_belongs_to_the_location.md`). The nearest rules here are "one light plan per scene" and "anything that gives light is visible in the wide" (`LESSONS.md`, critics' standard 1 and 7b).

### Composition references

- 28 Nov: the author sent, without comment, a 58-second reel "compositions of The Odyssey" (@70mmcinephile, 73 frames of Nolan's film) under five headings: centre, rule of thirds, over the shoulder, horizon, parallels (`LESSONS.md`, "Composition").
  - Finding: "The film's two talks have none [over-the-shoulder shots]: the council and the hall are all singles" (`LESSONS.md`; lesson 183).
- 29 Nov: after the author said of the gunports take "You just feel like pictures and this moving", they sent two "The Art of Composition" reels (symmetry, leading lines, depth, thirds, negative space, frame within a frame, over the shoulder, silhouette, spiral, diagonal, triangle, radial balance) (`LESSONS.md`, "Composition, a second reference").
  - Rule taken: every shot names one composition; "Every shot has a person in it or a reason written down for having none"; say what else in the frame is alive.
- Q14's storyboard names one composition per shot: symmetry, leading lines, depth/over the shoulder, frame in a frame, silhouette (`design/boards/Q14_board.jpg`).

## 3. References: sheets, libraries, image models

### The reference set (locked 25 Nov)

- 64 images in `refs/`: 13 locations (E01 to E13), 20 props (P01 to P19, P21), 6 ships and kingdoms (V01 to V06), 12 character sheets (C01 to C12), 7 supporting characters (S01 to S07), 6 crowds (K01 to K06) (`refs/README.md`; `design/DECISIONS.md` row "Reference set locked").
- The author on the location and prop picks: "Everything is good" (25 Nov) (`design/DECISIONS.md`).
- Order of work, the author's: references first, locations before characters and props (25 Nov).
- Every take, approved or not, kept as a 2048-wide preview: 150 files in `refs/candidates/`. Each prompt, take and verdict under `prompts/refs/`. Job log: `prompts/refs/jobs.jsonl` (90 lines).

### How each kind was made

- **Locations** (environment template, `.claude/skills/cines-engine/assets/ai-film/environment-reference.md`): built by `tools/env_prompts.py` with this film's title, palette, light and camera blocks in place of YELLOW's.
  - Round one was the author's own generation from Claude's v1 prompts (received at 1024 px wide) (`fcfeb186`; `prompts/refs/ENV_E01_cathedral.md`, "Takes").
  - Rounds two to five on Seedream 5.5 Edit on fal, 21:9 at 3276x1404, the takes that held attached as references so every location agrees ("one master per element"). Five rounds cost $1.95 (`design/DECISIONS.md`).
- **Props and ships** (prop template, `assets/ai-film/prop-reference.md`, four views on #808080): Nano Banana Pro on fal, 16:9 at 2K, $0.15 each. The first batch made two candidates each ($3.60) "before the author asked for one" (`5161d993`).
- **Characters** (character-sheet template, `assets/ai-film/character-sheet.md`): no actors exist, so each principal was first "cast" as an original person in a casting still, then the three-panel sheet was made from the approved still with the template verbatim. Nano Banana 2.1 on fal, about $0.06 an image (`design/DECISIONS.md` rows "Characters: casting first", "Character sheets").
- **Crowds and supporting**: one candidate each (Nano Banana 2.1 for people, Nano Banana Pro for props and ships). Small faults kept and logged: square gunports, a bowsprit, nine kingdoms on V06 (`design/DECISIONS.md`).
- References cost about $10.89 on fal in all (`design/DECISIONS.md`, "Spend so far").
- Sheets print labels ("HERO 3/4 VIEW", "FRONT"): crop to one view before a video model sees them (`refs/README.md`; `refs/crops/`; `LESSONS.md` 196).

### The author's templates (`.claude/skills/cines-engine/assets/ai-film/`)

| Template | What it makes |
| --- | --- |
| `environment-reference.md` | One master still per location. Sections: LOCATION IDENTITY, SPATIAL GEOGRAPHY, ARCHITECTURE, MATERIALS + TEXTURE, PRODUCTION DESIGN, COLOR IDENTITY, LIGHTING DESIGN, CAMERA / OPTICAL LANGUAGE, COMPOSITION, ATMOSPHERE, REALISM LOCK, CONTINUITY LOCK, NEGATIVE LOCK |
| `prop-reference.md` | One object in four views (hero 3/4, front, side, back, optional detail) on #808080, with material, colour, wear, identity markers, components, scale, state and physics locks |
| `character-sheet.md` | Three panels on #808080: front full body with the head omitted, rear full body (scale-locked), three-quarter face close-up; "based strictly on the uploaded reference image" |
| `auteur-video-prompt.md` | The video prompt (section 4 below) |
| `auteur-video-prompt-2d.md` | The same, in 2D cel-animation terms (used for *D Word*, not this film) |

- The templates were written for the author's film *YELLOW*; for another film "keep the structure and swap those blocks" (`.claude/skills/cines-engine/references/ai-film.md` §3a).

### References per take, first frames, plates

- Rule: "Attach at most eight images, in a stated order" (`design/SHOTS.md`).
- What held: seven was the most that had held; Q10 t1 with eight references plus a first frame lost every line ("The world is a lie.", three times) (`LESSONS.md` 146). Q09 with four followed its prompt.
- Talk method that worked six times in a row: four phrases a take, four references, set-ups from the film's own frames (`LESSONS.md` 189, 204).
- Counts per take, for example: Q01 eight images; Q04 six; Q05 seven; Q12A and Q12B four each; Q13C one; Q15B and Q15C two (`design/SHOTS.md`; `prompts/Q15.md`).
- First frames: Q02 opens on Q01's frame 391; Q04 opens on a frame built from the still cup that ends movement I; Q05 and Q06 open on the take before's last frame (`refs/frames/`).
- "Shot plates": stills made for one shot's camera, with the moving subject already in them (Q07, Q08 on Seedream 5.5 Edit, $0.05 to $0.09 each; Q14, Q15 on Seedream 5.0 Pro on Higgsfield, 2.5 credits each) (`prompts/refs/jobs.jsonl`; `prompts/Q14.md`).
- But for scenes of people, a made-up first frame "replaces the author's references, and the take wears its look". The author: "But why didn't you [use] the reference instead!? Cause this looks bad..." (27 Nov) (`LESSONS.md` 136). Plates are for wides and aerials; people come from the approved sheets.

### Reference libraries

- **StillsLab** was the cinematography library for this film: its Villeneuve pages (Dune: Part Two, Dune: Part One, Blade Runner 2049, Arrival: about 230 frames) and its essay "Scale, Silence, and Letting the Frame Talk"; also Cameron's *Titanic* frames (`LESSONS.md` "Villeneuve for the camera"; `edit/reviews/I_bell_v4_review.md`).
  - The author pushed for it: "Did you search stills ... for inspiration!?" (Q06, 26 Nov); "Remember to check the screenplay, still frame etc for inspiration" (Q07) (`LESSONS.md` 103; `design/DECISIONS.md` row "Q07 package").
  - Its terms "allow reading for a person and forbid bulk copying": frames kept out of the repository (`LESSONS.md` 104, 130).
  - Study sheets per scene exist only locally: `out/review/Q0x_villeneuve_study.jpg`.
- **FrameThrower** was not used on this film. No file in `ai-film/the-weight-of-heaven/` mentions it. It appears in the next film, *D Word* (`ai-film/d-word/design/REFERENCES_FRAMETHROWER.md` and its prompts).
- Other references the author sent: the Odyssey and "Art of Composition" reels (above); Warner Bros.' *The Sounds of Dune* (section 6).

### Image models used

| Model | Route | Used for | Price |
| --- | --- | --- | --- |
| Seedream 5.5 Edit | fal (`bytedance/seedream/v5.5/edit`) | Locations, shot plates | $0.0405 an image + $0.012 per reference |
| Nano Banana Pro | fal (`fal-ai/nano-banana-pro`) | Props, ships | $0.15 an image |
| Nano Banana 2.1 | fal (`google/nano-banana-2.1`) | Casting stills, character sheets, crowds | about $0.06 an image |
| Seedream 5.0 Pro | Higgsfield (`seedream_v5_pro`) | Q14 and Q15 first frames; the style test | 2.5 credits a still |

Sources: `design/DECISIONS.md`; `ai-film/MAGI2.md` §3; `tools/fal_seedream.py`.

## 4. Prompts: the AUTEUR VIDEO PROMPT

### The template, in order (`.claude/skills/cines-engine/assets/ai-film/auteur-video-prompt.md`)

The author's rules in its header: "Production-specific, continuity-heavy, cinematic. Never generic prompt prose: every line names this film's people, places, objects, light and sound." References in plain `@Image 1` syntax. "Voice DNA is immutable."

1. **Title and references**: the sequence title; `@Image 1 — [character sheet]`, `@Image 2 — [environment]` ... in the order the files are passed.
2. **Mode line**: mode, exact duration, exact shot count, 2.35:1 (generate 21:9, matte later).
3. **SCENE INTENT**: what the sequence does in the story, in two or three concrete sentences.
4. **GLOBAL LOCKS**: character identity "exactly as @Image 1"; explicit wardrobe override; location continuity; props and their state now.
5. **MOVIE COLOR**: the palette; influences "each with its purpose" ("influence is grammar, never imitation"); the camera package.
6. **VOICE DNA (immutable)**: each speaker's accent, age, pitch, pace, texture; copied unchanged into every prompt.
7. **AUDIO DESIGN**: room tone, beds, sources and their direction, what is silent on purpose.
8. **FIRST-FRAME ANCHOR**: only when needed; the exact first frame so the cut joins.
9. **SHOT-BY-SHOT BREAKDOWN**: per shot `[TIME]`, `[CAM]`, `[BLOCK]`, `[ACT]`, `[DIALOGUE] / V.O.`, `[SFX]`, `[STATE OUT]`.
10. **PERFORMANCE ARC**: start, turn, end, in behaviour the camera can see.
11. **THEMATIC / SYMBOLIC / STRUCTURAL LOGIC**: the motif or rhyme, "stated plainly, played invisibly".
12. **PHYSICS LOCKS**: gravity, weight, materials, real grip, no morphing.
13. **AUDIO LOCKS**: lip-sync to the exact words, no added lines, no music unless stated.
14. **CONTINUITY LOCKS**: [POSITIVE] what stays identical; [NEGATIVE] what must not appear.
15. **GENERATION PRIORITY ORDER**: what wins when the model must choose.
16. **FINAL STATE**: "The exact emotional feeling the generation must leave behind, in one or two sentences."

How it was enforced on this film:
- 26 Nov, the author: "I hope you're still using my auteur prompt". From Q02A to Q03A v1 Claude had sent fal's block-out template instead. Rule since: "every section, in order, plain `@Image 1` syntax" (`LESSONS.md` 39).
- 30 Nov, the author pasted the template again: "Are you still using this my prompt!?" Every section was there but FINAL STATE, which from Q05 on held "the last picture" instead of a feeling: "Nobody caught it for thirty prompts" (`LESSONS.md` 274; `prompts/Q15.md`).
- Prompts ran from about 3,900 to 18,500 characters (`prompts/sent/`, 41 prompts as sent). Q04's was 13,253 characters with six images and "came back as boarded" (`LESSONS.md` 76).

### One real prompt, as sent: Q13C, the gloved hand takes the shard

Source: `prompts/sent/Q13C_v2.txt` (4,582 characters). Sent on Higgsfield, Seedance 2.5, 5 s, one image, 29 Nov. It came back right first time (`LESSONS.md` 201). Note its FINAL STATE is a picture, the drift the author caught on 30 Nov.

```
# AUTEUR VIDEO PROMPT
## THE WEIGHT OF HEAVEN — Q13C · THE TREATY HOUSE, THE HALL · THE GLOVED HAND
References: @Image 1 — first frame: the shard on the last sheet, the lamp beside it
Reference mode · 5 s · 1 shot · 2.35:1 · photoreal live action · no speech · no music

## SCENE INTENT
A woman in white gloves picks up a broken piece of grey rock from a sheet of paper on the floor and takes it away with her. One held shot.

## GLOBAL LOCKS
Character identity — one hand only is seen: a woman's left hand in a thin white cloth dress glove, close-fitting, a seam along each finger; her wrist is in the white cuff of a long white coat sleeve. No bare skin, no face and no body are in the frame.
Wardrobe override — none.
Location / environment continuity — exactly @Image 1 from the first frame to the last: one pale sheet of paper on dark stone paving, a piece of grey rock lying on the sheet, a brass oil lamp alight at the right edge of the frame, other pale sheets soft beyond. The sheet, the lamp and the paving do not change place.
Props and temporal state — the rock is hard stone, smaller than her hand and as tall as her hand is wide. It leaves the paper the size and the height it has in @Image 1. When it has been lifted away, the sheet is left where it was, with the fine grey dust that lay around the rock still on it.

## MOVIE COLOR
Exactly as @Image 1: pale paper and grey rock in soft cool daylight, the lamp's small warm light from the right, the paving dark. The white glove is lit by the same two lights: cool from above, warm from the right; the flame stays the brightest thing in the frame.
Influences, each with its purpose — Denis Villeneuve, Arrival: a hand and one small object, large in the frame, and held. James Cameron: real weight; the rock is heavy in the hand.
Camera package — ARRI Alexa 65, large format, spherical prime, fine grain, shallow focus on the rock. The camera is planted and does not move.

## VOICE DNA (immutable)
No voice.

## AUDIO DESIGN
Lamp hiss. Cloth on stone; stone leaving paper. Quiet room.

## FIRST-FRAME ANCHOR
The shot opens exactly on @Image 1, the same framing. At the first frame no hand is in the frame.

## SHOT-BY-SHOT BREAKDOWN
### SHOT 1
[TIME] 0.0–5.0 s
[CAM] the view of @Image 1: close, 50 mm, from a forearm's height above the floor, looking down at the sheet; shallow focus on the rock; the camera holds still.
[BLOCK] Exactly as @Image 1. The hand comes in from the top left of the frame, above the rock.
[ACT] For the first half second nothing moves but the flame. Then, from the top left of the frame, her left hand in a white glove comes down, slowly, and stops on the top of the rock, a hand's breadth above the paper; the palm never comes lower. The fingers close over its far side and the thumb under its near edge; the near face of the rock, with its pale vein, stays in view under the fingers. By 2.4 s she has it. She lifts it back the way the hand came, slowly, with its weight; by 4.2 s glove and rock have left the frame. To the end the frame holds the sheet, the dust where the rock lay, and the lamp.
[DIALOGUE] / V.O. none.
[SFX] lamp hiss; cloth on stone; a small grate of stone on paper as it lifts.
[STATE OUT] The sheet without the rock; the lamp.

## PERFORMANCE ARC
The hand takes the rock without haste and without hesitation, and is gone.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
One shot: the gloved hand takes what the bare hand touched.

## PHYSICS LOCKS
Normal speed and real weight. Five fingers, one hand. The rock is rigid stone: as tall in the glove as on the paper. The paper does not lift with it. The flame is small and steady.

## AUDIO LOCKS
No speech and no voice of any kind. No narration. No music or singing.

## CONTINUITY LOCKS
[POSITIVE] the first frame is @Image 1 · the sheet and the lamp where @Image 1 has them · one hand in a white glove, from the top left, a white cuff at the wrist · the rock as tall under the glove as in @Image 1 · the frame without the rock from 4.2 s to the end
[NEGATIVE] a second hand · bare skin · a face or a body in the frame · the palm pressed down to the paper · the paper lifted or moved · camera movement · captions or legible lettering · a voice

## GENERATION PRIORITY ORDER
1. The first frame is @Image 1  2. One gloved hand closes on the rock, lifts it and carries it out of the frame the way it came; the rock keeps its height  3. The sheet and the lamp stay  4. No voice, no music

## FINAL STATE
The sheet without the rock, the lamp beside it, as in the last second of the shot.
```

A Voice DNA example, from `prompts/sent/Q11_v2.txt`:
> SERATH: The high speech of Orison: a soft, unplaced Received Pronunciation, older and gentler than a modern one, with no regional mark. A woman of fifty-five with a low alto, warm but closed, a little grain at the bottom of the range. She speaks at a measured pace; she never hurries, and her voice stays low but fully voiced, never a whisper.

## 5. Video generation

### Models and routes

| Model | Route | Dates | Takes | Price |
| --- | --- | --- | --- | --- |
| Seedance 2.5, reference-to-video | fal (`bytedance/seedance-2.5/us/reference-to-video`) | 25 to 28 Nov | 25 (Q01 to Q12B) | $0.2205 a second at 480p (720p $0.473, 1080p $1.164) (`tools/fal_run.py`) |
| Seedance 2.5, `omni_reference`, 480p draft | Higgsfield (`seedance_2_5`) | 29 to 30 Nov | 5 (Q13A, B, C; Q15B, C) | quoted 3 credits a second; "allow about 4.7" (`LESSONS.md` 207) |
| MAGI-2 (Sand AI) | Higgsfield (`magi_2`) | 29 to 30 Nov | 6 (Q14A to E, Q15A) | 2.5 credits a second, 1080p only (`ai-film/MAGI2.md` §1) |

- All 36 takes are in `out/takes/` (local only): 489 s of generated video in all. Seedance takes are 992x432 at 24 fps; MAGI-2 takes are 2206x946 at 25 fps (measured with ffprobe).
- With a block-out video attached (Q02A, Q02B only), fal billed input plus output seconds: about $0.129 a second at 480p (`LESSONS.md` 23).
- Kling was not used. It is listed in the handbook (`.claude/skills/cines-engine/references/ai-film.md` §1) but no take of this film used it.
- Why the route changed: on 29 Nov fal answered "Exhausted balance" for Q13C. The author: "Now use higgsfield instead" (`design/DECISIONS.md`, "Spend so far"; `LESSONS.md` 200, 201).
- Why MAGI-2: the author on 29 Nov: "Next scene let's try using magi 2". Asked about its 1080p-only output: "Use Magi 2..1080" (`design/DECISIONS.md` row "Q14 package"; `ai-film/MAGI2.md` §1).
- MAGI-2 method: "a still first, then MAGI-2 moves it" (still 2.5 credits; take 10 to 15) (`ai-film/MAGI2.md` §3). Findings: it holds a first frame and a fixed camera; it "gives about twice the movement asked, early" (`LESSONS.md` 245).
- `ai-film/MAGI2.md` is a 139-line handover "written for another model to pick up" (`ai-film/README.md`).

### Approval rules (the author's)

- "Nothing is generated before the author has seen it": the storyboard and animatic, the references in @Image order, the exact prompt, the parameters and the cost; nothing is sent until the author says go (25 Nov) (`design/DECISIONS.md`; `LESSONS.md` 10).
- One candidate: "No only one candidate" (25 Nov), after a prop batch made two each (memory note `feedback_ai_film_generation_approval.md`; `5161d993`).
- No 1080p: "We are not generate to 1080p" (25 Nov); every take kept at 480p, drafts never completed. Only MAGI-2 is allowed 1080p (memory note; `LESSONS.md` 9).
- Budget: "every generation must count, one take each, nothing spent on what a block-out can test free" (`design/DECISIONS.md` row "Budget, sound and physics").
- Sound stays on: Q02A t1 was made silent on Claude's call; the author: "Why silent" (`LESSONS.md` 25).
- "A 'Go' given before the package is final does not cover what changes afterwards" (`LESSONS.md` 112).
- Every package was read by an independent reviewer before the author saw it ("Have a prompt reviewed cold before it is paid for", `LESSONS.md` 75, 164; reviews in `edit/reviews/Q0x_v1_prompt_review.md`).
- On Higgsfield, the author approved by tapping Claude's options, e.g. "Go (Recommended)", "Go, 10 s (Recommended)" (`design/DECISIONS.md` rows for Q14, Q15).

### Take lengths, retakes and why

- Lengths: 4 to 26 s. Longest Q02 t1 (26 s); talk takes 13 to 24 s; single actions 5 s (`out/takes/`).
- Rejected or replaced, with the reason:
  - Q02 t1 (26 s, $5.73): "Everything is wrong... even the basket scene"; split into Q02A and Q02B (`LESSONS.md`, "From the author's verdict on Q02 t1").
  - Q02A t1: made silent; remade with sound (t2).
  - Q03A t1: previs attached; "not cinematic"; remade images-only (t2), which the author liked ("I love shot 3") (`design/DECISIONS.md`).
  - Q07 shots 1 and 3: "riding on the floor"; remade from shot plates (Q07P, 8 s, $1.76), then shot 3 again from a plate with the cutter in it (Q07R, 5 s, $1.10).
  - Q08 A and B, two rounds (about $10.67): both refused; a montage cut from their clips instead.
  - Q10 t1 (25 s, $5.51): every line came back as an invented sentence; Q10 t2 (18 s, $3.97) got all five lines.
  - Q11H: the hand alone (5 s, $1.10) tried first, as an "untried thing"; mended free in the edit.
- Movement I was finished "by editing, not by more takes" (the author, 25 Nov): "no further generation; merge the takes" (`design/DECISIONS.md` row "Movement I is finished by editing").

### Costs in total

- fal (dollars, tallies from listed prices): about $102.45 (job logs $101.57). References about $10.89. Video: Q01 to Q12B (`design/DECISIONS.md`, row "Spend so far").
- Gemini key (author's): song demo 1 (Lyria 3.5, listed $0.08), string theme (listed $0.08), one speech sample (about a cent), plus listening and watching checks not counted. The key hit its monthly cap on 28 Nov (`design/DECISIONS.md`; `LESSONS.md` 181).
- Higgsfield (credits; quotes, since the balance also moved with nothing sent):
  - Q13, three Seedance takes: quoted 117; the balance fell 185 (2,690 to 2,505) (`design/DECISIONS.md`).
  - Q14, five shots with stills, edits and MAGI-2 takes: about 85 quoted (40 for shots 1 and 2; 15 each for shots 3, 4, 5) (`design/DECISIONS.md` rows Q14; `prompts/Q14.md`).
  - Q15, still plus three takes: quoted 62.5 (`prompts/Q15.md`, "The scene's cost").
  - Style test still: 2.5 (`prompts/refs/STYLE_TEST.md`).
  - About 267 credits quoted in all. Other sessions spend on the same account, so the true cost "cannot be told from the balance" (`LESSONS.md` 207, 240, 251).
- The handbook's early estimate: one final pass of all 26 generations about $100 at Oren's rate (`design/SHOTS.md`).

## 6. Edit, grade, sound, music, deliverables

### How the cut was assembled

- Every cut is a Python script driving ffmpeg plus an edit list: `tools/combine_film_vNN.py`, `edit/film_vNN.edl.json`, notes `edit/film_vNN.md`.
- Versions: movement I v1 to v9 (`edit/I_bell_v*.md`; v2 and v3 have no record), then the whole film v10 to v32. 30 recorded cuts in five days (25 to 29 Nov).
- Panels before "done": five independent reviewers on cut v4 scored it "about 5 out of 10" (`edit/reviews/I_bell_v4_review.md`); five on cut v8's sound, average 3.7 (`edit/reviews/I_bell_v8_sound_review.md`).
- Standing directions from the author's notes:
  - "Join scenes through the image they share, not through black" (cut v11), refined to a straight cut on that image (cut v13) (`LESSONS.md` 86, 93).
  - "A generated voice is not time-stretched, and a face is not regraded, without the author hearing or seeing a sample first" (cut v12; the author: "Pls restore back Hierophant voice", "what did you do") (`design/DECISIONS.md` row "Film cut v12").
  - The music montage, the author's way: "the music should start when she's leaving the council door, but it should be fading in ... This is how movies does this." No beat-cutting (`LESSONS.md` 143).
- Free fixes done in code, not by paying for retakes: painting out a stray man (`tools/paint_out.py`), re-authoring a rockfall from the take's own pixels (`tools/vfx_q03b_s1.py`), making a frozen cloud move (`tools/cloud_drift.py`, cut v15: the author, "I love it"), slowing only a hand that went wrong (`tools/mend_q11_hand.py`), laying a signal lamp in afterwards (`tools/lamp_q14e.py`) (`LESSONS.md` 47, 54, 98, 173, 247).
- MAGI-2 takes conformed: 25 fps shown at 24 fps, each 4 % longer, nothing dropped (`edit/film_v32.md`).

### Grade

- Built for movement I: shot matching, three looks, accents, grain and the 2.39:1 matte, one tool (`tools/grade_bell.py`, `grade/README.md`).
- Looks: Orison White (recommended), Bell Iron ("after Villeneuve"), Illuminated Vellum (`grade/look_board.jpg`, cells in `grade/board/`).
- Method: ASC CDL in ACEScct, each shot baked into a 97-point 3D LUT; "The looks are *looks*: 'after Villeneuve' means inspired by ... no reference still was matched and no film stock is emulated" (`grade/README.md`).
- Matte: 2.39:1 painted as 8 rows top and bottom at 992x432 (`grade/README.md`).
- "On a white film, whole-frame statistics mislead"; keep gold and seal-red keys off faces (`LESSONS.md` 33).

### Sound effects

- The model's sound is a guide only; effects are made locally (`design/DECISIONS.md` row "Model audio").
- The author, 26 Nov: some of the video model's sounds "should be made with local Stable Audio"; then "So fix it." Cut v9 replaced the model's effects with 25 made locally (`audio/sfx/v9/`) (`design/DECISIONS.md` rows on cut v8 and v9).
- Sources, nothing paid: Stable Audio 3.0 Small (SFX and Music) run on CPU via audio.cpp; numpy synthesis; three CC0 Freesound recordings already in the repo; earshot's catalogue (`audio/CREDITS.md`; `tools/sfx_make.py`).
- Checks: earshot's ear model in a forced choice, e.g. a gunport lid "a heavy wooden hatch or door thudding open" (82 %); ten lids in a row heard as "footsteps" (`edit/film_v32.md`).
- The one model sound kept: the chalk in Q14E, on the author's word "Use the take's own chalk sound" (29 Nov) (`edit/film_v32.md`).
- The model "lays a drone under a scene whatever the prompt says" (about 55 to 60 Hz); removed "with a ruler, not an equaliser" (`LESSONS.md` 50, 79; `tools/mix_vale.py`).
- Words checked free with Whisper run locally (`tools/hear.py`) after the Gemini key's cap (`LESSONS.md` 182).
- *The Sounds of Dune* (Warner Bros., 29 min), sent by the author on 28 Nov without comment, became a sound brief: "A documentary, not science fiction"; "Silence brings sound close"; "Take sound away at the turn" (`LESSONS.md`, "Sound: from The Sounds of Dune").

### Voices

- The planned route was designed voices (Gemini TTS or ElevenLabs) lip-synced on (`design/VOICE_BIBLE.md` §7).
- In practice the voices are Seedance's own, generated with the picture from each speaker's Voice DNA: "The voices will be the video model's: this take is their test" (Q04, 26 Nov) (`design/DECISIONS.md` row "Q04, the council").
- Limits found: "A voice paragraph does not set pitch"; two women came back within a semitone of each other (`LESSONS.md` 80, 97).

### Music

- **The choir** (movement I): three wordless choirs made locally with Stable Audio (`audio/choir/`; `audio/CREDITS.md`).
- **The song**: an original song with lyrics drives the montages, "as Arcane's songs do" (author, 25 Nov). Lyrics proposed by Claude: the hymn turned into "we would have you come down" (`design/SONG.md`).
  - A free local stand-in came back as "plain guitar rock". The author: "No is this arcan style of music!? ... Why are you doing the opposite of wgat I ask you it's not even like dune" (`LESSONS.md` 140).
  - Demo 1 made on the author's "Use gemini for this nah": Lyria 3.5, 3:03, every line sung, asked in D minor, came back in E-flat minor (`audio/song/SONG_demo1.mp3`; `design/SONG.md`; `LESSONS.md` 192).
  - Commercial terms of Lyria output and any watermark: "Not checked" (`design/SONG.md`).
- **The string theme**: for the hall, after the author asked "So do it mean we need a song like max Richter nature of daylight". Asked for five strings over a ground bass; Lyria 3.5 on "Use gemini", 2:55, came back in E major where E-flat minor was asked (`design/SCORE.md`; `audio/score/THEME_demo1.mp3`; `design/DECISIONS.md`).
- Cuts v30 to v32 exist in two versions: strings enter on her bare hand on the shard (A) or carry the whole hall (B); the author has not chosen (`edit/film_v32.md`).
- Music under talk: 25 dB down, 1.4 s moves, so lines stay clear (`LESSONS.md` 167).

### Mixing and loudness

- Movement I mastered to −18.7 LUFS (target −18), every join checked in 5 ms steps (`tools/mix_film.py`, `tools/qc_film.py`; `design/DECISIONS.md` row "cut v9").
- Later whole-film cuts: −19.6 LUFS (v17), −18.9 (v23), −19.2 (v27) (`edit/film_v17.md`, `film_v23.md`, `film_v27.md`).
- Cut v32a measured for this research with ffmpeg's ebur128: −19.6 LUFS integrated, loudness range 12.1 LU, true peak −1.9 dBFS.

### Deliverables (none finished)

| File (all local, in `out/review/`) | Length | What |
| --- | --- | --- |
| `film_v32a.mp4` (smaller copy `film_v32a_full.mp4`) | 5:15.2 | The latest cut, strings version A: Q01 to Q14 |
| `film_v32b.mp4` | 5:15.2 | The same, strings version B |
| `film_so_far_with_Q15.mp4` | 5:36.7 | Cut v32 then Q15's three takes raw, made for the author on 30 Nov |
| `I_bell_v9_A.mp4`, `I_bell_v9_B.mp4` | 1:04.1 | Movement I alone with the rebuilt sound |

- All at 992x432, 24 fps, matted 2.39:1 (ffprobe). The plan is 6:40; Q16 to Q26 were never made (`design/SHOTS.md`).

## 7. Lessons learned (15 of 274, short)

From `LESSONS.md` unless noted.

1. **Never attach the previs video to a generation.** The model copies its centred frames and flat light. Images and words only (38).
2. **Send the author's auteur prompt, every section, and check it against the template file** section by section, for what each section is for (39, 274).
3. **The model takes its light from the reference.** Relight a flat reference before attaching it; write exposure as a decision (41, 44).
4. **A master reference makes a plain shot.** For wides and aerials, make a still for that shot's camera with the subject in it first. For people, use the approved sheets (118, 124, 136).
5. **Whatever is in an attached image comes back.** Crop each reference to the one thing the shot needs (111, 115, 196, 234).
6. **The last shot gets squeezed.** Put the climax early and end on a quiet tail (3, 16, 113).
7. **Buy the untried thing alone, short.** The new hand action cost $1.10 alone; inside the scene's take it would have cost $4.63 (146, 170).
8. **Talk that works:** four phrases a take, set-ups from the film's own frames, lines on camera, nothing in the directions that could be read aloud (163, 189, 198, 204).
9. **Words draw things.** "Mirror" mirrored her face; a named lamp drew a lantern; say what is seen, not what must not happen (48, 73, 206, 242).
10. **Edit before paying for a pickup.** Paint-outs, composites and slowed frames mended takes for free (30, 47, 54, 173).
11. **The screenplay is not a shot list.** Cut falls, stumbles and ranks of extras before paying for them (139).
12. **A scene plays whole.** Critics' rules design the next takes; they are no licence to re-cut finished scenes; when the author prefers "the old version", restore it first (161, 162).
13. **A frame can pass every measurement and be a toy.** Depth before symmetry; watch the take at speed before describing it (272, 273).
14. **The model lays a drone under everything.** Keep its voices, rebuild its bed locally, and trust the meter and the author's ear (50, 79, 188).
15. **A quote is not the charge.** Read the balance before and after, and check the account's job list: other sessions spend on it (200, 202, 207, 251).

## 8. Visual material for the video

Committed means in git on `ccr-0244e8fe-7z8rbw`. Local means only in the gitignored `out/` (8.1 GB on this machine; `.gitignore`), so it will not exist on a fresh clone.

### Committed

| Path | What it shows |
| --- | --- |
| `refs/ENV_E01_cathedral.jpg` | The cathedral of Orison: white nave, columns into cloud, the dark bell in the open tower, one figure for scale. The film's opening image |
| `refs/ENV_E03_anvil-vale.jpg` and `refs/relit/ENV_E03_anvil-vale_low-light.jpg` | The valley below the floating mass, before and after the free relight |
| `design/boards/Q03A_v2_light_before_after.jpg` | That relight as one labelled before/after board: "the model takes its light from the plate" |
| `refs/CHAR_C01_serath.jpg` | Serath's three-panel character sheet (front headless, back, three-quarter face) on mid-grey |
| `refs/CHAR_C02_karst.jpg` ... `CHAR_C12_*.jpg` | The other eleven character sheets |
| `refs/PROP_P01_marriage-bell.jpg` | A prop sheet: the bell in four views with printed labels (shows why sheets are cropped) |
| `refs/SHIP_V01_flagship.jpg`, `SHIP_V02_ship-of-the-line.jpg` | The fleet: cathedral-shaped flying ships |
| `refs/CROWD_K0*.jpg` | Crowd line-ups (guests, admirals, refugees, armies, crew, terrace people) |
| `refs/candidates/` (150 previews) | Every reference take, approved or not: good for "five rounds of locations" |
| `refs/crops/`, `refs/frames/` | Crops actually attached to takes; first frames built from earlier takes (e.g. `refs/frames/Q04_open_cup.jpg`) |
| `refs/blockout/Q02A_blockout.mp4` ... `Q03B_blockout.mp4` | The colour-coded block-out videos, the method the author stopped ("Pls don't do that again") |
| `design/boards/Q04_board.jpg` | The council storyboard: six shots with lens, timing and staging notes, made from the film's own material |
| `design/boards/Q14_board.jpg` | The fleet storyboard: five shots, one composition each (symmetry, leading lines, depth, frame in a frame, silhouette) |
| `design/boards/Q01_refs.jpg` ... `Q15C_refs.jpg` | The reference boards shown to the author for each Go: the images in @Image order |
| `design/boards/SCORE_map.jpg` | Where the string theme lies against cut v29 |
| `grade/look_board.jpg` | Five shots in five columns: source, matched, Orison White, Bell Iron, Illuminated Vellum |
| `prompts/sent/*.txt` | All 41 prompts exactly as sent; good for an on-screen scroll of a real prompt |
| `audio/song/SONG_demo1.mp3`, `audio/score/THEME_demo1.mp3` | The Lyria song and string theme (rights not checked: see `design/SONG.md`) |
| `refs/candidates/STYLE_*.jpg` | The refused drawn-style test of Serath and the cathedral |

### Local only (`out/`)

| Path | What it shows |
| --- | --- |
| `out/review/film_v32a_full.mp4` | The latest cut (5:15). Best single source of finished frames |
| `out/review/film_so_far_with_Q15.mp4` | Everything made, 5:36.7, ending on the rejected wide |
| `out/review/Q15A_t1_magi2.mp4` (or `out/takes/Q15A_t1.mp4`) | The "just toy" wide: the great wheel square on, people in a row along the bottom |
| `out/review/Q14_scene.mp4` | The fleet comes down (32 s): gloved hand and shard, the fleet over the plain, gunports opening, the chalk-and-lamp shot, gunners at the port, armies looking up |
| `out/review/Q13_scene.mp4` | The truce scene, talk takes played whole (42.5 s) |
| `out/review/cloud_test_before.mp4`, `cloud_test_after.mp4` | A frozen cloud made to drift by editing (4 s each) |
| `out/review/Q03B_t1_vfx.mp4` | The rockfall re-authored from the take's own pixels |
| `out/review/Q03A_t1_vs_previs.jpg` | Block-out frames above, the take below: the previs copied into the picture |
| `out/review/I_bell_v1.mp4` and `I_bell_v9_A.mp4` | Movement I at its first cut and after the sound rebuild |
| `out/review/Q01_animatic.mp4`, `Q13_animatic.mp4`, `Q14_animatic.mp4` | Animatics the author approved before paying |
| `out/BOARD_character_sheets.jpg`, `BOARD_locations_round2.jpg` ... `round5.jpg`, `BOARD_props_*.jpg` | Contact boards of each reference round, as shown to the author |
| `out/takes/*.mp4` | All 36 raw takes |
| `out/review/film_v28_compositions_1.jpg`, `_2.jpg` | One frame of each of cut v28's 56 shots under a thirds grid |

Useful frames (approximate film times, from a contact sheet of `film_so_far_with_Q15.mp4` at 10 s steps; its first 5:15 is cut v32): the cathedral and bell (0:00 to 0:10); the bowl, the ox and the bell's hammer (0:20 to 0:40); the farmer and daughter running from the dust wall (about 0:50); the council close-ups and Serath at her arch (1:00 to 1:50); the underside of Orison with its chain (about 2:00); the yard with Marl and Karst (about 2:20); Serath at the inscribed slab (about 2:50); the warrants on the hall floor with the lamp (about 3:00); Serath and Karst close shots (3:10 to 4:30); the gloved hand and lamp (about 4:40); the fleet, the chalk and lamp, the armies looking up (4:48 to 5:15); Marl and Karst at the wheel (5:20 to 5:36).

To make a contact sheet of any render (free, local): `ffmpeg -i out/review/film_v32a_full.mp4 -vf "fps=1/10,scale=330:-1,tile=5x7" -frames:v 1 sheet.jpg`.

### Do not use in the video without checking rights

- `out/review/*_villeneuve_study.jpg`, `odyssey_compositions_study_*.jpg`, `Q14_composition_reel*_study.jpg`: frames from other people's films and reels (StillsLab and Instagram), kept out of the repo on purpose (`LESSONS.md` 104, 130; "Composition" sections).
- `out/review/style_test/`: holds the author's seven style pictures; three "carry an illustrator's signature" (`prompts/refs/STYLE_TEST.md`).
- The song and theme: Lyria terms for commercial use not checked (`design/SONG.md`).

## Sources not found or not applicable

- No FrameThrower use on this film (it starts with *D Word*).
- "Light belongs to the location" is from TWELVE, not this film.
- No Kling take; Mureka, MiniMax Music and ElevenLabs Music were proposed for the song but not used (`design/SONG.md`).
- No finished, released deliverable; no `edit/edit.json` (the README names one; the cuts use `edit/film_vNN.edl.json`).
- The README's status line ("pre-production", "Nothing to watch yet") is stale.
