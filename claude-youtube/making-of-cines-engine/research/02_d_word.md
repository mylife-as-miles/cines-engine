# Research 02: THE D-WORD: EMPLOYEE OF ETERNITY

For the explainer "how we made our films with Claude (cines-engine)". The film-maker is Osita Miles (they/them), called
"the author" below. Paths are relative to the repo root `/home/user/cines-engine`. The film's folder is
`ai-film/d-word/` (shortened to `dw/` below). `dw/out/` is gitignored but present on this machine.

Times are UTC, from commit dates (`git log -- ai-film/d-word`). Facts marked **[memory]** come from Claude's memory
notes about the author, not from the repo.

---

## 0. The film in one screen

- A 2D cel-animated adult comedy. Hell is a corporate office. Nobody on Earth dies for a while, work stops, and Stan,
  the manager, finds out everyone has a life except him. (`dw/design/TREATMENT.md`)
- Finished: `dw/out/cuts/D-WORD_final_v4_old-voices.mp4`, 524.4 s (8:44), 1920x1080, 24 fps, -15.3 LUFS, peak
  -1.3 dBFS. (`dw/STATUS.md`; duration checked with ffprobe: 524.417 s)
- Structure of the final cut (`dw/out/cuts/parts/list_v4.txt`, ffprobe): intro 0:00–0:30, fourteen takes of about
  30 s each 0:30–7:30.4, title card 7:30.4–7:34.4, end-credit roll 7:34.4–8:44.4.
- Made from 1 to 3 December 2026: first commit `3ebc2860` (1 Dec 15:26), final v1 `75fc2fc8` (2 Dec 07:11),
  final v4 `72640274` (2 Dec 20:45), last commit `c412dbb2` (3 Dec 08:37). 103 commits touch `ai-film/d-word`.

---

## 1. Story and writing

### Where it came from
- 1 Dec 2026, the author: "We will be working on D Word: Employee of Eternity". They sent the treatment and
  screenplay, six character sheets and a lineup, four places and eight prop sheets. (`dw/design/DECISIONS.md`)
- TWELVE had just been finished and parked; The Weight of Heaven waits until after this film.
  (`dw/design/DECISIONS.md`; `ai-film/twelve/STATUS.md`)
- The treatment and screenplay are the author's, kept word for word in `dw/design/TREATMENT.md`.

### Logline (the author's)
- "When an unprecedented interruption in human mortality brings Hell's corporate operations to a standstill, a
  perpetually disgruntled employee attempts to enjoy his newfound freedom, only to discover that everyone around him
  has a life beyond work except him." (`dw/design/TREATMENT.md`)
- Planned length about 6 minutes; genre "existential dark comedy, psychological satire, absurdist animation". The
  final film runs 8:44 with intro and credits (the fourteen takes alone are 7:00).

### The idea, in the author's words (`dw/design/TREATMENT.md`)
- "Everyone else works in Hell. Stan lives for Hell."
- "Make a genuinely funny animated comedy that gradually reveals it was telling a tragic story all along. The
  audience should laugh at Stan before understanding him."
- "The film is about a miserable employee discovering why he needs the job he hates."
- What to avoid: no one comforting Stan, no speech, no resignation letter, no sudden transformation, colleagues never
  cruel.
- The visual device: "Don't desaturate or turn Hell depressing ... Stan is lonely inside a world that is still having
  fun." The bible keeps the colours bright to the last frame. (`dw/design/BIBLE.md`)

### Characters (`dw/design/BIBLE.md`, sheets `dw/refs/C01`–`C06`)
- **Stan** (C01): tall, thin, olive-green skin, dark curved horns, heavy-lidded eyes, white shirt, red tie. Moves like
  BoJack + Archer: minimal, slouched, deadpan.
- **Ron** (C02): huge, orange, ram horns, navy polo, fluffy tail that wags. Big warm laughs.
- **Chaz** (C03): lanky, pink, blue headphones round his neck, X-eyed hoodie. Loose, giggly.
- **Piper** (C04): peach-pink hair, white crop top and jacket. Bubbly, always mid-story.
- **Karen** (C05): blonde bob, black suit, arrow-tipped tail. Fast and sharp.
- **Gary** (C06): round glasses, teal-tipped horns, argyle vest, shorts. Fussy, precise.
- **The Announcer**: only a voice from the PA speakers.
- Background clerks (C07) and Stan's acting poses (C08) came later from the author (1 Dec, commit `75f0b2e7`).

### Stan becomes the boss (1 Dec, `b25eff3e`)
- The author: "Yes, Stan is supposed to be the boss. I mistakenly positioned Karen above him while developing
  Employee of Eternity." Stan is now "Level 9-B Manager". (`dw/design/DECISIONS.md`)
- The author's reason: "Stan spends eternity being surrounded by people who answer to him, but has nobody who would
  voluntarily choose to spend time with him. He has authority, recognition, responsibility and job security. But he
  has no life."
- New lines from the author for take 5: "Dude, you're scaring me." / "What?" / "Are we getting fired?" / "Why would you
  be getting fired?" / "You're laughing." (`dw/design/DECISIONS.md`, `dw/design/VOICE_BIBLE.md` L20, L23, L24)
