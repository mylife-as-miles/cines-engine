# Research 07: the Claude Film studio (One Too Many, Autopilot, Long Distance)

For the explainer "How We Make Films with Claude", by Osita Miles.
Written 4 December 2026. Facts only, each with its source.

- **Reference state:** `origin/main` (tip `44ad09fb`, 1 Dec 2026). Read with `git show origin/main:<path>`.
- **Also read:** the production branches `origin/one-too-many` (2 commits), `origin/autopilot` (52 commits, 5–7 Nov 2026) and `origin/long-distance` (77 production commits, 23–27 Nov 2026), for commit dates and messages. Commit times are UTC.
- **Skill reference:** `.claude/skills/cines-engine/references/claude-film.md` (393 lines on main). It was written in `ddc72309` (19 Nov 2026) and changed only by `89b94b8d` ("Skill: what Long Distance taught", 27 Nov 2026). Cited below as "film ref §N".
- "(measured here)" marks a number I measured in this container on 3–4 Dec 2026, by loading each film's own engine headless (no picture render) or by reading the files.
- The working branch's tree (`ccr-0244e8fe-7z8rbw`) has One Too Many and Autopilot but not Long Distance. Long Distance is read from `origin/main`.
- Scratch folder used below, called `$X`:
  `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra`
- No paid or generating service was called for this note.

---

## 0. Ten lines

- Three short films sit on main in `claude-film/`: *One Too Many* (14:54), *Autopilot* (11:27) and *Long Distance* (8:37). Every frame is drawn by code on an HTML canvas. No image or video generator makes the picture.
- Osita wrote all three screenplays. Claude parses each one into numbered scenes, actions and lines, and never changes a word.
- Each look began as three rival looks, drawn as the same moments. For *One Too Many*, three judges scored "Negative Space" 125.5 against 113 and 107, and Osita confirmed it. For *Autopilot*, Osita picked "Through Glass".
- One function, `FILM.renderAt(t)`, draws any instant of a film. No random numbers, no clock. Ask for the same second twice and you get the same picture.
- The words set the timing. A subtitle holds for its recorded take plus 0.35 s. In *Long Distance* the mouths open with the voice, read 12 times a second.
- The three films hear differently. *One Too Many* shows its dialogue as moving type, with one spoken voice. *Autopilot* voices only the father's narration and a radio. *Long Distance* voices everyone and has no narrator.
- *Autopilot* went from an empty folder to a finished soundtrack in about ten hours (5 Nov 18:07 to 6 Nov 04:21), then a day and a half of revisions.
- *Long Distance* had three scored director's reviews. The third still said "not ready to lock". The picture locked as cut 4 after one more round of fixes. No fourth review is recorded.
- *Long Distance* was mixed with no music. Three days later Osita chose a sparse piano score: two cues cut from one take.
- Each film leaves its lessons in the handbook. *Long Distance* was merged at 09:04 on 27 November; what it taught was in the skill at 09:06.

---

## 1. What each film is

### 1.1 The three films at a glance

| | *One Too Many* | *Autopilot* | *Long Distance* |
| --- | --- | --- | --- |
| Folder (main) | `claude-film/one-too-many/` (311 files, 85.7 MB) | `claude-film/autopilot/` (262 files, 72.5 MB) | `claude-film/long-distance/` (260 files, 56.1 MB) |
| Story, in the files' words | Six friends as ink cut-paper silhouettes; "the extra guest is never drawn" | "Daniel, a phone by the kettle, the hottest day of the year", and his daughter Emily | "a man, a flat furnished for two, a girlfriend who lives in his phone. No narration." |
| Screenplay | "Screenplay by Osita Miles, 20 October 2026", 3,397 words; parsed to 9 scenes, 176 actions, 249 lines | "Written by Osita Miles, 19th October 2026", 2,045 words; 24 scenes, 113 actions, 52 lines | Transcribed from the author's PDF, 1,376 words "checked identical"; 15 scenes, 69 actions, 27 lines |
| Look | "Negative Space" | "Through Glass" (Look C) | "Grain and Gloss" (Look B) with "Half Empty"'s staging |
| Length | 893.945 s (14:54) | 687 s (11:27); YouTube cut 625.9 s (10:26) | 517.5 s (8:37.5) |
| Sequences / lines placed / shots (measured here) | 12 / 249 / 344 | 12 / 51 / 156 | 11 / 27 / 93 |
| Voices | One spoken voice, the Dispatcher (9 lines, Gemini TTS `en-gb-concierge-5`, phone-line filter). All other dialogue is kinetic type | Daniel's V.O. (Gemini TTS `en-gb-training-10`, 12 lines) and a radio presenter (`en-gb-podcaster-3`). Scene dialogue and Emily are on-screen type | Everyone voiced: him (`en-us-varo`), her (`en-us-tova`); the phone is her voice made dry |
| Score | 19 Lyria cues | 15 Lyria cues on one felt-piano figure | Two cues cut from one Lyria take, chosen last |
| Effects | Freesound CC0, 11 Stable Audio tension sounds, synth | 177 effects: local Stable Audio, CC0 from *One Too Many*, synth tones | Synthesised dry phone sounds; real sounds put in each room |
| Watchable in the repo | Yes: `player/one_too_many.html` + `.mp3` | Yes: `player/autopilot.html` + `.mp3` | No player. The master is not in git |

Sources: each film's `README.md`, `design/screenplay.txt` (or the transcribed screenplay), `design/DECISIONS.md`, `audio/README.md`, `film/script.json`; lengths and counts measured here with the films' own `tools/film.js` (section 6.2). Folder sizes measured here from `git ls-tree -l origin/main`.

### 1.2 Timing per sequence (measured here)

*One Too Many* (`FILM.total` 893.945 s):

| Seq | Title | Start (s) | Dur (s) |
| --- | --- | --- | --- |
| Q01 | Cold open | 0 | 31.995 |
| Q02 | Earlier, then the title | 31.995 | 23.625 |
| Q03 | Arrivals | 55.620 | 89.465 |
| Q04 | The party | 145.085 | 46 |
| Q05 | Seven hands | 191.085 | 97.7 |
| Q06 | Five | 288.785 | 66 |
| Q07 | The crash | 354.785 | 73.85 |
| Q08 | The count and the hand circle | 428.635 | 91.71 |
| Q09 | The photo | 520.345 | 54 |
| Q10 | The kitchen | 574.345 | 112 |
| Q11 | The lighter | 686.345 | 88 |
| Q12 | Two | 774.345 | 119.6 |

*Autopilot* (`FILM.total` 687 s):

| Seq | Title | Start (s) | Dur (s) | Lines | Shots |
| --- | --- | --- | --- | --- | --- |
| Q01 | Dawn | 0 | 40 | 3 | 5 |
| Q02 | The counter | 40 | 30 | 0 | 6 |
| Q03 | The routine | 70 | 42 | 2 | 15 |
| Q04 | Breakfast | 112 | 66 | 8 | 14 |
| Q05 | The mirror | 178 | 68 | 6 | 12 |
| Q06 | The journey | 246 | 44 | 2 | 14 |
| Q07 | 8:32 | 290 | 54 | 6 | 11 |
| Q08 | Midday | 344 | 72 | 7 | 20 |
| Q09 | The hottest hours | 416 | 58 | 1 | 15 |
| Q10 | 5:37 | 474 | 62 | 4 | 11 |
| Q11 | Where's Emily? | 536 | 84 | 10 | 25 |
| Q12 | The door | 620 | 67 | 2 | 8 |

*Long Distance* (`FILM.total` 517.5 s; the plan in `design/SEQUENCES.md` was 548 s, 9:08):

| Seq | Title | Start (s) | Dur (s) |
| --- | --- | --- | --- |
| Q01 | The pillow | 0 | 51 |
| Q02 | Good morning | 51 | 21.5 |
| Q03 | Face down | 72.5 | 26 |
| Q04 | Send me one | 98.5 | 38.5 |
| Q05 | The voice message | 137 | 30 |
| Q06 | The waterfall | 167 | 58.5 |
| Q07 | Goodnight, good morning | 225.5 | 15.5 |
| Q08 | The knock | 241 | 66 |
| Q09 | The makeup bag | 307 | 58 |
| Q10 | You didn't forget | 365 | 80.5 |
| Q11 | Are you there? | 445.5 | 72 |

### 1.3 Code size (measured here)

| | *One Too Many* | *Autopilot* | *Long Distance* |
| --- | --- | --- | --- |
| Kit JS | 1,190 lines | 1,598 lines | 3,133 lines (`otm.js` plus `look_b.js`, "GG") |
| Film JS (without `script.js`, `sfx_map.js`) | 19,490 lines | 15,353 lines | 10,655 lines |
| Of which sequences | 10,079 lines | 3,558 lines | 3,030 lines |
| Character rig `film/rig.js` | 129,636 bytes | 213,426 bytes | 218,102 bytes |
| Sets | yard, hall, living, table, kitchen, title (`FILM.md`) | 10: bathroom, bedroom, car, carpark, city, house, kitchen, nursery, office, roads | 6: bathroom, bedroom, bus, living, office, stairwell, plus `phone.js` |
| Tools | 30 files, 1,141 lines | 22 files, 1,179 lines | 34 files, 2,263 lines |

`kit/otm.js` and `kit/figures.js` are byte-identical in *One Too Many* and *Autopilot* (measured here; film ref §2: "Never edit").

### 1.4 Dates and commits

**How the films reached main.** Main's first commit `0ee2a3aa` (8 Nov 2026) already holds both early films under `films/` (573 of its 630 files). Its copies are identical to the tips of `origin/one-too-many` and `origin/autopilot` (measured here: `git diff` is empty). On 19 Nov `ddc72309` ("Six studios and the cines-engine studio skill") renamed `films/` to `claude-film/`. *Long Distance* came in by a real merge, `730a3bf6`, on 27 Nov.

***One Too Many*** (`origin/one-too-many`):
- `123d8191` "Initial commit", Osita Miles, 5 Nov 2026 18:35 +0100.
- `e77224e9`, Claude, 5 Nov 17:46 UTC: "One Too Many: the animated film by Osita Miles … moved here from" another of the author's repositories (`films/one-too-many`). 311 files, +97,341 lines: engine, Negative Space look, 12 sequences, sound engine, the opus-sound-layer mix, Lyria 3.5 score, the Dispatcher (Gemini TTS), the Stable Audio tension layer, earshot QA, player, style frames, thumbnails and poster.
- So its making is not in this repo's history. It arrived finished. (Do not name the source repository on screen.)

***Autopilot*** (`origin/autopilot`, 52 commits):

| Commit | When | What |
| --- | --- | --- |
| `25146e99` | 5 Nov 18:07 | Folder, the screenplay verbatim, the looks brief |
| `d22a9699` | 18:13 | Decisions (ends on "Autopilot disengaged.", no end card); four voices shortlisted |
| `ed3c7418` | 18:19 | "the 13 V.O. lines voiced in en-gb-training-10 (Winchester), chosen by the author"; the radio's two lines |
| `ac4cfd21` … `1dbbd9a4` | evening | The three looks in progress |
| `3b76b678` | 19:28 | Three looks and the board |
| `e50bf3a3` | 19:51 | Look C chosen, with three changes: no letterbox, no title/slate, subtitles in the picture |
| `e8142203` | 20:21 | Engine ported; 52 lines; `FILM.md`, `SEQUENCES.md` |
| `6ae86a32` | 20:53 | End card added at the author's request (Q12 72 s). Freesound refuses the machine, so `sfx_gen.py` |
| `c404ce49` | | earshot checks of the sounds |
| `9d246e47` | | The rig: 3D skeletons drawn flat; pose tweens snap at the midpoint |
| `649a5619` | | Car park, office, city sets; the layer cache budgeted by memory (~72 frames, not 48 entries) |
| `31ca2e61` | | Home sets; honest frame times (Chrome batches canvas work) |
| `870a2032` | | Score plan, 15 cues |
| `078f1b5f` | | All 15 cues ("generated after the restart"; the heat cue re-taken) |
| `06d55314`, `c2551828` | | Q01–Q07 |
| `c4b3194d` | 6 Nov 02:44 | Q11, Q12; the flash-cut fix |
| `44454d4a` | | Q08–Q10: all twelve sequences |
| `99132928` | | `build_mix.py`, sound map, synth tones, player bundle |
| `35955f6b` | 04:21 | The finished soundtrack, player and documentation (177 effects; QA −18.21 LUFS, −2.17 dBTP, voice 13.8 LU) |
| `79f566fc` | | Thumbnails A and B |
| `ed2ef279` | 05:01 | Thumbnails C, D, E "in One Too Many's idiom" |
| `8e8a03f3`, `c7e5df5b` | | E2 and C2, the author's choices ("NOBODY ANSWERED." at the top) |
| `b5a9b738` | 05:37 | Cut "Autopilot disengaged."; refrain deepened; Q12 67 s; film 11:27 |
| `4987f077` | | "re-rendered from 10:03 to the end and spliced on at a keyframe (16,488 frames, frame-exact)"; QA −18.20 LUFS, −2.16 dBTP, 13.6 LU |
| `8b4289a0` | 7 Nov 11:13 | The YouTube cut's edit list and tools |
| `c33e395c` | | `seed_t0` fix (room-tone loops kept their seeds in the cut) |
| `784bdc58` | | Thumbnails D2 and F, to test against C2 |
| `d8beac32` | 7 Nov 13:00 | Every subtitle names its speaker ("the re-rendered films follow") |

***Long Distance*** (`origin/long-distance`, 77 production commits, 23 Nov 19:47 to 27 Nov 09:04):