- "Stan's Corner" (the author's sheet `dw/refs/E06_stans-corner.png`, commit `d2dbcf80`): a STAN / MANAGER nameplate
  where people approach. Used three times with a changed meaning: a clerk stops for work (take 1), with no work they
  walk past (take 9), they stop only to tease him (take 11). The author: "He's used to people stopping at his desk.
  This is the first afternoon he's had to wonder how often they were stopping to see him." (`dw/design/DECISIONS.md`)

### The voice bible (`dw/design/VOICE_BIBLE.md`)
- One "Voice DNA" paragraph per character, pasted unchanged into every prompt where they speak.
- Accents: the author chose "Mixed", one per character; Claude picked each for contrast. Stan: flat, dry London
  English, "every insult delivered at the same level as a weather report". Chaz: Southern California. Ron: Texan.
  Karen: fast New York. Gary: Received Pronunciation. Piper: Australian. Announcer: mid-Atlantic broadcast.
- The line book numbers every line **L01 to L62**.
  - L01–L04 (take 1 extras) were Claude's proposals; never approved, so take 1 plays them as wordless chatter.
    (`dw/prompts/K01_another-miserable-day.md`)
  - L22 was merged into L20 by the author's new wording.
  - **57 lines are spoken in the takes** (L05–L62 minus L22). (`dw/edit/voice/LINES.md`)
  - Stan has 24 of the 57 lines. (`dw/edit/voice/LINES.md`)

### How proposed lines were approved
- Lines Claude wrote where the treatment describes speech without words are marked "(proposed)" until the author
  approves. Each package says what happens if a line is not approved (e.g. "her words drowned by the cheering").
- L16 Karen "Extended break, everyone. Stay reachable." approved 2 Dec ("Use my line"), commit `e8f6e3c6`.
- L47 Karen "No, I said the blue one." approved 2 Dec ("Yes"), commit `9b00f3ee`.
- L55–L57 (take 13: Chaz "Oh, come on.", Karen "Back to it! Intake's at one and climbing.", Stan "Intake. Name,
  cause, and please stop crying.") were proposed in `dw/prompts/K13_back-to-normal.md`; they are spoken in the
  author's take 13 (`dw/edit/voice/LINES.md`). No approval is recorded in the take log.
- Every take package also lists "Choices of mine, for the author to overrule" (e.g. `dw/prompts/K05_whats-funny.md`,
  `K14_i-dont-know.md`).
- The author's rule on dialogue for take 1: "You have to keep my Dialogue exactly... Use flamethrower and stilllabs
  for inspiration of animation... give me the MD prompt with references... For Take 01 and should be 30s."
  (`dw/prompts/K01_another-miserable-day.md`)

### The take plan (`dw/design/TAKES.md`)
- Fourteen takes, each one generation of 20–30 s with its own cuts inside, so "a scene plays whole, lines on screen,
  at its own pace". All were finally written at 30 s.
- Three to six reference images per take (the number that held on TWELVE).

### "The screenplay is not law"
- **[memory]** The rule comes from The Weight of Heaven, 27 Nov 2026. After two paid rounds staged literally from a
  screenplay, the author said: "None of this thing looks good... Remove what is not good. You are smart"; "you don't
  need to follow what that screenplay have said". (memory note `feedback_screenplay_is_not_law.md`)
- How it shows in the D-Word (repo):
  - The author changed their own screenplay (Stan becomes the boss; new take 5 lines). (`dw/design/DECISIONS.md`)
  - Claude fills gaps with proposed lines and lists its own staging choices for the author to overrule.
  - Things the model drew differently were kept when they worked: the real skull on Stan's desk stayed for continuity
    (`dw/design/DECISIONS.md`, 2 Dec); take 7's paid-only faults were accepted (the author: "Proceed").
  - The author re-cut a scene across takes: "I prefer the drawer... Of the first" (take 1's drawer into take 2).
    (`dw/prompts/K02_morning-sunshine.md`)
  - The opposite also happened: when the author proposed moving the noodles into take 9, Claude recommended keeping the
    treatment's order, because the noodles are a punchline in take 11. (`dw/design/DECISIONS.md`)

---

## 2. Look

### 2D cel animation, and 2D words only
- The look (`dw/design/BIBLE.md`): "clean dark-brown linework, flat colour with soft cel shading, painted backgrounds in
  warm mauves, browns and reds".
- 1 Dec, the author: the AUTEUR prompts were written for live action; this film is 2D cel animation, so "we will use 2D
  terms, not 3D terms, not 3D or camera and film terms". (`dw/design/DECISIONS.md`, commit `4739ed3e`)
- **[memory]** The fuller quote: "my [AUTEUR] prompts have been for live action ... [this one is] animation, which is
  mostly like 2D cell animation ... Even the camera angle. This is not 3D. This thing is 2D." (memory note
  `feedback_ai_film_2d_animation_prompt_terms.md`)
- A 2D template was added to the skill: `.claude/skills/cines-engine/assets/ai-film/auteur-video-prompt-2d.md`
  (commit `4739ed3e`). Same sections, same order, 2D words.
- Headings renamed: MOVIE COLOR → COLOUR KEY; Camera package → Layout and timing; SHOT-BY-SHOT → CUT-BY-CUT; [CAM] →
  [LAYOUT]; [BLOCK] → [STAGING]; [ACT] → [ACTING]; PHYSICS LOCKS → ANIMATION LOCKS.
- Words used: model sheet, on model, layout, painted background, held background, overlay, horizon line, flat fill,
  cel-shade tone, rim tone, colour key, staging, key pose, hold, timing on twos, smear, squash and stretch, lip sync,
  cut. Framing is said by what fills the frame ("Stan from the waist up fills the left half").
- Words left out: photoreal, live action, 3D, CG, render, lens, mm, anamorphic, bokeh, depth of field, focus pull,
  dolly, crane, handheld, push-in, film stock, grain, lens flare, motion blur; "look into the lens" becomes "look out at
  the viewer". In the prompts these appear only in the "not this" lists, e.g. "No camera moves, no depth of field, no
  lens effects." (`dw/prompts/K05_whats-funny.md`)

### One painted light plan for the whole film (`dw/design/BIBLE.md`)
- Ceiling: warm cream fluorescent panels, the key everywhere.
- The furnace: lava behind every back window gives a red-orange rim.
- Small sources: lava lamps, monitors (cool blue-white), phones from below.
- Only one change in the film: in the shutdown the machines' red lights go dark and the terminals read zero.

### Style references (the author's lists, `dw/design/TREATMENT.md`, `dw/design/BIBLE.md`)
- Writing: BoJack Horseman (S4 E6 especially), The Apartment, About Schmidt, Ikiru, The Office (UK), Severance,
  Family Guy (deadpan, cutaways) and others.
- Picture, per scene: Paperman (corporate framing), Fantastic Mr. Fox (deadpan, blocking), Perfect Blue (isolation),
  Arcane (restrained faces), Into the Spider-Verse (comic timing), Your Name (phone inserts), Totoro (stillness).
- Movement: Inside Job, Helluva Boss, BoJack Horseman, Archer, Smiling Friends, Hotel Transylvania (movement only).
- Rule in every prompt: "Grammar, never imitation."

### StillsLab and FrameThrower (study only, never attached)
- The author, 1 Dec: StillsLab galleries for the film's language, "dont forget"; the animation libraries "dont forget
  this??". (`dw/design/REFERENCES_STILLSLAB.md`, `dw/design/DECISIONS.md`)
- StillsLab: Claude looked through eight galleries and picked frames per take: Paperman 58 frames looked at, Fantastic
  Mr. Fox 263, Into the Spider-Verse 385, Across the Spider-Verse 478, Totoro 244, Perfect Blue 88, Arcane 890 of 1,825,
  Your Name 359. Each pick says what it is for (e.g. Fantastic Mr. Fox frame 17, "a wide toothy grin held", for Stan's
  forced laugh). (`dw/design/REFERENCES_STILLSLAB.md`, commits `a6b1c6ce`, `5231fd17`, `289cdd81`)
- The StillsLab text search could not be reached: the site's data address answers 403 to non-browsers, so it was not
  worked around. (`dw/design/REFERENCES_STILLSLAB.md`)
- Downloaded StillsLab frames are kept out of git ("the films' own frames, for study only").
- FrameThrower (connected by the author: "i have flame throwers connected"): closest titles Hozuki's Coolheadedness
  (Hell as a bureaucracy), Heaven's Design Team, Zom 100. The author's Western TV references did not come up in its
  library. (`dw/design/REFERENCES_FRAMETHROWER.md`)
- Every take package has a table "Inspiration for each cut (study only, never attached)" with StillsLab frames and
  FrameThrower clips. The rule: image references only go to the model.

### Reference images (`dw/refs/`, 28 PNG files)
- **C00–C08** characters (lineup, six sheets, clerks, Stan's acting poses). **E01–E10** places. **P01–P08** props.
  **X01** title art.
- The author sent the sheets (1 Dec). How the author made them is not recorded in the repo.
- Cleaned for free: `dw/tools/clean_sheet_labels.py` takes sheet titles and captions off, "so the video model is not
  shown words to copy"; writing that belongs to props (poster, plaques, badge, screens) is kept. The originals are in
  `dw/refs/sheets_as_sent/`. Example: `sheets_as_sent/C01_stan_sheet.png` has "STAN" top left; `C01_stan_sheet.png`
  does not (checked by eye here).
- References uploaded to a Google Drive folder for the author (1 Dec). (`dw/STATUS.md`)
- **Last frames of takes reused as references** (`dw/design/DECISIONS.md`, `git log -- dw/refs`):
  - `E07_stans-corner.png` = take 9's last frame, watermark out (commit `84a4ee60`, for take 10).
  - `E08_stans-corner-wide.png` = take 11's last frame (`b43517d0`, for take 12).
  - `E09_stans-drawer.png` = take 2's drawer insert (`b43517d0`).
  - `E10_stans-corner-badge.png` = take 12's last frame (`6eb0bf06`, for take 13).
  - Take 9 was made with take 1's corner frame attached (`dw/out/frames/stans_corner/take1_21.3s_empty-corner.png`).
  - Reason: they "replace E06 for the corner as the film has drawn it" (continuity with what the model actually drew).

---

## 3. Making the takes

### Who generated what
- **The fourteen story takes: the author, in CapCut**, from Claude's prompt packages, on CapCut's free credits. The
  author sent each file back ("Take 7", "Take 11"...). Each came back 1280x720, 24 fps, 30.04 s (721 frames).
  (`dw/prompts/K01`–`K14` take logs; `dw/STATUS.md`)
- The K01 package says "In CapCut/Seedance" for the route; the CapCut model is not named elsewhere.
- Take 2 was generated twice in CapCut; the second was chosen (`dw/prompts/K02_morning-sunshine.md`). So at least 15
  CapCut generations.
- **Paid, on Higgsfield, by Claude after the author's go:** the 8 s style test T01, the 20 s intro and the 4 s animated
  title card on MAGI-2; short MAGI-2 redraws inside takes 2 and 3; two image edits; the Seed Audio re-voicing.
  (section 8 has the numbers)
- Two more tests were written (T02 the swear, T03 the finger) but never run; the swear and the finger passed in the
  real takes, not bleeped. (`dw/prompts/tests/`, `K02` and `K04` take logs)

### What a package holds (e.g. `dw/prompts/K05_whats-funny.md`)
1. The dialogue, "the author's, word for word, each said once, in this order", with line numbers.
2. "Choices of mine, for the author to overrule".
3. "References, in this order" (3 to 10 images; the order is the @Image numbering).
4. Settings: "CapCut · 16:9 · 30 s · sound on", and the free work planned afterwards.
5. "What CapCut got wrong before, named in the prompt" (earlier takes' faults become negatives).
6. Filter risk notes (strong language, the finger).
7. The author's references for the take, and "Inspiration for each cut (study only, never attached)".
8. The prompt itself (2D AUTEUR template).
9. A take log: what came back, checked cut by cut, and every fix.

### The prompt's structure (2D AUTEUR)
- Header: `References: @Image 1 — model sheet: STAN · @Image 2 — ...`, then "Reference mode · 30 s · 10 cuts · 16:9 ·
  2D cel animation".
- Sections, in order: SCENE INTENT · GLOBAL LOCKS (style, character model, costume, background, props) · COLOUR KEY
  (with influences and "Layout and timing") · VOICE DNA (immutable) · AUDIO DESIGN · OPENING LAYOUT · CUT-BY-CUT
  BREAKDOWN (each cut: [TIME], [LAYOUT], [STAGING], [ACTING], [DIALOGUE] with seconds, [SFX], [STATE OUT]) ·
  PERFORMANCE ARC · THEMATIC LOGIC · ANIMATION LOCKS · **AUDIO LOCKS** · CONTINUITY LOCKS ([POSITIVE] / [NEGATIVE]) ·
  GENERATION PRIORITY ORDER · FINAL STATE.
- AUDIO LOCKS lists every line in order, "each said a single time, word for word", who may speak, and "No music".
- One full prompt (take 5) is quoted in the appendix at the end of this file.

### How a take was checked when it came back (take logs)
- Words: Whisper small per cut, Whisper base as a second opinion; each line's start and end times measured.
- Whisper's inventions noted and disproved by measurement (it hears "Thank you for watching" over near-silence in many
  takes). (`dw/prompts/K05`, `K08`, `K10`, `K11` take logs)
- Cuts found from thumbnails (a mean change over a threshold); each cut compared to the plan.
- Every character checked "at full size and at 2–3x in every cut" against the sheets.
- Loudness, peaks, any hidden music (e.g. a C-major bed under take 7's last cut, found by its spectral peaks).

---

## 4. The free clean-up pipeline per take

Order per take (e.g. `dw/tools/fix_k05.py` docstring): fix the picture → take the watermark out → patch the smudges →
the cel pass (`cel_look.py --full --no-grade`) → second check → second-round fixes. In-between files are yuv444p.

### Watermark
- Every CapCut take has a "CapCut AI" mark in the top-left corner. (`dw/prompts/K01...md`)
- `dw/tools/remove_watermark.py`: finds the mark as what stays sharp in the median of the frames' edges, fills it
  (OpenCV inpainting). Search box 0–16% x 0–7% of the frame, mask grown 2 px; about 3,150 px. Left: a short blur where
  the mark crosses a hard line.
- `dw/tools/clean_mark.py` (made for take 9): un-blends the semi-transparent mark instead of filling it
  (seen = picture x (1 − a) + white x a), using each cut's held background. Used where the fill smeared drawn edges
  (Stan's collar, ceiling lights). Also used on take 8.

### The cel pass (`dw/tools/cel_look.py`)
- The author, 1 Dec: "try to make T01 more hand drawing like cel... You can remove some frames etc and draw on it".
- Steps: (1) timing on **strict twos**: 24 fps, each drawing held two frames (12 drawings a second), restarting at
  every cut; (2) clean fills (light edge-preserving smoothing); (3) **ink pass**: the dark lines found and inked again
  in one dark-brown ink; (4) line boil (later off on held cels, because it flickered).
- Modes tried on T01 and the intro: layered (a still painted background per cut, characters on twos or threes),
  painted backgrounds, then `--full` for the takes. (`dw/prompts/tests/T01_morning-sunshine.md`)
- **`--no-grade`**: the author, 1 Dec on take 2: "I prefer the original color". Each cut is matched back to the take's
  own colour. Found then: every yuv420p re-encode darkened the picture about 2 L, three times over on take 2; fixed with
  yuv444p in between. (`dw/design/DECISIONS.md`)
- Tried and dropped: flat two-tone shading after the fact (`dw/tools/toon_shade.py`): it "broke faces into patchy
  islands ... turned eye whites blue". Lesson in the docstring: the flat look has to be in the drawing the model is
  given.

### Fix scripts (13 `fix_*.py` in `dw/tools/`)
- `fix_counter.py` (take 3: the SOUL INTAKE counter garbled and counting up 025, 028, 051, 094; redrawn in code, 024
  held, down on twos to 001, then 000).
- `fix_k01_chatter.py` (take 1, sound: three clear words in the "wordless" chatter muffled; e.g. "I'm sorry, we're
  worse chachers").
- `fix_k04.py` (Stan cheering in the opening wide held to his typing drawing; his nameplate removed from Piper's desk;
  a green clerk recoloured; the clock redrawn; the hiss under the silence).
- `fix_k05.py` (letters on a wall sign filled; watermark smudges patched).
- `fix_k06.py` (ink dashes the cel pass added on the corkboard; Stan's fangs; Stan's eyes looking out).
- `fix_k07.py`, `fix_k07_v2.py` (a four-frame flash of another layout at a cut; a music bed under "no music" removed
  as fitted sine lines; the doubled peg; smudges).
- `fix_k08.py`, `fix_k08_v2.py` (Karen dissolving as she leaves; her tail swaying in the long look held still; both
  characters' eyes moved so they look at each other, not out at the viewer).
- `fix_k09.py` (two green clerks next to Stan's desk recoloured, because they read as Stan).
- `fix_k10.py` (phone screens: ghost thumbs swapped for clean drawings; the clock "1■:2■" and 10:20/10:22 to 10:24;
  "Sun Men" to "Sun Mon"; morphing inbox rows).
- `fix_k11.py` (the typed name "Stanni" back to "Stan"; a lettered bezel badge "GOↄ" replaced by P06's linked-rings
  mark; Chaz's tail).
- `fix_k12.py` (a red shape at the frame edge; a "BCLC" badge; plaques re-lettered from P07; others).
- Other clean-up tools: `paint_out_tail.py` (a stray tail in a MAGI-2 redraw), `recolour_horns.py` (Stan's horns came
  out cream in the intro), `splice_takes.py` (cuts from one take laid into another), `unbias_k06.py` (undoing a 1.1–1.4
  code-value darkening a fix introduced).
- 36 Python tools in `dw/tools/`, 9,417 lines in all (`wc -l`).

### Typical faults found (take logs; `dw/prompts/K0N...md`)
- The CapCut watermark on every frame, and fill smudges where it crossed drawn edges.
- Off-model characters: a Stan–Gary mix at Stan's corner (glasses, teal horn tips, a tail) in take 3; Chaz with a
  tail (take 11); green-skinned clerks that read as Stan (takes 1, 4, 9).
- A character drawn twice (Karen twice in take 3's announcement wide).
- Garbled writing: the counter (take 3), sign letters "SAT" (take 5), the phone clock and weekday row (take 10), the
  typed name and folder tabs all "A-F" (take 11), bezel badges (takes 11, 12).
- Faces looking out at the viewer (takes 6, 8, 11, 12), which the bible forbids.
- A tail swaying where the character should be still (Karen, take 8).
- Karen dissolving as she exits: legs first, then only her hair floating, frames 682–687 (take 8).
- Ghost thumbs and morphing list rows on the phone (take 10).
- Doubled props: the angel's peg (take 7), a second badge (take 12), a second round table (take 7).
- Stan's long dark nails (take 7) and fangs (T01, takes 6, 11).
- Wrong acting: Stan cheering when he should stay still (take 4); Stan startled, hands up (take 7).
- Music under takes that asked for none (take 7).
- "Extra fingers" is not named as a fault in any take log; the prompts ask for "four fingers and a thumb, as on the
  sheets".

### When free fixes were not enough (paid, approved by the author)
- Take 2: the first CapCut take had five characters off their sheets; the author made a second. Then MAGI-2 redrew
  take 1's chatting cut on model (Run C), take 1's drawer with the sheet's trophy (Run D), and the laugh from a first
  drawing made here (Run F; Run E failed and was not used). 45 credits. (`dw/prompts/K02R_replace-characters.md`)
- Take 3: the author: "Redraw both wides: 31.5". One frame of each wide fixed by an image edit (GPT Image 2.6, 2
  credits each), then MAGI-2 animated from each fixed first frame (4 s and 7 s). (`dw/prompts/K03_nobody-died.md`)
- Take 7: paid-only faults offered and accepted rather than redone; the author: "Proceed". (`dw/design/DECISIONS.md`)

### Reviews
- Every take 1–12 has a logged first review in its package's take log. Takes 13 and 14 are only in `dw/STATUS.md`
  (watermark out, PA voice, cel pass); their take logs were not filled in.
- A "second check" ran on takes 6, 7, 8, 9, 10, 11 and 12, each listing "what the first check missed" (e.g. Stan
  looking straight out at the viewer in take 6). (take logs)
- Commit messages call several of these "background reviews" (e.g. `8d0455b7`, `9c4ab0c7`, `6d17abc3`).
- Take 6's package got "two independent checks (dialogue and sheets; template and 2D language)" (commit `52e40794`).
- The voice work got independent checks of the reference clips, the line list, and the re-voiced film (two checks:
  voice consistency; words, timing and joins). (`dw/audio/voices/VOICES.md`, `dw/edit/voice/LINES.md`, `dw/STATUS.md`)
- Not found in the repo: whether these checks were separate agents or a workflow script; the repo only says
  "independent" and "background".

---

## 5. Sound

### The intro theme
- First the author's own teaser song was laid over the intro (`dw/tools/assemble_intro.py`).
- Then the author: "Generate new song with gemini lyria"; lyrics shown and approved ("Go with these lyrics").
  `dw/tools/lyria_theme.py`, one request on Lyria 3.5, about USD 0.08 on the author's Gemini key: a 57 s big-band swing
  song, 120 bpm. (`dw/prompts/I00_intro.md`)
- Lyrics heard by Whisper: "Ron's on the phone", "Chaz is laughing", "Stan's the boss with a heart of stone", "Karen's
  on the case", "Gary pulls a face", "Piper strikes a pose", "Nine to five forever, that's how eternity goes", "The
  D-Word!". The singer also sang Claude's stage direction "Group shout!"; that bar was cut out.
- Cut bar-exact to 30 s; the author: "Yes it was awesome..". (`dw/prompts/I00_intro.md`)

### Research (`dw/design/SOUND_REFERENCES.md`, web, 2 Dec)
- Walter Murphy has scored Family Guy since 1999; his "Family Guy End Titles" runs about 33–34 s.
- BoJack: Jesse Novak's score; S4 E6 uses K.Flay's "Blood in the Cut".
- No source found on the exact scene-transition stings; those notes are marked as Claude's own knowledge.
- Plan: big-band stings after comedy buttons; no stings in takes 9–12; a slow piano-and-strings theme in minor for the
  lonely part; a 60–75 s white credit roll over black with the theme.

### The stings (`dw/audio/stings/STINGS.md`)
- Family Guy-style scene-ending stings, 1.6–3.8 s, made locally and free: **MIDI written in Python and rendered with
  fluidsynth and the FluidR3_GM soundfont**, plus two hits cut from the Lyria theme. Scripts: `dw/audio/stings/src/
  make_stings_midi.py`, `finish_stings.py`; MIDI files `button.mid`, `wahwah.mid`, `dundun.mid`, `mutetag.mid`,
  `transition.mid`, `rollhit.mid`.
- Built in the theme's key (Eb major) and tempo (120 BPM); swing as triplet eighths.
- Eight made, five placed (`dw/audio/stings/placements.json`):
  - Take 2: band button brass hits (the finger, the laugh, the drawer).
  - Take 3: one short theme brass stab (the apology).
  - Take 5: muted-trumpet cheeky tag (after "Fuck you both.").
  - Take 6: swing transition into Gary's table.
  - Take 7: wah-wah trombone deflate (cut to 1.5 s so it ends before Karen speaks).
  - None in take 4 ("the silence and the clock's five seconds are the joke") or take 8 ("That's depressing." lands
    better dry).
- Rule: a sting starts after the last word, never on it.

### The score (`dw/audio/score/SCORE.md`, `dw/tools/score_compose.py`)
- Two cues, free and local, "made the way TWELVE's score was made": notes written as a list in Python, played by
  TWELVE's sampler `ai-film/twelve/tools/score_render.py` with TWELVE's sound bank.
- Instruments: Salamander grand piano (CC-BY 3.0), VSCO-2-CE cello section (CC0), VSO2 contrabass (CC-BY 3.0).
  (`ai-film/twelve/audio/score/bank/CREDITS.md`)
- The theme: the intro song's vocal hook, transcribed from the Lyria take, in C minor, slowed from 120 to 64 BPM,
  played tender.
- **Cue A "somewhere to be"** (124.21 s): enters from nothing under the end of take 8, the tune on solo piano through
  takes 9–10, cellos join in take 11, thins under the drawer in take 12, ends on an unresolved chord; take 13's alarm
  cuts it. "No swells."
- **Cue B "the ending and credits"** (86.35 s): a low fifth under "I don't know.", the tune after the line, a fuller
  arrangement under the credits, then a swing tag at the intro's tempo, ending on C major ("the minor theme's hopeful
  end").
- Both levelled to -18 LUFS.

### TWELVE, the model for the emotional score (`ai-film/twelve/`)
- TWELVE: the author's earlier film, a dark Christmas thriller, completed 1 Dec 2026 for Contra's "4K for Seedance 2.5"
  challenge. (`ai-film/twelve/STATUS.md`)
- Its score is one cue written note by note in `ai-film/twelve/tools/score_compose.py`: "Few notes: 60 in 3 minutes ...
  No drums, no hits, no crescendo: the peak is a peak of density and dissonance, not of loudness." Its cells come from
  the carol. (`ai-film/twelve/audio/score/SCORE_PLAN.md`)
- What the D-Word took from it: the method (Python note list, the sampler, the bank, the church reverb), the theme taken
  from the film's own song, and restraint ("No swells"). The comparison of the two styles is this research's reading.
- The D-Word's `assemble_film.py` is also "built on ../twelve/tools/assemble_film.py". TWELVE's take 4 was refused by
  content filters four times, which is why the D-Word worried about the swear and the finger. (`dw/design/TAKES.md`)

### Mixing
- Each part's sound set to -16 LUFS (`dw/tools/merge_parts.py`), straight cuts, 15 ms fades at joins.
- `dw/tools/final_fast.py` (written "against the author's deadline"): dialogue bus + music bus (stings, cue A from
  K08 + 26 s to the end of K12, cue B from K14 + 18.4 s through the credits). The music is ducked by a **sidechain
  compressor keyed on the dialogue's speech band (300–3400 Hz)**: ratio 20, attack 300 ms, release 1500 ms, threshold
  0.06 (v1) and 0.04 (v2). A limiter at -1.5 dBFS.
- The author's standing duck rule: music about 25 dB under speech, 17 dB under between lines, slow moves (>1 s).
  (`dw/audio/score/SCORE.md`, `dw/edit/cut_final.json`)
- **Final v2, "the music leads"** (2 Dec): the author on v1: "the background voice or effect outshadowed the music ...
  Especially the part whereby Stan is lonely ... the music is supposed to be driven, but the sound effects keeps
  distracting." `dw/tools/shape_bed.py` lowers the takes' own sound by 14 dB between lines from after "That's
  depressing." to the alarm, 12 dB over the last hold of take 14, 6 dB under each sting; every line stays at full
  level. Then `final_fast.py --music-db 4 --sting-db 4 --duck-thr 0.04`. (`dw/STATUS.md`, commit `ee66188a`)
- Loudness: running cuts -16.1 to -16.2 LUFS; final v1 -16.4 LUFS; v2 -15.3; v3 -15.4 (peak -1.4); v4 -15.3 LUFS,
  peak -1.3 dBFS. (`dw/STATUS.md`)
- Every line in takes 8–14 re-checked by Whisper over the music. (`dw/STATUS.md`)

### The announcer's PA voice (`dw/tools/pa_voice.py`)
- The author, 2 Dec, take 3: "Make the announcer voice seem like it's from a broadcast".
- Free: a small horn speaker's band (about 380 Hz–3.6 kHz, an upper-mid lift), a little speaker drive, echoes from
  speakers further down the floor at 95, 190 and 310 ms (alternating sides), the floor's reverb (about 1.4 s).
- Measured on line 1: energy below 300 Hz 21% → 0%; inside the PA band 78% → 99%; Whisper still hears every word.
  (`dw/prompts/K03_nobody-died.md`)
- Used again on take 13's announcer.

---

## 6. The voice experiment

### Why
- 2 Dec, the author: "The voices are not consistent ... We can fix this with Higgsfield using seed audio 1.5", then
  "Go, 20 credits". (`dw/audio/voices/REVOICE.md`)
- Each CapCut take invented its own voices, so a character could sound different from take to take.

### What was done
- The author picked one reference voice per character: "Pick one voice per character, from the take where they sound
  right": Stan take 1, Karen take 4, Chaz and Ron take 5, Piper take 6, Gary take 7, the announcer take 3.
  (`dw/tools/make_voice_refs.py`, `dw/audio/voices/VOICES.md`)
- Reference clips cut free (`dw/audio/voices/ref_*.wav`, 2.4–10.3 s each).
- Each take's sound split into voice and background with Demucs (htdemucs_ft), locally on the CPU
  (`dw/tools/separate_dialogue.py`, `dw/audio/voices/SEPARATION.md`).
- 57 lines: 15 kept (already in their reference take), **42 re-spoken**, 54.13 s of speech. (`dw/edit/voice/LINES.md`)
- Seed Audio 1.5 on Higgsfield, one line per call: 1 test line (L07), 41 lines, 10 retakes, 4 remakes after the
  independent check. **17.76 credits** (balance 858.84 → 841.08), inside the 20 approved. (`dw/audio/voices/REVOICE.md`)
- Laid in for free (`dw/tools/lay_in_voices.py`, `dw/tools/voice_bed.py`): old line out of the voice stem, room tone
  laid under, new line time-fitted with rubberband (x0.87–x1.30), tone and level matched.
- Checks (all measured, "nobody listened"): Whisper read 42 of 42 placed lines word for word; speaker match to the
  reference (WavLM x-vector) rose from a median 0.86 to 0.90. (`dw/audio/voices/REVOICE.md`, `dw/STATUS.md`)
- Final v3 delivered: `dw/out/cuts/D-WORD_final_v3.mp4` (commit `5ee8ae51`, 2 Dec 18:49), with a before/after reel
  `dw/out/cuts/D-WORD_voices_before_after.mp4` (13 lines, each from v2 then v3).

### The author's answer
- "This new voices are bad... Pls I prefer the old". (`dw/STATUS.md`, `dw/design/DECISIONS.md`)
- **Final v4** (commit `72640274`, 2 Dec 20:45): every take keeps its own CapCut voices; the sound at each line
  matches final v2 exactly; the picture fixes stay. The 42 new lines are kept in `dw/audio/voices/new/` but not used.
- **[memory]** Claude saved a lesson: send the author a test line (with the old line beside it) to hear before
  batching any paid voice work, because measurements "cannot judge whether a voice sounds good or alive". (memory note
  `feedback_revoice_let_author_hear_test_first.md`)

### Pending: all voices in one generation (`dw/prompts/V01_all-voices_one-generation.md`, commit `c412dbb2`, 3 Dec)
- The author's idea: give Seed Audio the whole animation (takes 1–14, picture only, 7:00) with the whole script and
  timestamps, so every voice is the same across the film.
- Inputs: @Video 1 `dw/out/voice/seed_full/main_takes1-14_picture.mp4`; @Audio 1–6 the chosen voices (the model takes
  six at most, so Piper is described in words).
- Quote: 200.24 credits for the full 7 minutes (about 0.48 a second); a 30 s test on take 2: 14.75 credits.
- Status: "waiting for the author's go". Not run as of the last commit.

---

## 7. Credits

### Intro cards (0:24–0:30)
- "Created by / Osita Miles", "Written and Directed by / Osita Miles" (the author changed the teaser's "Storyboarded"
  to "Directed"). (`dw/prompts/I00_intro.md`)

### End credits (`dw/tools/make_end_credits.py`, output `dw/out/credits/D-WORD_end_credits.mp4`, 74 s)
- Made locally and free: the title art card for 4.0 s, then a 70.0 s smooth roll, cream and brass text on a dark
  purple background, Inter fonts matching the intro cards. Silent; the score is laid in at assembly.
- Text, in order: Created by Osita Miles · Written and Directed by Osita Miles · CHARACTERS: STAN "Employee of
  Eternity", KAREN "Supervisor, Damned Complaints", CHAZ, RON, PIPER, GARY, THE ANNOUNCER (with framed stills from
  the takes) · Produced by · Story · Editing, Sound and Music · Animation, all Osita Miles · In association with
  Fairground AI TV · "Made with free credits from @CapCut." · "No souls were harmed in the making of this film."
  "Several were processed." · the title art · © 2026 Osita Miles · A Cines Production.
- The character stills come from the takes (Stan from K11 at 3.0 s, Karen from K01 16.5 s, Chaz and Ron K01 12.0 s,
  Piper K06 4.5 s, Gary K07 16.5 s). (`dw/tools/make_end_credits.py`)
- **[memory]** The author's words, 2 Dec: "Say in your caption or on screen that your film was made with free credits
  from CapCut... Add this and end with A Cines Production... And all credits etc should be Osita Miles and add in
  association with Fairground AI TV". (memory note `feedback_film_end_credits_standard.md`; the result is in
  `dw/STATUS.md`)

---

## 8. Numbers

| What | Number | Source |
| --- | --- | --- |
| Story takes | 14, about 30 s each (721 frames at 24 fps) | `dw/prompts/K01`–`K14` |
| CapCut generations by the author | at least 15 (take 2 made twice) | take logs |
| MAGI-2 runs (paid) | T01 8 s, intro 20 s, title card 4 s, four take-2 redraws, two take-3 wides | `dw/prompts/` logs |
| Numbered lines | L01–L62; 57 spoken; Stan 24 of them | `dw/design/VOICE_BIBLE.md`, `dw/edit/voice/LINES.md` |
| Runtime | 524.4 s (8:44): intro 30 s, takes 7:00.4, title 4 s, credits 70 s | `dw/STATUS.md`, ffprobe |
| Reference images | 28 in `dw/refs/`: 19 at the start, 4 more and the author's E06 later on 1 Dec, E07–E10 (take frames) on 2 Dec | `git log -- dw/refs` |
| Fix scripts | 13 `fix_*.py`; 36 Python tools, 9,417 lines | `dw/tools/` |
| Reviews | a logged review for takes 1–12; second checks on takes 6–12; independent checks on take 6's package and on the voice work | take logs, commits |
| Stings | 8 made, 5 placed | `dw/audio/stings/STINGS.md` |
| Score | 2 cues: 124.21 s and 86.35 s | `dw/audio/score/SCORE.md` |
| Final versions | v1, v2 (music leads), v3 (new voices), v4 (old voices, the film) | `dw/STATUS.md` |
| Higgsfield credits spent | 174.26 (balance 1,015.34 → 841.08) | logs below |
| — T01 test | 20 | `dw/prompts/tests/T01_morning-sunshine.md` |
| — intro | 50 | `dw/prompts/I00_intro.md` |
| — animated title card | 10 | `dw/prompts/I01_title-card.md` |
| — take 2 redraws (Runs C, D, E, F) | 45 | `dw/prompts/K02_morning-sunshine.md` |
| — take 3 wides (2 image edits + 2 MAGI-2 runs) | 31.5 | `dw/prompts/K03_nobody-died.md` |
| — Seed Audio re-voicing | 17.76 | `dw/audio/voices/REVOICE.md` |
| CapCut | the author's free credits | end credits; `dw/STATUS.md` |
| Lyria theme | about USD 0.08 (author's Gemini key) | `dw/STATUS.md` |
| Pending V01 | 200.24 credits quoted, not spent | `dw/prompts/V01...md` |
| Time | 1 Dec 15:26 → final v1 2 Dec 07:11 (about 16 h) → final v4 2 Dec 20:45 (about 29 h 20 min) | commits |
| Commits | 103 on `ai-film/d-word` (27,522 lines added) | `git log --shortstat` |
| Writing | prompts and tests about 85,600 words; design docs about 12,800 words | `wc -w` |

---

## 9. Visual material for the video

All under `ai-film/d-word/`. Final-film times are in `out/cuts/D-WORD_final_v4_old-voices.mp4`, worked out from the
part lengths and the line times in `edit/voice/LINES.md` (the V01 script's times + 30 s), and checked by pulling frames
at the times marked ✓.

### Best moments in the final film (v4)
| Time | What | Check |
| --- | --- | --- |
| 0:00–0:20 | Intro: one cut per character (Ron's thumbs up, Chaz laughing, Stan chewing a pen 0:05–0:09, Karen's stamp, Gary's coffee, Piper's wink 0:12–0:14), then the floor wide 0:14.6–0:20 | ✓ 0:08, 0:18 |
| 0:20–0:24 | The animated title card (MAGI-2) | |
| 0:56–1:00 | Stan's first line at his corner: "Another beautiful day in the worst place imaginable." | ✓ 0:58 |
| 1:01–1:08 | "Morning, sunshine." / "I hope your children disappoint you." / "I don't have children." / "Plenty of time, then." | |
| 1:22–1:25 | Stan gives Chaz the finger without looking up | ✓ 1:23 |
| 1:27.7–1:30 | The trophy into the drawer (take 1's cut, redrawn), brass button sting from 1:28.4 | |
| 1:33–1:36 | SOUL INTAKE counter rolling down to 000 (redrawn in code) | ✓ 1:34 |
| 1:45.7–2:00 | The announcer over the PA; "We sincerely apologize for the continued survival of humanity." | |
| 2:18–2:30 | "Finally. Some fucking peace.", silence, eyes closed, the clock | |
| 2:42–2:46 | Stan's forced laugh, Chaz and Ron frozen | ✓ 2:44 |
| 2:55.6 | "Fuck you both." then the cheeky trumpet sting at 2:58.4 | ✓ 2:55 |
| 3:08–3:23 | Piper's call, "Classic.", the 5 s silence, "Okay." | ✓ 3:25 |
| 3:36–3:56 | Gary's Siege of Heaven; "Don't." ... "Don't."; wah-wah trombone at 3:59 | |
| 4:23.6–4:26 | "Jesus Christ. That's depressing." Cue A enters at 4:26 | ✓ 4:25 |
| 4:45.5 | Karen into the elevator on her phone: "No, I said the blue one." | ✓ 4:45 |
| 5:00–5:26 | The phone: work inbox, empty personal calendar, "Never mind." at 5:25 | ✓ 5:05, 5:22 |
| 5:50–5:58 | "Are you seriously working?" ... "We got noodles." "Fascinating." | ✓ 5:55 |
| 6:17–6:28 | The drawer of awards; one award out at 6:21; the badge at 6:24–6:28 | ✓ 6:21, 6:28 |
| 6:35–6:41 | Mortality resumes over the PA | ✓ 6:40 |
| 6:53 | "Intake. Name, cause, and please stop crying." | ✓ 6:53 |
| 7:06–7:21 | "Karen?" ... "Has anyone ever retired from here?" "Why would anyone do that?" "I don't know." (7:20.5) | ✓ 7:16, 7:20 |
| 7:24–7:30 | The last hold on Stan typing | ✓ 7:26, 7:29 |
| 7:30–7:34 | Title card | ✓ 7:32 |
| 8:24–8:44 | "Made with free credits from @CapCut.", "No souls were harmed...", "A Cines Production" | ✓ 8:24, 8:30, 8:40 |

### Before / after (checked by pulling frames here)
| Fault | Before | After |
| --- | --- | --- |
| Stan cheering in the opening wide | `out/takes/K04_capcut_take1.mp4` at 2.0 s | `out/takes/K04_cel_v3.mp4` at 2.0 s (Stan typing) |
| Stan–Gary mix at the corner, double Karen | `out/takes/K03_capcut_take1.mp4` at 18.0 s | `out/takes/K03_cel.mp4` at 18.0 s (MAGI-2 redraw from `out/frames/K03_wide2_first.png`) |
| Ghost thumb, clock 10:20, "Sen Men" | `out/takes/K10_capcut_take1.mp4` at 9.08 s (frame 218) | `out/takes/K10_cel.mp4` at 9.08 s (10:24, "Sun Mon", clean thumb) |
| Typed "Stanni" | `out/takes/K11_capcut_take1.mp4` at 15.65 s | `out/takes/K11_cel.mp4` at 15.65 s ("Stan") |
| Watermark | any `out/takes/K0N_capcut_take1.mp4`, top-left corner | the matching `K0N_cel*.mp4` |
| Karen dissolving on exit | `out/takes/K08_capcut_take1.mp4` frames 682–687 (28.42–28.67 s) | `out/takes/K08_cel_v2.mp4` (not checked by eye here) |
| Stan's cream horns | `out/intro/I00_magi2_take1.mp4` 5.1–9.0 s | `out/intro/I00_horns.mp4` |
| Sheet captions | `refs/sheets_as_sent/C01_stan_sheet.png` ("STAN" label) | `refs/C01_stan_sheet.png` |
| Raw model vs cel pass (T01) | `out/tests/T01_compare_side_by_side.mp4`, `T01_compare_painted.mp4`, `T01_compare_v4.mp4`, `T01_compare_v5.mp4` (1920x540 side by side, 8.1 s each) | |
| Take 2 splices | `out/takes/K02_capcut_take2.mp4` | `out/takes/K02_cel.mp4` (chatting cut 9.1–14.6 s, laugh 25.3–27.7 s, drawer 27.7–30 s laid in) |
| Chatter with words | `out/checks/K01_chatter_before_after.mp4` (12.8 s) | |
| New voices vs old | `out/cuts/D-WORD_voices_before_after.mp4` (73 s, 13 lines, v2 then v3) | |

### Reference sheets and stills
- `refs/C00_lineup.png` (all six to scale), `refs/C01`–`C06` sheets, `refs/C08_stan_acting-poses.png`.
- `refs/E01_open-office.png`, `E03_break-room.png`, `E06_stans-corner.png` (the author's), and the take-made
  `E07`–`E10` (good for showing "the last frame becomes the next reference").
- `refs/P03_stans-phone.png`, `P06_soul-intake-terminal.png`, `P07_employee-of-eternity.png` (trophy, drawer, badge),
  `P08_infernal-resources.png` (poster, dispenser, clock). `refs/X01_title-art.png`.
- `out/frames/K01_last_frame.png` … `K12_last_frame.png`; `out/frames/stans_corner/` (4 corner stills).
- `out/checks/K07_err1_snatch_and-peg.png`, `K07_err2_nails_and-reaction.png`, `K07_err3_two-round-tables.png`
  (stills Claude made to show the author take 7's paid-only faults).
- `out/credits/credits_frames/01_title_card.png`, `02_roll_characters.png`, `03_roll_end.png`.

### Sound to play
- `audio/theme/D-WORD_theme_lyria_take1.mp3` (the Lyria song).
- `out/checks/D-WORD_stings_listen.mp3` (the stings), `out/checks/D-WORD_score_cueA.mp3`, `D-WORD_score_cueB.mp3`.
- `audio/voices/ref_*.wav` (the seven reference voices) and `audio/voices/new/LNN.flac` (the rejected new lines).

### The progression of cuts (`out/cuts/`, file times)
- `D-WORD_intro_take1_take2_v1.mp4` 90.1 s (1 Dec 22:50) → `..._takes1-3_v3.mp4` 120.1 s (2 Dec 02:19) →
  `..._takes1-5_v4.mp4` 180.2 s (03:44) → `..._takes1-6_v5.mp4` 210.3 s (05:20) →
  `D-WORD_preview_takes1-12_music.mp4` 468.5 s (07:12) → `D-WORD_final_v1.mp4` (07:10) →
  `D-WORD_final_v2_music-leads.mp4` (07:37) → `D-WORD_final_v3.mp4` (18:37) → `D-WORD_final_v4_old-voices.mp4` (20:43).
- Intro versions: `out/intro/D-WORD_intro_v1.mp4` … `v5_original.mp4` (teaser song, then strict twos, then the title
  card, then the Lyria theme, then original colour).

### Contact sheets
- None in the repo. This research made temporary ones (final-film frames, references, before/after) in the session
  scratchpad: `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/dword/`
  (`sheet0.jpg`, `sheet1.jpg`, `moments.jpg`, `refs_sheet.jpg`, `before_after.jpg`). They may be cleared; rebuild them
  with ffmpeg if needed.

---

## Appendix: one real prompt (take 5, as sent; `dw/prompts/K05_whats-funny.md`)

References attached in this order: `C01` Stan, `C03` Chaz, `C02` Ron, `C08` Stan's acting poses, `E03` break room,
`P01` break-room dressing, `P05` the extended break. Settings: CapCut · 16:9 · 30 s · sound on.

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 5 · WHAT'S FUNNY? · THE BREAK ROOM, THE COUCH
References: @Image 1 — model sheet: STAN · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: RON · @Image 4 — acting sheet: Stan's forced laugh (the top-left pose only) · @Image 5 — background design: the break room of Hell's office · @Image 6 — prop sheet: the break room's couch, coffee table and dressing · @Image 7 — prop sheet: THE EXTENDED BREAK (Chaz's phone and its video, the chips, the remote)
Reference mode · 30 s · 10 cuts · 16:9 · 2D cel animation, adult comedy · spoken English: three voices, each line said a single time · no music

## SCENE INTENT
With nothing to do for the first time in eternity, Stan, the boss, tries to join his two slacker employees laughing at a video on the break-room couch. His forced laugh is too loud and too long; it frightens them more than anything he has ever said; they think they are about to be fired. He gives up, swears at them, and they collapse laughing again as he walks off. Genuinely funny, quick and dry: no sad music, no lingering on his face yet.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of the references: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. Every character on model in every drawing, with their sheet proportions. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns dark all the way to the tips, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie, grey-brown trousers, black shoes; hands with short plain nails; no glasses, no tail, no lanyard. His forced laugh as @Image 4's top-left pose: one hand flat on his chest, the other held out, mouth wide, eyes not joining in. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, a stubbly chin, blue headphones round his neck (never on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms, ripped dark jeans, black high-tops; no tail. RON on model as @Image 3: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, hairy forearms, navy polo with a pale stripe at collar and cuffs, black trousers, black work boots, a brown fluffy tail with a cream tip that wags when he laughs. Only these three, each once in a layout, never twice. No one else in the room in these layouts. No sheet backdrops, no names or captions.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — the break room as @Image 5 and @Image 6: the long red couch at the right with its green throw; the low coffee table in front of it (horn mug, takeaway cup, chips, books, remote); the horn lava lamp on the side table at the far right; the round table with red chairs and the vending machine at the left; through the doorway, the floor and the lava.
Props and their state — CHAZ'S PHONE as @Image 7, playing a video of an office chair winning a race. The bowl of chips and the remote on the coffee table. No laptop, no cup or trophy in anyone's hands.

## COLOUR KEY
The break room's own warm mauves and browns; the red couch and its green throw; the lava lamp's orange glow at the right; the cool glow of Chaz's phone on the two faces. Chaz's pink and black, Ron's orange and navy, Stan's olive green and white shirt. Bright and lively, a sitcom room.
Influences, each with its purpose — Fantastic Mr. Fox: the forced grin held too long, the eyes not joining in; one face performing while the faces beside it don't buy it; square-on deadpan staging. Into the Spider-Verse: Chaz and Ron's chaos, whole bodies crammed into the frame. The Office (UK): the boss trying far too hard to be one of the lads. Family Guy: cut away right after the joke. Character animation: Stan as BoJack Horseman and Archer, minimal (the laugh his only big movement, and it is a performance); Chaz as Helluva Boss and Smiling Friends, loose; Ron as Hotel Transylvania's big warm movement (movement only, not its 3D look). Grammar, never imitation: everything stays in the references' 2D style.
Layout and timing — flat layouts square-on to the couch, horizon line at the height of the seated heads; painted backgrounds held still; character animation on twos, snappy poses, clean holds; when Chaz and Ron laugh their whole bodies join in; Stan moves least of anyone except in the laugh. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
STAN: Flat, dry London English, unglamorous, the vowels of a man who stopped caring how he sounds. A man who sounds about forty, with a low, dry, flat baritone; unhurried, deadpan, every insult delivered at the same level as a weather report. He never raises his voice. When he forces a laugh it is a little too loud and a little too long, and audibly performed. Tired, not sad: the sadness is never in the voice.
CHAZ: Laid-back Southern California American. A young man in his twenties with a light, loose tenor and a slacker's drawl, a giggle always close; says "dude" and "brother" as punctuation. Fast when excited, lazy otherwise.
RON: Warm Texan American, slow and drawling. A huge man with a warm, booming bass and a big belly laugh that fills the room. Slow, friendly, a little simple; everything he says sounds like good news.
Only Stan, Chaz and Ron speak.

## AUDIO DESIGN
The break room: the vending machine's hum, the fridge; the tinny sound of the video from Chaz's phone (a chair's wheels, a crowd cheering); Chaz's giggle and Ron's belly laugh. Stan's forced laugh: loud, rhythmic, mirthless, "HA. HA. HA. HA." Then a dead silence where the laughter was. Their laughter erupting again at the end; Stan's footsteps walking away. No music.

## OPENING LAYOUT
The couch square-on as @Image 5 and @Image 6: Chaz and Ron slumped side by side on the red couch, Chaz at the left holding his phone up between them, both laughing; the coffee table in front; the lava lamp at the right.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — the couch
[TIME] 0.0–3.0 s
[LAYOUT] the opening layout, the couch square-on, the two of them from the knees up; background held.
[STAGING] Chaz at the left, Ron at the right, shoulders touching, the phone between them.
[ACTING] Both laugh hysterically at the phone, Chaz kicking his feet, Ron's belly shaking, his tail wagging. At 2.0 s Stan's legs and hands come into the layout at the left, standing by the arm of the couch.
[SFX] the phone's tinny video; their laughter.
[STATE OUT] Stan standing at the couch's end, looking down at them.
### CUT 2 — what's funny
[TIME] 3.0–5.0 s
[LAYOUT] Stan from the waist up at the left, the couch and the two below him at the right, seen past the couch's arm; background held.
[ACTING] Stan, hands in his pockets, flat.
[DIALOGUE] / V.O. STAN (about 3.3 to 4.3 s): "What's funny?" — flat, not curious.
[STATE OUT] Stan looking down at the phone.
### CUT 3 — the idiot
[TIME] 5.0–7.5 s
[LAYOUT] Chaz and Ron on the couch from the chest up, square-on; background held.
[ACTING] Chaz, still giggling, tilts the phone toward Stan without looking up.
[DIALOGUE] / V.O. CHAZ (about 5.2 to 6.8 s): "Nothing. Just this idiot." — giggling.
[STATE OUT] the phone tilted up toward Stan.
### CUT 4 — the video
[TIME] 7.5–9.5 s
[LAYOUT] the phone's screen as @Image 7 fills the frame: the office chair rolling down a corridor and winning a race.
[ACTING] The chair crosses the finish line; tiny cheering.
[SFX] the tinny video; then Ron's huge laugh bursts out over it.
[STATE OUT] the chair at the finish.
### CUT 5 — the forced laugh
[TIME] 9.5–14.5 s
[LAYOUT] a three-shot square-on: Chaz and Ron on the couch at the right, Stan standing at the left; background held.
[ACTING] Ron bursts into laughter. Stan looks at Ron. Then at Chaz. A beat. Then he forces himself to laugh, in @Image 4's pose: one hand flat on his chest, the other held out, mouth wide, "HA. HA. HA. HA.", a little too loud, a little too long, his eyes not joining in. Chaz and Ron stop laughing mid-breath and stare up at him, frozen.
[SFX] Ron's laugh, then Stan's loud, rhythmic forced laugh going on too long, then nothing.
[STATE OUT] Stan still laughing; Chaz and Ron staring, motionless.
### CUT 6 — scaring me
[TIME] 14.5–17.5 s
[LAYOUT] Chaz and Ron from the chest up, square-on, staring up out of the layout at the left (at Stan); background held.
[ACTING] Chaz leans away an inch, wide-eyed. Ron's tail stops.
[DIALOGUE] / V.O. CHAZ (about 14.8 to 16.2 s): "Dude, you're scaring me." — quiet, genuinely spooked. STAN, from out of the layout (about 16.6 to 17.1 s): "What?" — flat, still smiling stiffly.
[STATE OUT] the two staring.
### CUT 7 — fired
[TIME] 17.5–21.5 s
[LAYOUT] Stan from the waist up at the left, his stiff grin still on; Ron's head and shoulders at the right edge in the foreground, looking up at him; background held.
[ACTING] Ron, worried, slow. Stan answers through the stiff grin, the grin not moving.
[DIALOGUE] / V.O. RON (about 17.7 to 19.1 s): "Are we getting fired?" — slow, worried, still warm. STAN (about 19.4 to 21.2 s): "Why would you be getting fired?" — flat, through the grin.
[STATE OUT] Stan grinning stiffly.
### CUT 8 — you're laughing
[TIME] 21.5–24.5 s
[LAYOUT] Ron from the chest up on the couch, Chaz beside him; background held.
[ACTING] Ron says it simply; then Chaz and Ron turn their heads and exchange a long look.
[DIALOGUE] / V.O. RON (about 21.7 to 22.9 s): "You're laughing." — plainly, as if that explains everything.
[STATE OUT] Chaz and Ron looking at each other.
### CUT 9 — fuck you both
[TIME] 24.5–26.5 s
[LAYOUT] Stan from the chest up, square-on, alone in the layout; background held.
[ACTING] The grin drops off his face all at once to his usual flat look.
[DIALOGUE] / V.O. STAN (about 25.0 to 26.1 s): "Fuck you both." — flat, a weather report.
[STATE OUT] Stan, deadpan. Cut away right on the line.
### CUT 10 — they lose it
[TIME] 26.5–30.0 s
[LAYOUT] as cut 1, the couch square-on, Chaz and Ron from the knees up, Stan at the left edge; background held.
[ACTING] Chaz and Ron burst into laughter again, rolling against each other, Chaz kicking, Ron slapping his knee, his tail wagging hard. Stan turns and walks out of the layout at the left without looking back.
[SFX] their laughter; Stan's footsteps going.
[STATE OUT] the two of them helpless with laughter on the couch; Stan gone.

## PERFORMANCE ARC
Stan: flat → trying (the forced laugh, a performance) → stiff grin held through the questions → flat again → gone. Chaz: helpless laughter → spooked → helpless laughter. Ron: belly laugh → worried → plain → belly laugh.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
Social separation: Chaz and Ron share the couch and every layout; Stan stands apart, at the edge, and leaves alone.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Stan's holds long and still, his laugh rhythmic and mechanical. Mouths move only on their own lines and laughs, in sync. Hands with four fingers and a thumb, as on the sheets; Stan's nails short and plain. Horns, ears, tails and hair keep their drawn shapes. No morphing between drawings, no motion blur.

## AUDIO LOCKS
Eight lines in order, each said a single time, word for word: STAN "What's funny?" · CHAZ "Nothing. Just this idiot." · CHAZ "Dude, you're scaring me." · STAN "What?" · RON "Are we getting fired?" · STAN "Why would you be getting fired?" · RON "You're laughing." · STAN "Fuck you both." Stan's forced laugh between the second and third lines. Only Stan, Chaz and Ron speak. No music.

## CONTINUITY LOCKS
[POSITIVE] Stan, Chaz and Ron on model, each once per layout · the break room and couch as @Image 5 and @Image 6 · Chaz's phone and its video as @Image 7 · Stan's laugh pose as @Image 4
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · a look out at the viewer · any line other than the eight · a character drawn twice · anyone else in the room · Stan with glasses, teal horn tips, a tail, a lanyard or long black nails · a laptop or a gold cup · Chaz with headphones on his head, a single-X hoodie or a tail · Ron with an animal muzzle or an arrow tail · writing other than on the phone · music

## GENERATION PRIORITY ORDER
1. The 2D cel style and Stan, Chaz and Ron on model  2. The eight lines word for word, in order, each once, in sync  3. Stan's forced laugh, too loud and too long, and their frozen stare  4. "Fuck you both" and the laughter after it  5. The break room as @Image 5

## FINAL STATE
A laugh that should have been easy, made impossible: the boss tried to join in and only managed to frighten them, and they are laughing again before he has even left.
```

What came back (take log): all eight lines word for word, in order, once each, every mouth on its own line, "Fuck
you both." not bleeped. Faults: Chaz's phone changes between cuts; a wall sign with letters; Stan forces the laugh
with his eyes shut instead of open. Fixed for free with `tools/fix_k05.py`, the watermark tools and the cel pass.