| Commit | When | What |
| --- | --- | --- |
| `68cd8517` | 23 Nov 19:47 | Screenplay transcribed from the author's PDF, 1,376 words checked identical; `parse_script.py` extended; 15 scenes, 69 actions, 27 lines; the source prose kept beside it |
| `1fed402f` | 22:08 | Decisions (no narration; all voiced; the phone in her voice, dry). `LOOKS_BRIEF.md`: The Glow, Grain and Gloss, Half Empty |
| `d27acec1` | 23:37 | First review of the looks |
| `62c12aa2` | 24 Nov 03:20 | Look chosen: B with C's staging |
| `1719cc44` | 04:55 | Voice audition (`tools/audition.py`; Gemini or ElevenLabs; each take checked by speech recognition) |
| `22cef460` | 05:16 | Cast; 27 lines voiced; key lines in three takes ranked by earshot; L008 reuses L005's take sample for sample; `readthrough.mp3` |
| `b3011d29` | 05:23 | Engine ported; the gloss layer `c.gl` drawn after the finish; one subtitle style with a bold name; `SEQUENCES.md` plans 11 sequences (9:08) |
| `a9e0f9b3` | | `PHONE` module: 11 screens, 14 demos, each under 100 ms |
| `fa19cf03` | | Rig plus lip sync (`tools/voice_env.py` → `audio/voice_env.js`, mouth openness 12 times a second; the phone is never lip-synced); 27 demos, 41–99 ms |
| (several) | 07:27–07:36 | The Q sequences |
| `2a17f4da` | | `export.js --crf`; keeps one copy |
| `2676c4dd` | 08:41 | Review of rough cut 1 |
| `a5e0d9bd` | | `--no-join`: keep the segments as the master |
| `a95e9644` | 11:17 | Review of cut 2 |
| `7fd04f60` | | One man and one woman in every picture |
| `a327e95f` | 13:04 | "review of rough cut 3 (the last round before picture lock)" |
| `9e2c0ec9` | 13:24 | Q09 to Q11 pre-lock fixes |
| `88de17fc` | 14:09 | The soundtrack mixed to the locked picture, no music (−18.17 LUFS, −2.71 dBTP) |
| `fe4f1fe9` | 16:49 | Four thumbnails a–d from the film's own frames |
| `33c4e819` | 19:21 | e and f "in One Too Many's idiom (the author's favourite)"; f is the poster "SHE ALWAYS ANSWERS." |
| `c473e290` | 27 Nov 08:29 | "a sparse score, chosen by the author (two cues from one Lyria take)" |
| `7c816f5b` | 08:33 | README |
| `0464fec4` | 08:38 | Cap the 1080p encode at 5.5 Mbps |
| `14b500aa` | 09:04 | The master's checks |
| `730a3bf6` | 09:04 | Merge into main |
| `89b94b8d` | 09:06 | "Skill: what Long Distance taught" |

Measured here from those timestamps: *Autopilot* took 10 h 14 min from its first commit to its finished soundtrack (`25146e99` → `35955f6b`). *Long Distance* took 18 h 22 min from the screenplay to the soundtrack mixed on the locked picture (`68cd8517` → `88de17fc`).

### 1.5 What is different between the three

| | *One Too Many* | *Autopilot* | *Long Distance* |
| --- | --- | --- | --- |
| Words on screen | Kinetic type: eight "type voices" (`kit/dialogue.js`, `OTM.say`); each speaker enters differently (Scott types at 35 ms a character, Angelo deals at 160 ms a word, the Dispatcher at 2.8 words a second) | Subtitles in the picture, Libre Franklin; every subtitle names its speaker (added last) | One subtitle style, Libre Franklin 500 44 px cream `#F3ECDD`, the name in 700; the phone is labelled "Her:" too |
| Frame | The letterbox is the film's master counter: 1.78 → 1.85 → 2.00 → 2.20 → 2.39 → 2.76 → blown away → 1.78 | Full 16:9 (no letterbox, by the author's change to Look C) | Frames split into "his half and the empty half"; the phone always in the empty half |
| How the look was chosen | Three pitches, three judges; author confirmed | Three looks on one board; the author chose C with three changes | Two independent reviews both recommended B; chosen with C's staging (the file does not say who chose) |
| Effects source | Freesound CC0 (scraped; Openverse timed out) | Freesound refused the machine: local Stable Audio, CC0 from *One Too Many*, synth | Synthesised phone sounds, dry; real sounds convolved with each room |
| Score | 19 cues; Lyria 3.5 plus `lyria-3-clip-preview` for four short ones | 15 cues on one felt-piano figure (D major, ~72 bpm) | Mixed with none; then two cues from one take |
| Reviews | Three reviewers merged into `design/film_review.json` | "After a review" (no review file) | Looks review, then three scored cut reviews |
| Cuts | Director's cut only | Director's cut and a YouTube cut | Locked cut 4 only (`tools/youtube_cut.py` is ported but there is no `cuts/` folder) |
| Delivery | Player page + MP3 (112 kb/s) | Player page + MP3 (160 kb/s); 1080p and 720p YouTube encodes | 1080p master, CRF 20 capped at 5.5 Mbps, sent to the author; no player |
| Made in this repo | No (moved in finished) | Yes, 5–7 Nov | Yes, 23–27 Nov |

Sources: the three `README.md`, `FILM.md` and `design/DECISIONS.md` files; `kit/dialogue.js`; film ref §5–6.

---

## 2. How a Claude Film is made, end to end

Film ref §1 lists the phases in *Autopilot*'s order: 0 Script · 1 Looks brief · 2 Voices early · 3 Three looks in parallel · 4 DECISIONS with the author · 5 Engine and plan · 6 Rig and sets · 6b Sound plan · 7 Sequences Q01–Q12 · 8 Sound build · 9 Export picture `--no-audio`, then mux · 10 Player · 11 Thumbnails · 12 Review revisions · 13 Other cuts. The sections below follow that order.

### 2.1 Story and script

- The author writes the screenplay. It goes in verbatim as `design/screenplay.txt`. `python3 tools/parse_script.py` turns it into `film/script.json` and `film/script.js`, with ids `S##` (scenes), `A###` (action) and `L###` (dialogue). Source: film ref §1 phase 0.
- *Long Distance* came as a PDF. It was transcribed and "1,376 words checked identical"; `parse_script.py` was extended for it; the author's source prose (`design/source_first_person.txt` and a merged version) is kept beside it. Source: `68cd8517`.
- Definition of done includes "every assigned line plays verbatim at the right moment". Source: film ref §6.
- Cutting a line is the author's call. *Autopilot*'s screenplay ends on "Autopilot disengaged."; "After a review, the author cut" it (`design/DECISIONS.md`, Ending row; `b5a9b738`). That is why 52 lines were parsed and 51 are placed (measured here; the match is my inference).

### 2.2 Looks and alt-looks

- **The brief.** `design/LOOKS_BRIEF.md` (*Autopilot*): three looks, A WHITE HEAT, B BRIGHT DAY, C THROUGH GLASS, each drawn as the same three moments: THE COUNTER, THE MIRROR, THE DOOR. Non-negotiables: restraint, verbatim, craft, code only. Each frame is rendered with `node tools/shoot.js src/A1_counter.html frames/A1_counter.png`, then converted to JPEG. "Three rounds or more" of critique. Never edit the kit.
- **In parallel.** "Three agents work in parallel, one per look" (film ref §1 phase 3). Each looks at its own frames "like a film art director" for at least three rounds, "stop only when it is genuinely striking" (film ref §6).
- ***One Too Many*.** Three pitches: Negative Space, One Rod Too Many, Recount. Three independent judges scored them on story, buildability and craft. Totals 125.5, 113, 107 (`design/judges.json`: Negative Space 43 / 42 / 40.5; One Rod 38 / 36 / 39; Recount 34 / 37 / 36). "The author chose it" (`README.md`). The design trail: `proposals.json`, `judges.json`, `final_spec.json` (a 45-beat map of the film), `negative_space.json`, `sequence_briefs.json` (12). The losing looks are drawn too: `alt-looks/P1–P3` (One Rod Too Many) and `R1–R3` (Recount), compared in `frames/BOARD_three_looks.jpg`.
- ***Autopilot*.** The board `frames/BOARD_looks.jpg`. The author chose C, Through Glass, with three changes (`e50bf3a3`).
- ***Long Distance*.** The Glow, Grain and Gloss, Half Empty, drawn as the pillow, the waterfall, and "between". Two reviewers (an art director; a cinematographer and story editor) saw only the nine frames and the brief. Both recommended B (`design/REVIEW_looks.md`). Chosen: B with C's staging (`62c12aa2`).
- **Grain and Gloss** (`design/look_b.md`): real things are cut paper with grain; heads and hands are sculpted signed-distance shapes (`GG.head`, `GG.hand`). The phone is "gloss", drawn after grain, fibre and vignette. Pure `#FFFFFF` and `#000000` appear only in the gloss; the real world stays between paper `#ECE3D0` and ink `#11141E`. Screen light is the only unbanded light.
- **Negative Space** (`KIT.md`, `FILM.md`): at most four colours a shot plus ink; ink covers 40–92 % of the frame; "counting is the visual grammar"; ember `#FF9440` only for the Extra.

### 2.3 Decisions with the author

- Every choice is a row in `design/DECISIONS.md`, with who decided and when. Skeleton in film ref §1.
- *Autopilot*'s rows: Ending, Daniel's V.O., Radio presenter, Scene dialogue, Emily, Restraint, YouTube cut, Look, Frame, On-screen text, Subtitles, Title, Build.
- Examples of the author's decisions, quoted from the files:
  - *Autopilot*: "The author first chose no end card, then asked for one." Emily's lines stay as type: "a synthetic four-year-old's voice is more likely to sound wrong than moving." Restraint: "We do not see inside."
  - *Autopilot*: every subtitle names its speaker, at the author's request (`d8beac32`).
  - *Long Distance*: cast "chosen by the author by ear"; music "chosen by the author on 27 November 2026 (the other choice was no music)"; "Merge to `main` after the master (the author, 27 November 2026)".

### 2.4 Voices, early

- Voices come before the engine, so the timing can hang on real takes (film ref §1 phase 2).
- Gemini TTS `gemini-3.8-flash-tts`, one request per line, with a direction for each line (film ref §4; `tools/vo_tts.py`).
- *Autopilot*: four British voices aged 37 or 38 auditioned; the author chose `en-gb-training-10` (Winchester). The three "My phone was on the counter." lines were re-voiced after the review: `audio/vo/refrain_v2.json` records L047 at 10:05 (take V09d), L049 at 10:14 (V10c, earshot 6.7 against the old take's 3.4, with a 0.63 s gasp) and L050 at 10:56 (V11b, "My phone was..." then a 1.2 s breath, lifted 2.5 dB). Why: "A review found the three … lines carried the same weight".
- *Long Distance*: `tools/audition.py`, five candidates per role, each reading six lines, takes checked by speech recognition (`1719cc44`). `audio/audition/audition.json`: four Gemini voices and one ElevenLabs voice per role (him: `en-gb-csagent-5`, `en-gb-podcaster-1`, `en-us-varo`, `en-us-tutor-22`, ElevenLabs "Chris"; her: `en-gb-tutor-12`, `en-gb-csagent-4`, `en-us-tova`, `en-us-zuri`, ElevenLabs "Lily"). The reels `him_1..5.mp3` and `her_1..5.mp3` are committed. The author picked reel 3 for both: Gemini `en-us-varo` and `en-us-tova`.
- *Long Distance*: key lines in three takes, ranked by earshot; L008 reuses L005's take "sample for sample"; a 119.3 s `audio/vo/readthrough.mp3` (duration measured here) (`22cef460`).
- *One Too Many*'s Dispatcher: 9 lines, `en-gb-concierge-5`, filtered to a phone line, 300 Hz–3.4 kHz (`audio/README.md`).

### 2.5 The kit: characters, sets, `KIT.md`

- `KIT.md` is "the style doctrine and the drawing API. Read this first." (*One Too Many* `README.md`).
- `kit/otm.js`: palette, seeded random numbers and noise, cut-paper shapes, posterised light, rim light, the ember lightbox, the frame compositor (halation, grain, fibre, vignette, letterbox). `kit/figures.js`: procedural silhouettes for the six friends. Both are shared and never edited, "because parallel agents use them at once. Put helpers in `kit/look_x.js` or your own file" (film ref §6).
- Each film adds its own look file: `kit/look_c.js` (*Autopilot*, `LC`), `kit/look_b.js` (*Long Distance*, `GG`).
- **The rig** (`film/rig.js`): "3D skeletons drawn flat; pose tweens snap at the midpoint" (`9d246e47`). *Long Distance* added lip sync to it (`fa19cf03`) and a note that her age reads at the visit ("rig, age 0.6", `d6abbfcd`).
- **Sets**: one file per set, tested alone with `node tools/set.js car 1` or `settest.html?set=` (film ref §2–3).
- *Long Distance*'s phone is its own module, `PHONE`: 11 screens, 14 demos, each under 100 ms (`a9e0f9b3`).

### 2.6 The engine: `film/`, `renderAt`, sequences

- **Deterministic.** "`FILM.renderAt(t)` draws any instant … never use `Math.random` or `Date`" (film ref §1, the FILM.md skeleton). Randomness comes from `OTM.rng`, `vnoise` and `fbm`, all seeded.
- **The timeline.** `FILM.seq({id, title, dur, setup(), lines:[…], sound(S){…}, shots:[{at, name, draw(c, st, lt), post, fade(st,dur)}], post})`. "The film is the sequences back to back; `s.start` is computed on registration and `FILM.total` is the sum. A shot lasts until the next shot's `at`." (film ref §2).
- **The draw context** `c`: the canvas `c.g`, the unit `c.em`, the camera `c.camera`, and a layer cache `c.cache` (an LRU budgeted by memory, `72*W*H`, at most 240 entries). *Long Distance* adds `c.gl`, the gloss layer drawn after the finish. Flash cuts use `FILM.drawShot`. Animation helpers: `FILM.key`, `seg`, `twos` (film ref §2).
- **Harness pages**: `film/index.html` (the player), `headless.html?only=Q05` (one sequence), `settest.html?set=` (one set).
- **Budgets**: under 60 ms a frame (*One Too Many*), 80 ms (*Autopilot*). *Long Distance*'s rig demos ran 41–99 ms (`fa19cf03`); its style frames take 6–9 s each (`design/look_b.md`).
- **Look at the work**: `node tools/frame.js Q05 45.6 out/q05.png` (one frame, sequence time; `ALL` for film time), `node tools/strip.js Q05 1` (a sheet every second with ms per frame), `node tools/set.js car 1` (film ref §3).

### 2.7 Words anchoring: how picture and type hang on the lines

- **Line level, in all three.** Each sequence lists its `lines`; "Each line id appears exactly once, in screenplay order." Subtitle timing: "0.12 s fade in; hold = take + 0.35 s (voiced) or `max(1.3, 0.55 + 0.062×chars)` (read); 0.25 s out." (film ref §5).
- ***One Too Many*'s type** has its own rhythm per speaker (`FILM.md`): Scott types at 35 ms a character, Deena cuts on, Angelo deals at 160 ms a word, Kay fogs on at 22 ms a character, Christof's marquee at 25 ms a letter, Marina's grid at 28 ms a character, the Dispatcher at 2.8 words a second. Hold = `max(0.9, 0.35 + 0.055×chars)`.
- ***Long Distance*'s lip sync**: `tools/voice_env.py` reads each take and writes `audio/voice_env.js`, mouth openness 12 times a second. The phone is never lip-synced (`fa19cf03`).
- **Cuts respect the takes.** `youtube_cut.py` "refuses overlaps and any span touching a voiced take (from −0.12 s to take + 0.35 s)" (film ref §5). "A speaker label must never change a subtitle's timing (cuts were planned around those timings)" (film ref §6).
- **Word level is not in these films.** Film ref §8, "Time is a word", recommends naming timings after spoken words so a new take retimes the picture: "The films already key subtitles to takes; extend it to picture beats." That was first done in the POV explainers (`cf8ede1a`, "word-anchored kits"), not in the three films.

### 2.8 Sequences

- `design/SEQUENCES.md` plans each sequence; `FILM.md` is the engine doc (film ref §1 phases 5 and 7).
- *One Too Many*'s cadence (`FILM.md`): average shot 4 s in Act 1, 2.4 s after the crash, 1.3 s in the kitchen; the lighter standoff is one ~50 s take. Flash safety: at most 3 flashes a second. "Violence is shape and implication."
- *Autopilot* built Q01–Q07, then Q11–Q12, then Q08–Q10 (`06d55314`, `c2551828`, `c4b3194d`, `44454d4a`).
- *Long Distance*'s sequences were committed 24 Nov 07:27–07:36, then rebuilt through three review rounds.

### 2.9 Sound: narration or dialogue, score and effects

- **Sound by name.** Each sequence's `sound(S)` calls `S.bed`, `S.cue`, `S.silence`, `S.hole`, `S.duck`. A cue sheet is exported, mapped to files in `sound_map.json`, and mixed by the opus-sound-layer `mix.py` (film ref §4).
- **The mix**: `uv run tools/build_mix.py --mix --mux [--cut youtube]`. Targets −18 LUFS integrated, a −2 dBTP limiter, the bed ducked 9 dB under voice; sample peaks held at −3 dBFS before the AAC encode, because "The AAC encode overshoots transients" (film ref §4, §6).
- **Effects.**
  - *One Too Many*: real CC0 recordings from Freesound ("fire, glass, a scream, laughter, cards, footsteps, a heartbeat, a doorbell, the gas, the explosion"; `README.md`); 11 Stable Audio tension sounds via Soundbox, about a minute each, 10 passed first time; "No crowd": the walla "read as chanting" and was cut (`audio/README.md`).
  - *Autopilot*: "Freesound and its CDN refused the Autopilot machine, and Openverse timed out → generate locally (Stable Audio)" via audio.cpp, 14–23 s a sound; tiny foley from CC0 recordings (film ref §6; `6ae86a32`). Cue sheet: 72 beds, 199 cues, 4 ducks; world silence from 644 to 687 s (`audio/README.md`).
  - *Long Distance*: phone sounds synthesised and dry, all phone lines at −16 LUFS; real sounds convolved with each sequence's room (flat RT 0.45 s); the laugh is TTS take 6 of 9; the knocks are set "at a designed level"; app_open, chewing, swallow and zip are "silent on purpose" (`audio/README.md`).
- **earshot**, the local ear model, checks sounds by description. It changed decisions: in *One Too Many* the title typing "read as footsteps" (64 %) and was replaced by a 0.85 s typewriter burst (83 %); the explosion layering was kept (97 %) (`audio/README.md`). In *Autopilot* the breakfast and mirror cues read "sad" (75 % / 72 %) and were re-taken bright (98 %).
- **Score.** Lyria 3.5 (paid, about $0.08 a cue, `references/sound.md`). Quirks: "returns about 60 s regardless of the asked length and ignores prompt timestamps → window each take. Tuning drifts → measure and retune" (film ref §6).
  - *One Too Many*: 19 cues, from 6 spotters, a lead composer, a story critic and a technical critic; two prompts blocked (M03, M10d) and reworded; all 19 matched their brief (86–99 %); tuning 0 to +36 cents off.
  - *Autopilot*: 15 cues on one felt-piano figure, D major, about 72 bpm.
  - *Long Distance*: three takes of one prompt (`T1`–`T3`, never placed); T2 chosen at 79 % for "very soft, slow, sparse solo piano…", "the only clean natural fade" (to −88 dB); retuned 9 cents; 72.72 s. M01 under the waterfall (Q06, 3:17.5–3:45.5) from 1.0 s into the take at −17 dB; M02 after the last "I love you too." (Q11, 7:57–8:23.5) from 46.22 s at −15 dB, its natural fade landing on the cut to black (`audio/score_plan.json`, `DECISIONS.md`).
- **Designed silence** (*Long Distance*): Q10 drops 9 dB over 3 s; about 1.4 s of nothing; the app opens with no ring; the black and the title are digital silence (`audio/README.md`).
- **The score as a hook**: `build_mix.py` reads `audio/score_plan.json`; "an empty list builds the film without music", so the author could choose the score after the picture and mix were locked (film ref §6).
- `audio/LISTEN.md` lists the moments a human must judge by ear. *Long Distance*'s says "Claude cannot hear."

### 2.10 Export, master and loudness

- **Capture**: Playwright Chromium, headless. Each frame is `FILM.renderAt(t)`, then `canvas.toDataURL('image/jpeg', 0.93)`, piped into ffmpeg (`image2pipe`, libx264 CRF 18). Workers render contiguous ranges; segments are joined by concat. About 3.4 frames a second per worker; *Autopilot*'s 16,488 frames take about 27 minutes with 3 workers (film ref §2).
- **Command**: `node tools/export.js out/autopilot_picture.mp4 --workers 3 --no-audio [--from --to --scale --only]`, then mux the mix (film ref §3).
- **Late changes**: re-render only from the change and splice at a keyframe (`4987f077`: "re-rendered from 10:03 to the end … 16,488 frames, frame-exact").
- ***Long Distance*'s master**: `node tools/export.js out/long_distance_1080p_picture.mp4 --workers 3 --crf 20 --maxrate 5.5M --no-audio --no-join` ("about 40 minutes on four cores"), `uv run tools/build_mix.py --mix`, then an ffmpeg concat mux (`README.md`). Why the cap: "the paper grain pushed an uncapped CRF 18 1080p encode past 40 Mbps (about 2.8 GB for 8:37; the first render filled the disk at 45 %)". Capped, it came to 5.6 Mbps and 360 MB, under the 400 MiB send limit (film ref §6; `0464fec4`). Keep `out/export_tmp/` segments: "deleting them costs a 30–40 minute re-render".
- **QA** with `uv run <sound-layer>/scripts/qa.py`: offset, loudness, true peak, voice level over the bed, sync per frame, audibility, music dips (film ref §6).

| QA | *One Too Many* | *Autopilot* | *Long Distance* master |
| --- | --- | --- | --- |
| Loudness | −18.17 LUFS | −18.20 LUFS | −18.29 LUFS |
| True peak | −1.78 dBTP (`README`; research 03 has −1.86 from `qa-report.json`) | −2.16 dBTP | −2.75 dBTP |
| Voice over bed | 15.0 LU | 13.6 LU | 29.8 LU |
| Other | sync 787/788; audible 561/864; music "fail" on planned quiet | 177 effects | sync 28 effects; 32 pass audibility, 86 fail (58 are phone taps) |

Sources: each `audio/README.md`; `35955f6b`, `4987f077`, `14b500aa`.

### 2.11 Title, end card, thumbnails

- *Autopilot*: "One small title on black at the very start ('AUTOPILOT', 'A film by Osita Miles'), before the alarm, and the end card after the last black" (`DECISIONS.md`).
- Thumbnails are drawn from real film frames: `src/THUMB_youtube*.html` load the engine, call `FILM.renderAt`, and add heavy outlined type; variants by `?v=a|b|c|c2|d|d2|e|e2|f` (film ref §5). 1280×720.
- The author preferred posters in *One Too Many*'s idiom to frame grabs: *Autopilot*'s C2 and E2 ("NOBODY ANSWERED."), *Long Distance*'s e and f ("SHE ALWAYS ANSWERS."). Written into `references/claude-youtube.md` by `89b94b8d`.

### 2.12 Reviews and fix rounds

- ***One Too Many***: three reviewers, merged into `design/film_review.json`: 45 fixes across 13 entries, two sequence gains (Q05 +6 dB, Q12 −8 dB). "Every 'must' is kept"; "Where the reviewers disagreed I chose one fix". Type raised from 18–26 px to 48 px on a 7:1 matte (film ref §1).
- ***Autopilot***: "After a review" the author cut the last line and the refrain was re-voiced (`DECISIONS.md`, `refrain_v2.json`). No review file is committed.
- ***Long Distance***: a fixed rubric, fresh reviewers each round.

| Round | Length | Reviewers | Result |
| --- | --- | --- | --- |
| Looks | 9 frames | art director; cinematographer and story editor | Both recommend B; defects per frame; a second round of fixes |
| Rough cut 1 | 9:08 | a director; an animation supervisor and editor | Story, twist and look hold; "the bodies do not"; about 45 s of dead holds; 18 fixes |
| Rough cut 2 | 8:45 | fresh director | 9 fixed, 9 partly. Story 7, Twist 6, Acting 4, Staging 4, Look 7, Restraint 7, Ending 7. "not ready to lock" |
| Rough cut 3 | 8:43 | fresh director | 7 fixed, 8 partly. Story 8, twist 7, acting 5, staging 5, look 7, restraint 7, ending 6. "I believed the relationship until the door. There's plenty for a second watch." "not ready to lock"; 9 items |
| Pre-lock fixes | | | `9e2c0ec9`, `8c8d8ee3`, `d6abbfcd`, `32c2588c` |
| Cut 4 (locked) | 8:37.5 | none recorded | Mixed at 14:09 the same day |

Sources: `design/REVIEW_looks.md`, `REVIEW_cut1.md`, `REVIEW_cut2.md`, `REVIEW_cut3.md`.

### 2.13 Cuts: the YouTube cut (*Autopilot* only)

- "A second, shorter cut (10:26) for YouTube, kept beside the director's cut (11:27): no title card, so it starts on the 6:14 alarm, and about 61 s of wordless shot tails trimmed". "The author kept the twist protected: no cold open, no added line, and breakfast, the mirror and the ending untouched" (`DECISIONS.md`).
- `cuts/youtube.json`: 32 spans, 61.1 s removed; 687 − 61.1 = 625.9 s. The first span is [0, 4.5], "Q01 the title card" (measured here).
- `python3 tools/youtube_cut.py --picture` makes the frame-exact cut (spans to whole frames, `ceil(t*24)`); the mix is rebuilt from the remapped cue sheet; `seed_t0` keeps untouched scenes sounding the same (`c33e395c`).
- Delivered 1080p at about 4.6 Mb/s (379 MB) and 720p at about 0.48 Mb/s (38 MB) (film ref §5).

### 2.14 The player

- `python3 tools/bundle.py` writes one HTML page holding the engine; the MP3 beside it drives the clock (film ref §5).
- `player/one_too_many.html` 2,733,797 bytes + `one_too_many.mp3` 12,516,045 bytes (893.976 s, 112 kb/s).
- `player/autopilot.html` 2,462,266 bytes + `autopilot.mp3` 13,741,005 bytes (687.024 s, 160 kb/s).
- *Long Distance*: `player/` holds only `.gitkeep`.
- Why small: artifact pages allow 16 MB a file (film ref §6).

---

## 3. What each film taught the handbook

The handbook (`references/claude-film.md`) was written on 19 Nov "from the productions' own files and the sessions that made them" (`ddc72309`), so *One Too Many*'s and *Autopilot*'s lessons went in at once. *Long Distance*'s went in with `89b94b8d`, two minutes after its merge: "Written on main after the film was signed off and merged, as the way of working asks."

| Lesson (film ref §6) | From |
| --- | --- |
| Crowd walla read as chanting: cut it | *One Too Many* (`audio/README.md`) |
| Title typing read as footsteps: replace it (earshot) | *One Too Many* |
| Freesound refused the machine; Openverse timed out: generate locally, fall back to committed CC0 | *Autopilot* (`6ae86a32`) |
| Stable Audio cannot make convincing tiny foley: use CC0 recordings | *Autopilot* |
| Lyria returns about 60 s, ignores timestamps, drifts in tuning, blocks some prompts | both |
| Chrome batches canvas work: false spikes in frame times | *Autopilot* (`31ca2e61`) |
| Budget the layer cache by memory (72 frames), not by count | *Autopilot* (`649a5619`) |
| `FILM.drawShot` ran flashed shots' post effects twice | *Autopilot* (`c4b3194d`) |
| Carry `seed_t0` so a cut does not change room tone | *Autopilot* (`c33e395c`) |
| A speaker label must never change a subtitle's timing | *Autopilot* (`d8beac32`) |
| Re-render only from the change, splice at a keyframe | *Autopilot* (`4987f077`) |
| Out of memory rendering and mixing in parallel (15 GB, 4 cores, no swap): one job at a time | *Autopilot* sessions |
| Never edit the shared kit | both |
| Grain and Gloss: the one artificial thing is the only smooth surface | *Long Distance* |
| A staging grammar beats a palette | *Long Distance* |
| Cast by ear from audition reels | *Long Distance* |
| Three independent scored reviews before lock | *Long Distance* |
| Silence is designed; list it in `silences_to_keep` | *Long Distance* |
| A score can be decided last (`score_plan.json` as a hook) | *Long Distance* |
| A sparse score from one take, last cue's natural fade on the cut to black | *Long Distance* |
| Grain is expensive to encode: cap with `--maxrate 5.5M` | *Long Distance* |
| Keep the export segments until the last encode | *Long Distance* |
| Thumbnails: posters in *One Too Many*'s idiom beat frame grabs | *Long Distance* (also in `claude-youtube.md`) |

`89b94b8d` also added a line to `references/sound.md` (the score as a hook; silences in the plan), the README row "A sparse felt-piano score", and a checklist line.

---

## 4. Corrections to earlier notes and to the skill

- **The *Long Distance* audition was not all Gemini.** Research 03 (line 138) and film ref §6 say "five Gemini TTS voices per role". `audio/audition/audition.json` has four Gemini voices and one ElevenLabs voice per role (8 Gemini, 2 ElevenLabs entries, measured here). The chosen voices are both Gemini. `DECISIONS.md` says only "five voices per role".
- ***One Too Many*'s true peak**: −1.78 dBTP in its `README.md`; research 03 gives −1.86 from `qa-report.json`. Both are in the files.
- **Stale note**: *Long Distance*'s `score_plan.json` `silences_to_keep` still lists 511–525 s (global) for the title, against the 503.5 s cut to black of the locked cut.

---

## 5. Not found

- ***One Too Many*'s making.** It arrived finished in one commit (`e77224e9`). Its sessions, dates and review rounds before 5 Nov are not in this repo.
- ***Autopilot*'s review.** `DECISIONS.md` says "After a review"; no review file, reviewer or score is committed.
- **A review of *Long Distance*'s cut 4.** The last recorded review (cut 3) says "not ready to lock". Nothing records a check of cut 4 beyond the master's technical QA.
- **Rendered films.** No MP4 is in git (`out/` is ignored). The only whole films playable from the repo are the two players with their MP3s. *Long Distance*'s master was "sent to the author", not committed.
- **The "re-rendered films"** that `d8beac32` says "follow" (with speaker-named subtitles): no record that they were rendered.
- **Who chose *Long Distance*'s look.** `DECISIONS.md` says only that it was chosen after two reviews recommended B.
- **A *One Too Many* or *Autopilot* "Skill: what … taught" commit.** Only *Long Distance* has one. The first two went into the skill when it was written (`ddc72309`).
- **Word-level anchors in these films.** Only line and take level (plus lip sync).
- **Costs.** No total spend is recorded for any of the three (only the skill's "about $0.08 a cue" for Lyria).

---

## 6. What can be shown

### 6.1 Committed in the repo (free to show)

All on `origin/main`. *One Too Many* and *Autopilot* are also in the working tree. Sizes measured here.

***One Too Many*** (`claude-film/one-too-many/`):

| Path | Size | What it shows |
| --- | --- | --- |
| `frames/SHEET_negative_space.jpg` | 3200×2234, 784,237 B | The look sheet. Contains frames 09–12 (see 6.3) |
| `frames/BOARD_three_looks.jpg` | 3200×2080, 779,722 B | The three pitches side by side: the judging, in one picture |
| `frames/F01_title.jpg` … `F08_the_photo.jpg`, `F13_two.jpg` | 1920×1080, 150–300 KB | Story frames safe to show: title, cold open, Kay at the door, the party, seven hands, six hands, the hand circle, the photo, "Two." |
| `frames/S01_cast.jpg`, `S02_voices.jpg`, `S03_colour_script.jpg` | 1920×1080 | The cast, the eight type voices, the colour script |
| `frames/STILL_seven_hands.png` | 3,302,967 B | A full-quality still |
| `frames/THUMB_youtube.jpg`, `THUMB_youtube_b.jpg`, `POSTER_youtube.jpg` | 1280×720 | Thumbnails and the poster |
| `alt-looks/P1–P3`, `R1–R3` (.jpg) | 165–419 KB | The two losing looks, same three moments |
| `audio/reports/qa.png` | 1120×600, 548,987 B | The sound QA chart |
| `player/one_too_many.html` + `.mp3` | 2.7 MB + 12.5 MB, 893.976 s | The whole film, playable |
| `audio/score/M01.mp3` … `M12.mp3` (19 files) | 0.6–2.2 MB | The score cues |

***Autopilot*** (`claude-film/autopilot/`):

| Path | Size | What it shows |
| --- | --- | --- |
| `frames/BOARD_looks.jpg` | 2880×2160, 686,956 B | Looks A, B, C at the counter, the mirror, the door. Good to show |
| `frames/A1_counter.jpg` … `C3_door.jpg` | 1920×1080, 183–305 KB | The nine look frames |
| `frames/THUMB_youtube_a, b, c, c2, d, d2, e, e2, f.jpg` | 1280×720, 87–121 KB | Nine thumbnails; C2 and E2 were the author's choices |
| `player/autopilot.html` + `.mp3` | 2.5 MB + 13.7 MB, 687.024 s | The whole film, playable |
| `audio/score/*.mp3` (18 files, incl. `_v1` takes and `R01`) | 0.6–1.6 MB | The score cues, with the sad first takes (`M04_v1`, `M05_v1`) beside the bright re-takes |
| `cuts/youtube.json` | | The 32-span edit list (shown as text) |

***Long Distance*** (`claude-film/long-distance/`, main only):

| Path | Size | What it shows |
| --- | --- | --- |
| `frames/BOARD_looks.jpg` | 2880×2160, 622,962 B | The Glow, Grain and Gloss, Half Empty at the pillow, the waterfall, between. Good to show |
| `frames/A1_pillow.jpg` … `C3_between.jpg` | 1920×1080, 130–577 KB | The nine look frames |
| `frames/THUMB_youtube_a–f.jpg` | 1280×720, 113–182 KB | Six thumbnails; f is "SHE ALWAYS ANSWERS." |
| `audio/audition/him_1..5.mp3`, `her_1..5.mp3` | 283–484 KB; `him_3.mp3` 19.2 s | The audition reels: the casting, audible. Reels 5 are ElevenLabs |
| `audio/vo/readthrough.mp3` | 2,386,605 B, 119.3 s | The table read of all 27 lines |
| `audio/score/T1.mp3`, `T2.mp3`, `T3.mp3` | 1.7 MB each; T2 72.7 s | The three score takes; T2 was chosen |
| `design/REVIEW_cut2.md`, `REVIEW_cut3.md` | | The score tables (shown as text) |

### 6.2 Rendered here from the films' own code, for free

All worked. No paid service. Playwright and Chromium were already installed (`/opt/node-tools/node_modules`). Rendering was kept to one or two stills per film, at low priority, because the machine was shared with another render.

```sh
X=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra
cd /home/user/cines-engine
mkdir -p $X/<film>/src && git archive origin/main claude-film/<film> | tar -x -C $X/<film>/src
export NODE_PATH=/opt/node-tools/node_modules

# Autopilot: Q05 (The mirror), 40.4 s into the sequence (film time 218.4 s)
cd $X/autopilot/src/claude-film/autopilot
nice -n 15 node tools/frame.js Q05 40.4 $X/autopilot/frames/autopilot_Q05_40.4s_mirror.png      # ok, 3.3 s wall

# One Too Many: Q05 (Seven hands), 40 s in (film time 231.1 s)
cd $X/one-too-many/src/claude-film/one-too-many
nice -n 15 node tools/frame.js Q05 40 $X/one-too-many/frames/otm_Q05_40s_seven_hands.png         # ok, 2.2 s wall

# Long Distance: Q01 (The pillow) at 9 s, and Q06 (The waterfall) at 53 s (film time 220 s, 3:40)
cd $X/long-distance/src/claude-film/long-distance
nice -n 15 node tools/frame.js Q01 9 $X/long-distance/frames/long_distance_Q01_9s_pillow.png     # ok, 10.9 s wall
nice -n 15 node tools/frame.js Q06 53 $X/long-distance/frames/long_distance_Q06_53s_waterfall.png # ok, 7.5 s wall

# Lengths and sequence tables without rendering (about 1.4 s a film):
cd <film folder> && node $X/claudefilm_scripts/seqs.js .
```

`$X/claudefilm_scripts/seqs.js` is a 12-line helper I wrote. It opens the film with the production's own `tools/film.js` and prints `FILM.total` and each sequence's start, length, lines and shots.

| File (in `$X`) | Size | What it shows |
| --- | --- | --- |
| `autopilot/frames/autopilot_Q05_40.4s_mirror.png` | 3,816,256 B | The rear-view mirror: Emily half in the strip of sun, half behind the headrest, with her rabbit (the moment of thumbnail A) |
| `one-too-many/frames/otm_Q05_40s_seven_hands.png` | 3,593,827 B | Top-down card table: silhouette arms, blue cards, red wine glasses, a gold lamp ring |
| `long-distance/frames/long_distance_Q01_9s_pillow.png` | 4,207,974 B | He lies facing the smooth pillow; the glossy phone lies on it; paper grain everywhere else |
| `long-distance/frames/long_distance_Q06_53s_waterfall.png` | 4,147,080 B | The rhyme shot: the photo strip on the fridge, the phone by the salt showing the waterfall wallpaper at 23:14, him eating from the pan under a banded pendant light. The score's first cue plays here |

All four are 1920×1080 PNG. For a video, `tools/export.js … --from A --to B --no-audio` renders a range, and the players play the whole film in a browser; I did not export clips, to spare the shared cores.

### 6.3 What must not be shown, and what to check first

- ***One Too Many* frames 09–12** (the oven; Deena, an ember arc at the throat; the lighter, a body on the floor; the kitchen erupts, a figure thrown) are violent. They are also inside `SHEET_negative_space.jpg`. Show frames 01–08 and 13, the board, or the rendered seven-hands still.
- ***Autopilot*'s subject** is a child's death in a hot car. The film never shows the inside ("We do not see inside."). Prefer the counter and the mirror. Check with the author before showing the door frames (`A3`, `B3`, `C3_door.jpg`) or anything from Q11–Q12.
- ***Long Distance*'s source prose** (`design/source_first_person.txt` and the merged version) contains sexual content that the film leaves out. Do not show or quote it.
- **No frames from other people's films.** Everything in 6.1 and 6.2 is the author's own production.
- ***One Too Many*'s source repository** is named in `e77224e9`. Do not put that commit message on screen.
- **The ElevenLabs reels** (`him_5.mp3`, `her_5.mp3`) are paid-service voices; the chosen voices are Gemini. Say so if they are played.

---

## 7. How to make one, in 12 steps

Distilled from film ref §1 and §7 and the files above.

1. **Start the folder.** `python3 .claude/skills/cines-engine/scripts/new_production.py claude-film <slug> "<Title>"`.
2. **Put the author's screenplay in verbatim.** `design/screenplay.txt`, then `python3 tools/parse_script.py` → `film/script.json` (S, A, L ids). Never change a word; cuts are the author's.
3. **Write the looks brief.** Three looks, the same three moments, the non-negotiables. Agents draw them in parallel, at least three critique rounds each. One board.
4. **Decide with the author.** Look, ending, voices, subtitles, frame: one row each in `design/DECISIONS.md`.
5. **Voice early.** Gemini TTS with a direction per line; audition reels; rank hard lines' takes with earshot.
6. **Port the engine and plan.** `FILM.md`, `SEQUENCES.md`. Copy the shared kit, never edit it; add `kit/look_x.js`.
7. **Build the rig and the sets.** Test each with `set.js` and a demo sheet, inside the frame budget.
8. **Build the sequences.** `FILM.seq` with lines, shots and `sound(S)`. Hang subtitles on the takes. Look with `frame.js` and `strip.js`.
9. **Build the sound.** Effects (CC0, local Stable Audio, synth), score (Lyria, windowed and retuned), designed silences, then `build_mix.py --mix` to −18 LUFS, −2 dBTP.
10. **Export the picture.** `export.js --workers 3 --no-audio`, keep the segments, mux the mix. Cap the bitrate if the look has grain.
11. **Review with fresh eyes.** Independent reviewers, a fixed rubric, fix rounds, then lock. Rebuild the mix on the locked picture.
12. **Deliver and record.** Player page and MP3, thumbnails, other cuts. Then write what the film taught into the skill, on main, after the merge.

---

## 8. Draft narration (about 255 words)

> Three of Osita's films have no camera and no image generator. *One Too Many*. *Autopilot*. *Long Distance*. Every frame is drawn by code.
>
> It starts with Osita's screenplay. Claude turns it into numbered lines, and doesn't change a word.
>
> Then three looks, drawn as the same moments. For *One Too Many*, three judges scored the pitches, and Osita confirmed the winner: six friends as ink silhouettes, and a guest who is never drawn. For *Autopilot*, Osita picked "Through Glass".
>
> Then the voices. For *Autopilot* and *Long Distance*, Osita chose them by ear. *Autopilot* has a father's narration and a radio. *Long Distance* has no narrator at all. *One Too Many* barely speaks: its lines arrive as moving type.
>
> Claude builds the engine. One function draws any moment of the film. No dice, no clock. Ask for the same second twice: same picture.
>
> The words set the timing. A subtitle stays up as long as its take, plus a third of a second. In *Long Distance*, the mouths move with the voice.
>
> Sound is built by name: beds, cues, ducks, silences. A mixer levels the whole film.
>
> Fresh reviewers watch the cuts. *Long Distance* had three rounds. The third still said it wasn't ready to lock. After one more round of fixes, it locked. No fourth review.
>
> Music came last. *Long Distance* was mixed with none. Then Osita chose a few notes of piano.
>
> *Autopilot* went from an empty folder to finished sound in about ten hours. And every film leaves its lessons in the handbook.

(255 words.)

---

## 9. Sources

**On `origin/main`, *One Too Many*** (`claude-film/one-too-many/`): `README.md`, `KIT.md`, `film/FILM.md`, `design/screenplay.txt`, `design/judges.json`, `design/proposals.json`, `design/final_spec.json`, `design/film_review.json`, `kit/otm.js`, `kit/figures.js`, `kit/dialogue.js`, `film/script.json`, `audio/README.md`, `audio/LISTEN.md`, `player/`, `frames/`, `alt-looks/`.

**On `origin/main`, *Autopilot*** (`claude-film/autopilot/`): `README.md`, `design/LOOKS_BRIEF.md`, `design/DECISIONS.md`, `design/screenplay.txt`, `film/FILM.md`, `film/script.json`, `cuts/youtube.json`, `tools/frame.js`, `tools/film.js`, `tools/youtube_cut.py`, `audio/README.md`, `audio/vo/refrain_v2.json`, `player/`, `frames/`.

**On `origin/main`, *Long Distance*** (`claude-film/long-distance/`): `README.md`, `design/DECISIONS.md`, `design/LOOKS_BRIEF.md`, `design/look_b.md`, `design/look_c.md`, `design/SEQUENCES.md`, `design/REVIEW_looks.md`, `design/REVIEW_cut1.md`, `design/REVIEW_cut2.md`, `design/REVIEW_cut3.md`, `film/FILM.md`, `audio/README.md`, `audio/LISTEN.md`, `audio/score_plan.json`, `audio/audition/audition.json`, `audio/vo/`, `frames/`, `player/.gitkeep`.

**Skill** (`.claude/skills/cines-engine/`): `references/claude-film.md` (§1–8), `references/sound.md`, `references/claude-youtube.md`, `claude-film/README.md`.

**Commits**: `0ee2a3aa`, `ddc72309`, `123d8191`, `e77224e9`; *Autopilot* `25146e99`, `d22a9699`, `ed3c7418`, `3b76b678`, `e50bf3a3`, `e8142203`, `6ae86a32`, `9d246e47`, `649a5619`, `31ca2e61`, `870a2032`, `078f1b5f`, `c4b3194d`, `44454d4a`, `99132928`, `35955f6b`, `79f566fc`, `ed2ef279`, `8e8a03f3`, `c7e5df5b`, `b5a9b738`, `4987f077`, `8b4289a0`, `c33e395c`, `784bdc58`, `d8beac32`; *Long Distance* `68cd8517`, `1fed402f`, `d27acec1`, `62c12aa2`, `1719cc44`, `22cef460`, `b3011d29`, `a9e0f9b3`, `fa19cf03`, `2a17f4da`, `2676c4dd`, `a5e0d9bd`, `a95e9644`, `7fd04f60`, `a327e95f`, `9e2c0ec9`, `8c8d8ee3`, `d6abbfcd`, `32c2588c`, `88de17fc`, `fe4f1fe9`, `33c4e819`, `c473e290`, `7c816f5b`, `0464fec4`, `14b500aa`, `730a3bf6`, `89b94b8d`; POV explainers `cf8ede1a`.

**Branches**: `origin/one-too-many`, `origin/autopilot`, `origin/long-distance`.

**Earlier notes**: `research/03_cines_engine.md` (lines 56–58, 136–138, 167–168, 233, 277–280), `research/06_crownfall_game.md` (format).

**Measured here**: `FILM.total`, sequences, lines and shots of each film (`seqs.js`); code line counts; file sizes; MP3 durations (ffprobe); the four stills in 6.2.
