# Research 10: the Motion Graphics studio

For the explainer "How We Make Films with Claude", by Osita Miles.
Written 4 December 2026. Facts only, each with its source.

- **Reference state:** `origin/main` (tip `44ad09fb`, 1 Dec 2026). Read with `git show origin/main:<path>`.
- **Also read:** every branch, for any motion-graphics production. The only one is the graphics lane of the prize documentary on `origin/ccr-1ecbd2a4-3qp65v` (tip `47a49e82`, 30 Nov 2026; not merged into main). Its folder is `claude-youtube/prize-that-became-a-prison/`, called `P` below.
- **Skill reference:** `.claude/skills/cines-engine/references/motion-graphics.md` (106 lines), written in `ddc72309` (19 Nov 2026) and never changed since. Cited below as "mg ref §N". Its tools: `assets/gfx_template.html` (94 lines), `assets/plan_example.json` (8 lines), `scripts/canvas_render.js` (45 lines), all from the same commit.
- "(measured here)" marks something I measured or ran in this container on 3–4 Dec 2026.
- Scratch folder used below, called `$X`:
  `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra`
- No paid or generating service was called for this note.

---

## 0. Ten lines

- Motion Graphics is the handbook's studio for product launches, ads and explainers: supers, captions, route bars, data cards, end cards and disclaimers, drawn in code and laid over footage.
- On main it is one README. No job has its own folder yet. The method is a 106-line reference in the skill, with a template page, an example plan and a 45-line renderer.
- The method comes from one ad, FloWell (oil-field flow assurance, 84 s): the client's Blender previs, a new ElevenLabs voice, supers, a route bar, data cards, an end card, a disclaimer, a Lyria score. FloWell has no folder, footage or commit here. Only its lessons.
- One JSON plan holds every word and every timing. The graphics pages and the mix both read it, so a change is made once.
- Voice first. Captions take their in and out from the measured speech, and a super lands with the noun it names.
- Each graphic is a web page that draws one frame at any time t, on a transparent 1920×1080 canvas. A renderer turns it into video that keeps the transparency.
- ffmpeg lays the layers over the footage, frame-exact, and makes the subtitled and the clean versions from one graph.
- Every number on screen carries its source on the same card. Illustrations are labelled. Simulated pictures get a notice card, word for word as the client approved, for 8 to 10 seconds.
- Upscalers rewrite text: a FloWell upscale turned "1,000 ppm" into "1.000 ppn". So graphics go on after the upscale, and the skill keeps a mask recipe to repair it.
- The method's only use in the repo is the graphics of an unfinished documentary, on a branch. Eight fresh reviewers scored reels 2 to 9 between 6.4 and 7.7. None reached the 8.5 bar.

---

## 1. What the studio is

### 1.1 On main

| Path | What it is | Source |
| --- | --- | --- |
| `motion-graphics/README.md` | The studio's only file. "Product launches, ads and explainers: supers, captions, route and progress bars, data cards, product titles, end cards and disclaimers, designed in code (canvas pages rendered frame by frame, with alpha) and composited over footage or previs with ffmpeg, then voiced, scored and mixed." | `ddc72309` |
| `.claude/skills/cines-engine/references/motion-graphics.md` | "How to make one": 11 sections (Inputs · The plan · Voice first · Graphics pages · Compositing · Music and mix · Claims and disclaimers · Legibility · Upscaling and the text repair · Delivery · Design rules) | `ddc72309` |
| `.claude/skills/cines-engine/assets/gfx_template.html` | A graphics page with five modes: `supers`, `subs`, `title`, `endcard`, `notice`. Accent `#46ADB1`. Expects a `fonts.css` beside it | `ddc72309` |
| `.claude/skills/cines-engine/assets/plan_example.json` | A small plan for the template (placeholder copy) | `ddc72309` |
| `.claude/skills/cines-engine/scripts/canvas_render.js` | Renders any page that keeps the contract, to PNG stills or a video | `ddc72309` |

- The per-job layout the README asks for: `motion-graphics/<slug>/` with a `README.md`, `design/DECISIONS.md` ("wording, claims and disclaimers the client approved"), `gfx/` (the graphics pages), `tools/`, `audio/` and an ignored `out/`. "Client footage and logos are not committed unless the client allows it; keep a note of where they live instead."
- `SKILL.md` routes "Product launch, ad, explainer: graphics layers over footage or previs, VO, score" to `motion-graphics/` (line 17). A job can span studios: "a product video with AI shots is AI Film for the shots and Motion Graphics for the graphics" (line 23).
- `motion-graphics/README.md` is the only file under `motion-graphics/` on any branch. 12 of the 19 remote branches have the folder; the other 7 predate the studio (measured here: `git ls-tree` on all 19).

### 1.2 FloWell: the job the method comes from

What the files say, and all they say:

- "The method comes from the FloWell ad (oil-field flow assurance, 84 s, 2026): the client's Blender previs and storyboard, a new ElevenLabs voice, previs-style supers, a route bar, data cards, an end card and a disclaimer, a Lyria score, delivered subtitled and clean." (mg ref line 3)
- Its plan, as the example in mg ref §2: `"fps": 24, "total": 84.375`; a super "Representative flowline" / "Wax and sludge · deposit varies by asset" at 12.6–23.9 s; a route bar with stops Offshore, Onshore field, Manifold, Tank farm, Refinery; the title "FloWell" with "Pour point depressant · wax suppressant" at 24.6–29.3 s; cards `lab` 66.667–72.667, `map` 72.667–76.875, `end` 76.875–84.375.
- Its voice: ElevenLabs **Brian** `nPczCjzI2devNBz1zQrb` (`references/sound.md` line 66).
- Its upscale accident: "a FloWell upscale turned '1,000 ppm' into '1.000 ppn' and middle dots into dashes" (`references/ai-film.md` line 103).
- Its notice card: "the FloWell 'Visual simulation notice' pattern" (`references/ai-film.md` line 110).
- `git log --all -S FloWell` finds only `ddc72309` (the skill), `04573078` (a mention in the prize film's voice plan) and two research-note commits (`a7496871`, `8f88e3d3`). No FloWell folder, footage, plan, script, mix or render exists on any branch. Its date is "2026" and nothing more.

### 1.3 Productions on any branch

- No `motion-graphics/<slug>/` exists on any branch.
- The one production that uses the method is the **prize documentary's graphics lane**, `P/gfx/` on `origin/ccr-1ecbd2a4-3qp65v`: 75 commits touch it, from `0b4e34ad` (27 Nov 10:06, "Add the story-type page with cinetic's motion numbers and a three-look board") to the thumbnails of 30 Nov. Its edit lists call the skill's own `canvas_render.js` for the route-map and case-file pieces, and `screen.html` is "rendered with the skill's `canvas_render.js --size 1500x1000`" (`P/gfx/README.md`).
- It is filed under Claude YouTube, not Motion Graphics, because its main deliverable is a YouTube documentary (`SKILL.md` line 23). Research 05 covers that film; section 3 below covers only its graphics.

---

## 2. How a motion-graphics job works (the skill's method)

### 2.1 Inputs

"The footage or previs (with its frame rate and exact length), the storyboard, the brand (logo files, colours, typefaces), the approved script, every claim with its source, and the deliverables list (lengths, aspect ratios, subtitled or clean, platforms)." (mg ref §1)

### 2.2 The plan: one source of truth

- "Every timing and every word lives in one JSON plan (`design/plan.json`), read by the graphics pages (`--plan`) and the mix script, so a change of copy or timing is made once" (mg ref §2).
- Keys: `fps`, `total`, `vo` (take, `at`, `speech` span, `sub` span, text), `supers` ([t0, t1, line, second line]), `route` (stops, spans), `title`, `cards`.
- The template's own example adds `subs`, `endcard` (line, call to action, small print) and `notice` (heading, paragraphs, `seconds`: 10) (`assets/plan_example.json`).

### 2.3 Voice first

1. "Write the script to the picture's beats; read it aloud against the cut for length."
2. Voice it line by line (ElevenLabs); "audition two or three voices with the client's brief, keep the one chosen in `DECISIONS.md`". Two or three takes of hard lines, ranked by earshot or by ear.
3. "Measure each take's speech span (RMS above 10 % of peak, 10 ms frames) and place it on the timeline; captions take their in and out from the speech, not from the line's slot."
4. "A super lands with the noun it names, a number lands as it is said."
- To replace an existing voice: separate it with Demucs `htdemucs` (two stems) and keep the accompaniment as the effects bed.

Source: mg ref §3.

### 2.4 Graphics pages: supers, captions, cards, disclaimers

- Copy the template into `gfx/`, set the brand's palette and typefaces, add modes. "Each mode draws one frame at time `t` on a transparent 1920×1080 canvas (`window.draw(mode, t)`), all text from `PLAN`." (mg ref §4)
- **The page contract** (`canvas_render.js` header): a `<canvas id="c">`; `window.draw(mode, t)`; `window.READY = true` once fonts and images have loaded; `window.PLAN` set from `--plan`.
- **The template's five modes** (`gfx_template.html`, rendered here, section 5.2):
  - `supers`: chips top left, a teal bar on the left, plus the route bar top right (stops joined by a line, the current stop large and bold).
  - `subs`: an italic caption on a dark box, bottom centre, two balanced rows.
  - `title`: the product name and its one line.
  - `endcard`: tagline, call to action, small print.
  - `notice`: a heading in the mono accent ("VISUAL SIMULATION NOTICE"), then the paragraphs.
- "Full-frame cards that replace the picture (a data card over darkened footage, a map, the end card) render as their own clips; overlays render as `.mov` with alpha." "Look at stills composited over the real footage before rendering sequences: legibility depends on what is underneath." (mg ref §4)

### 2.5 Rendering with alpha

```sh
S=.claude/skills/cines-engine/scripts
node $S/canvas_render.js gfx/gfx.html stills out/st supers:14 subs:14 title:27 --plan design/plan.json   # review first
node $S/canvas_render.js gfx/gfx.html seq supers 0 84.375 out/supers.mov --plan design/plan.json       # alpha layer
node $S/canvas_render.js gfx/gfx.html seq subs   0 84.375 out/subs.mov   --plan design/plan.json
node $S/canvas_render.js gfx/gfx.html seq notice 0 10     out/notice.mp4 --plan design/plan.json       # opaque card
```

- Headless Chromium through Playwright; frames piped to ffmpeg. "A .mov output keeps the alpha (QuickTime RLE, for overlaying); .mp4 is opaque H.264 (CRF 14)." Options `--fps 24 --plan plan.json --size 1920x1080` (`canvas_render.js` header).
- Measured here: a 2 s `supers` sequence is 48 frames, `qtrle`, `argb`, 1920×1080, 1,104,354 bytes, rendered in 2.9 s.

### 2.6 Compositing with ffmpeg

"Frame-exact rules that saved hours" (mg ref §5):
- Force every layer onto one clock: `setpts=N/(24*TB)`.
- Pad short layers with `tpad=stop_mode=clone`; cut with `trim=end_frame=N`.
- Overlay with `eof_action=pass` (or `repeat` for a held card).
- Concat segments, then `trim=end_frame=<total frames>`; check the count with `ffprobe -count_packets`.
- Make both versions from one graph with `split`: footage → supers overlay → `split` → one branch gets the subtitles (`_subtitled.mp4`), one does not (`_clean.mp4`), both libx264 CRF 18, AAC 256k.
- To insert a card: build the base as a `concat` of footage segments and card clips (each 1920×1080, 24 fps, yuv420p), then overlay the layers on the whole.

### 2.7 Voice, score and mix

- **Score**: "one Lyria 3.5 piece shaped to the edit (a low problem, a lift where the product enters, the peak on the proof, thinning before the end card, a resolve), about 89 s per piece". Or Stable Audio for beds and stingers (mg ref §6).
- **The original's effects bed**: kept 9 dB down where it carries real effects ("whooshes, gurgles, keys"), faded where the score takes over.
- **Ducking**: "target music 12 dB under the voice's one-second level, at most 10 dB of ducking, 60 ms attack, 450 ms release, measured at 1 ms control rate (a numpy loop)". `references/sound.md` line 84 sets this beside the film rule (a 9 dB bed duck) and the narrated-game rule (−19 dB).
- **Loudness**: −14 LUFS integrated for web and social, −16 for rooms, true peak −1 dBTP, two-pass `loudnorm`. (Claude Film masters sit at −18 LUFS, −2 dBTP: `references/sound.md` line 86.)
- earshot has a mode for this studio, `earshot critique FILE --video V` ("Scorecard against professional launch films, with timestamped fixes (motion graphics, launches)", `references/sound.md` line 48). No run of it is recorded anywhere.

### 2.8 Claims and disclaimers: `DECISIONS.md` and `COPY.md`

- `design/DECISIONS.md` holds "wording, claims and disclaimers the client approved" (`motion-graphics/README.md`) and the chosen voice (mg ref §3).
- "Approved copy (claims, numbers, disclaimers) is also kept verbatim in `design/COPY.md` with sources." (mg ref §2)
- Rules (mg ref §7):
  - "Every number on screen has a source line on the same card ('Source: supplied summary, …') and the conditions that bound it ('one crude sample, not a production figure')."
  - "Label what is illustrative where it is shown ('Illustrative comparison · not test data', 'Proposed application · not yet deployed', 'Stylised map · reconstruction, not project footage')."
  - Testimonials carry "Testimonial supplied by the client. Not independently verified." unless verified.
  - "AI-generated or simulated visuals get a notice card after the end card, word for word as approved (… 8 to 10 s, silence or the score's tail under it)."
- Design rule: "Never invent customers, metrics, testimonials or product screens; real words in any interface you draw." (mg ref §11)

### 2.9 Legibility

At 1920×1080, "as finally delivered (phones included)" (mg ref §8):
- Captions at least 48–50 px on a 0.7-opacity box, two balanced rows at most, bottom centre, 40 px above the edge.
- Supers 40 px (secondary 34 px) in chips. Data labels no smaller than 26 px. Small print 25–27 px, "held long enough to read twice".
- Title-safe: 5 % in from each edge. When elements collide, "wrap the super to a maximum width rather than shrinking anything".
- "A bigger caption box can cover a disclaimer line (move the card's text up)."

### 2.10 Upscaling, and repairing text an upscaler damaged

"Upscale or enhance the clean picture before graphics go on." If a texted video was upscaled anyway (mg ref §9):
1. A mask from the alpha of the original text layers: `alphaextract`, `blend=lighten`, a threshold just above zero, three or four `dilation` passes, `gblur=sigma=2`.
2. `maskedmerge` the upscaled frames with a text-free base, in `gbrp`.
3. Overlay the text layers again; replace full-frame text cards whole.
4. Copy the audio from the upscaled file; check the frame counts match.

### 2.11 Delivery

`_subtitled.mp4` and `_clean.mp4` (plus `.srt` if wanted), H.264 High, yuv420p, CRF 14–18, AAC 256k 48 kHz, `+faststart`. "Look at a contact sheet of the final at the moments with the most text, and at one crop of the smallest text at full size, before sending." Cut-downs (60 s, 30 s, 15 s, 9:16) reuse the same plan (mg ref §10).

### 2.12 Design rules

From mg ref §11 (adapted from MengTo's Skills, MIT; `references/external.md`):
- **Motion**: entrances ease out, moves ease in-out, exits ease in and run faster; "never scale from zero; no overshoot on type". Elements arrive 0.05–0.15 s before the word that names them.
- **Timing of a short piece**: "the first 0.3 s is already a composed picture; the main beat lands by about 40 % of the length, a second beat by about 70 %, a composed poster by about 85 %".
- **"7 → 8"**: "a dead ending is the biggest fault; then a timid final frame, words too small, a slideshow of states, no stated point, stock imagery (particle globes, nebulas, orbiting icons)…".
- **Type and colour**: one sans, one mono; one accent; dark translucent boxes "so footage reads through".
- **The removal test**: "name each element, say its job, remove it in your head; if the message survives, delete it."
- **Restraint**: "one idea per card, one focal point at a time; the footage is the hero."

### 2.13 Reviews

"Two fresh judges (subagents) that see only frames and a contact sheet score against a fixed scale; the lower score counts; fix only what both name; stop when two rounds do not move the score, and say what is still short." (mg ref §11)

---

## 3. The one production: the prize documentary's graphics (branch only)

### 3.1 What and when

- On 27 Nov the author moved the lead session's lane to graphics: "move my lane to the motion graphics", "starting with the document composite and the story type, method from cinetic" (`P/design/DECISIONS.md`, "Lanes after the handbacks").
- Tools, as decided: "motion graphics as HTML canvas `draw(t)` pages rendered with Playwright" (`P/design/DECISIONS.md`, Tools).
- First commits, 27 Nov: `0b4e34ad` 10:06 story type and a three-look board; `e79d6012` 10:16 the document composite; `65794a91` 10:53 the laptop screen, the route map and the calendar; `abab361f` 10:55 "Apply motion graphics review 01".
- The branch is not merged into main (measured here). The film is unfinished (research 05).

### 3.2 What it is made of (`P/gfx/README.md`)

"The film's type and documents, built in code; every frame is a function of t."

| File | What it makes |
| --- | --- |
| `type.html` + `type_render.js` | The story type: place and date supers, YES landing twice, YES eroding into WHEN?, the sentence changing in place, the rolling years, the title, chapter titles |
| `doc_composite.py` | A real document page pinned onto a blank sheet in a Blender plate through corner pins, lit by the plate, a marker over the lit phrase |
| `screen.html` | "an invented, unbranded mail client", rendered with the skill's `canvas_render.js --size 1500x1000`, then pinned onto the laptop |
| `route.html` | "The route map in seconds": `leg1` (Chicago → Hong Kong, 9 DAYS), `mainland`, `split`. "The mainland is a region, never a pin." |
| `scale.html` | The check-in scale: a bar fills, OVERWEIGHT blinks, "no weight shown: the sources say only 'slightly over'" |
| `seam.html` | "The film's only red", along a 212-sample path of the bag's seam |
| `split.py`, `montage.py`, `plate_type.py` | The split frame, the cold-open flash-forward, type over a slowly moving plate "so none is a frozen still" |

### 3.3 The review log (`P/design/reviews/GFX_REVIEW_01.md`, 185 lines)

- **Review 01** "from the author, 27 November 2026": "The author passed on an editorial review of `graphics_preview_1` (27 s, silent)". Scores: editorial 8.5, visual identity 9.2, cinematography and composition 8.8, motion and pacing 8.0, narrative integration 8.2, documentary clarity 8.3. Five changes, all made in `abab361f`: a closer testimony (zoom 3.0–3.2 → 4.1–4.35), a second YES that escalates, DEATH SENTENCE / WITH A TWO-YEAR REPRIEVE / 2017, slower years, WHEN? kept for the end. Its closing line became the rule: "make an ordinary word, object or piece of evidence mean more every time the audience sees it."
- **Fresh reviews**, one reviewer a reel, "each seeing nothing before", against a pass bar of 8.5:

| Reel | Date | Score | Note | Commit |
| --- | --- | --- | --- | --- |
| 2 | 27 Nov | 6.4, fail | "only the place super and the document passed"; fifteen faults | `2530cfcb` 12:24 |
| 3 | 27 Nov | 7.0, fail | the document passes at 8.5 | `bfd96b81` 14:10 |
| 4 | 27 Nov | 7.5 | six pieces at the bar | `2a7bd5ca` 16:25 |
| 5 | 27 Nov | 7.2 | "The scores have levelled around 7.2-7.5; the maps stayed the weakest (5-6.5) through every round" | `2a7bd5ca` |
| 6 | 27 Nov | 7.2, fail | maps rebuilt "as one system" | `9cfe2568` 19:56 |
| 7 | 27 Nov | 7.7, fail | YES twice, the seam, YES → WHEN? at 8.5 | `86e1e4e1` 28 Nov 02:51 |
| 8 | 28 Nov | 7.5, fail | | `b4e40da0` 06:52 |
| 9 | 28 Nov | 7.3, fail | fifteen faults, each with what was done for reel 10 | `b4e40da0` |

- After that: `7f32ff56` (28 Nov 10:03) "Reel 11 fixes: Great Lakes, a lit mainland with relief, AUSTRALIA in the safe area…". No score for reels 10 or 11 is in the log.
- Claims kept to the sources, from the fix tables: Taiwan not lit as mainland; no Sydney; "9 DAYS" checked against source S1; no packet drawn ("the film's rule is schematic only"); the market named.
- Compared with the skill (§2.13): the log uses one fresh reviewer per reel, not two judges with the lower score counting.

### 3.4 Where the author's rules differ from the skill's

- **No labels, ever.** "On-screen labels: **None, ever.** No source credits on shots, no citations or S1–S9 codes, no 'reconstruction', 'AI voice' or 'opinion' tags … The author, 26 November 2026: 'Never add this.' The narration carries the attribution; sources go in the YouTube description" (`P/design/DECISIONS.md`). The skill's client-ad rule is the opposite: a source line on every card and a notice for simulated pictures (mg ref §7). Two kinds of film, two rules; the author decided this one.
- **The type look changed.** 27 Nov: the lead session chose look B, "cinema serif" (Cormorant Garamond), from the three-look board `design/boards/type_looks.jpg`. 28 Nov: "The author rejects still plates with 2D pushes, and the cinema-serif story type ('… Your text, the way you're using your text is so bad... It's boring')". The new text look: Archivo for words, IBM Plex Mono for typed records, "one cold cyan accent (#8AD8E4) reserved for time". The author: "And I love this" (`P/design/DECISIONS.md`, "Animation and text", "Text look").

---

## 4. Not found

- **FloWell itself**: no folder, plan, `COPY.md`, `DECISIONS.md`, script, voice takes, score, footage, renders, client name or exact date on any branch. Everything known is the skill's few lines (1.2).
- **Any `motion-graphics/<slug>/` job**, and so any real `design/plan.json`, `design/COPY.md` or client `design/DECISIONS.md`.
- **A motion-graphics mix**: no recorded use of the ad ducking rule, the −14 LUFS target or `earshot critique`.
- **A use of the upscale repair recipe** (§2.10) in any committed tool.
- **Reels 10 and 11's scores** in the prize review log; whether the graphics were ever signed off.
- **Who wrote review 01.** The log says only that the author "passed on" it.
- **Fonts for the template.** `gfx_template.html` expects a `fonts.css` beside it; none is in `assets/`, so it renders with fallback fonts (measured here).

---

## 5. What can be shown

### 5.1 Committed in the repo

- **On main**: no picture. Only code: `assets/gfx_template.html`, `assets/plan_example.json`, `scripts/canvas_render.js`, and `references/motion-graphics.md` (good on screen as code or text).
- **On `origin/ccr-1ecbd2a4-3qp65v`** (the prize film's own boards; read the cautions in 5.3 first):

| Path (in `P`) | Size | What it shows |
| --- | --- | --- |
| `design/boards/type_looks.jpg` | 2880×1620, 231,238 B | Three type looks (light sans, Cormorant serif, bold condensed) on the same three plates: "2014 / CHINA", "YES" over two bags in a spotlight, "DEATH SENTENCE 2017" beside a statue figure in a spotlight |
| `design/boards/place_supers.jpg` | 1920×1080, 108,762 B | Four place supers in the serif look: CHICAGO, HONG KONG / 9 DAYS, 2017 (a courtroom), JULY 2026 (a prison gate in rain) |
| `design/boards/chapter_titles.jpg` | 1920×1080, 106,760 B | Chapter titles in the serif look the author later rejected |
| `design/gfx/relief_pacific.jpg` | 3168×1488, 343,580 B | The route map's relief: a hillshade of Natural Earth's public-domain shaded relief (research 05) |

### 5.2 Rendered here, for free

All worked. Playwright and Chromium were already installed. One render of each kind, at low priority, because the cores were shared.

```sh
X=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra
cd /home/user/cines-engine
mkdir -p $X/motion-graphics/src && git archive origin/main .claude/skills/cines-engine | tar -x -C $X/motion-graphics/src
cd $X/motion-graphics/src/.claude/skills/cines-engine
export NODE_PATH=/opt/node-tools/node_modules

# the template's five modes at t = 3 s, from the example plan (1.5 s wall)
node scripts/canvas_render.js assets/gfx_template.html stills $X/motion-graphics/stills \
  supers:3 subs:3 title:3 endcard:3 notice:3 --plan assets/plan_example.json
# page error "Failed to load resource: net::ERR_FILE_NOT_FOUND": no fonts.css beside the template; fallback fonts used

# a 2 s alpha layer (48 frames, qtrle argb, 2.9 s wall)
node scripts/canvas_render.js assets/gfx_template.html seq supers 0 2 \
  $X/motion-graphics/clip/supers_0-2s_alpha.mov --plan assets/plan_example.json

# composite two alpha stills over a gradient (1.0 s), and the alpha clip over a colour (2.5 s)
cd $X/motion-graphics/stills
ffmpeg -y -f lavfi -i "gradients=s=1920x1080:c0=0x1d3b4a:c1=0x0b1218:duration=1,format=rgba" \
  -i supers_3.png -i subs_3.png \
  -filter_complex "[0][1]overlay=0:0[a];[a][2]overlay=0:0,format=rgb24" -frames:v 1 composite_supers_subs_on_gradient.png
ffmpeg -y -f lavfi -i "color=c=0x1d3b4a:s=1920x1080:d=2:r=24" -i $X/motion-graphics/clip/supers_0-2s_alpha.mov \
  -filter_complex "[0][1]overlay=0:0:eof_action=pass,format=yuv420p" -c:v libx264 -crf 18 \
  $X/motion-graphics/clip/supers_0-2s_over_colour.mp4

# the prize film's route map, its own page, through the skill's renderer (1.7 s wall)
mkdir -p $X/motion-graphics/prize_src
git -C /home/user/cines-engine archive origin/ccr-1ecbd2a4-3qp65v \
  claude-youtube/prize-that-became-a-prison/gfx/route.html \
  claude-youtube/prize-that-became-a-prison/design/gfx \
  claude-youtube/prize-that-became-a-prison/gfx/fonts | tar -x -C $X/motion-graphics/prize_src
cd $X/motion-graphics/prize_src/claude-youtube/prize-that-became-a-prison
node $X/motion-graphics/src/.claude/skills/cines-engine/scripts/canvas_render.js gfx/route.html stills $X/motion-graphics/stills leg1:5
# then renamed to prize_route_leg1_5s.png
```

| File (in `$X/motion-graphics/`) | Size | What it shows |
| --- | --- | --- |
| `stills/supers_3.png`, `subs_3.png`, `title_3.png`, `endcard_3.png`, `notice_3.png` | 1920×1080 RGBA, 84 KB–1.2 MB | The template's five modes, each on a transparent canvas |
| `stills/composite_supers_subs_on_gradient.png` | 1920×1080, 158,479 B | Viewed: chips "Representative flowline" and "Deposit varies by asset" top left; the route bar top right (Offshore, Onshore field, **Manifold** current, Tank farm, Refinery); the italic caption "A caption timed to the voice, kept to two balanced rows at most when it runs long." on its dark box. The clearest single picture of the studio |
| `stills/sheet_template_modes.jpg` | 39,124 B | An xstack contact sheet of the five modes (chips and route bar, caption box, the "Product" title, end card, VISUAL SIMULATION NOTICE) |
| `clip/supers_0-2s_alpha.mov` | 1,104,354 B, 2.0 s, 48 frames | The supers layer animating in, with alpha |
| `clip/supers_0-2s_over_colour.mp4` | 50,240 B, 2.0 s | The same layer composited over a flat colour with `eof_action=pass` |
| `stills/prize_route_leg1_5s.png` | 1920×1080, 3,867,017 B | The prize film's route map at 5 s into `leg1`: the Pacific in relief, an arc from Chicago to Hong Kong, "HONG KONG / 9 DAYS" with 9 DAYS in the cyan time accent. No person shown |

The template's copy is placeholder text from `plan_example.json` ("Product", "The tagline"), with FloWell-like route stops. It is not the FloWell ad. Say so if it is shown.

### 5.3 What must not be shown, and what to check first

- **The prize film is about a real woman in prison** (research 05 §7.3). Its boards show statue figures, not faces, but the case is real. Check with the author before showing `type_looks.jpg` or `place_supers.jpg`; the route map still and the type board's YES-over-the-bags panel are the gentlest.
- **`P/gfx/typetest.html`** uses real archival photos and C-SPAN footage of the family. Do not render or show it.
- **`doc_composite.py` shots** pin real documents into the picture (some lines blurred as private). Do not render them for the explainer.
- **The serif boards show a look the author rejected** ("It's boring"). If shown, say so: that is the honest story.
- **No frames from other people's work.** The template stills and the route map are made from the repo's own code.

---

## 6. How to make one, in 10 steps

Distilled from mg ref §1–11 and `motion-graphics/README.md`.

1. **Open the job.** `motion-graphics/<slug>/` with `README.md`, `design/DECISIONS.md`, `gfx/`, `tools/`, `audio/`, ignored `out/`. Note where the client footage lives; do not commit it.
2. **Gather inputs.** Footage (fps, exact length), storyboard, brand, approved script, every claim with its source, deliverables.
3. **Write the plan.** `design/plan.json`: every word and every timing. Approved claims verbatim in `design/COPY.md`; the client's approvals in `DECISIONS.md`.
4. **Voice first.** Audition two or three voices, record the choice, measure each take's speech span, set captions from the speech.
5. **Build the pages.** Copy `gfx_template.html`, set the brand, add modes. One frame per `draw(mode, t)`, text from `PLAN`.
6. **Look first.** Render stills, composite them over the real footage, check legibility at phone size.
7. **Render the layers.** `.mov` with alpha for overlays, `.mp4` for full-frame cards.
8. **Composite.** One clock (`setpts`), pad and trim to exact frames, `split` for subtitled and clean.
9. **Score and mix.** Lyria shaped to the edit, the effects bed 9 dB down, the ad duck, −14 LUFS for the web.
10. **Review and deliver.** Two fresh judges, the lower score counts. Contact sheet of the busiest text. Deliver `_subtitled` and `_clean`, CRF 14–18, AAC 256k, `+faststart`. Upscale before the text, never after.

---

## 7. Draft narration (about 255 words)

> Osita's handbook has a studio for ads, launches and explainers. It's called Motion Graphics. The labels on the picture, the captions, the data cards, the small print at the end.
>
> On main, it's a single README. No job has its own folder yet. The method came from one ad, FloWell: eighty-four seconds for an oil-field product. FloWell itself isn't in the repo. Only what it taught.
>
> Here's how a job works. Every word and every timing goes in one plan file. Change a caption there, and every layer follows.
>
> The voice comes first. Claude measures where the speech starts and stops, and the captions follow the speech. A label lands with the word that names it.
>
> Each graphic is a small web page that can draw any instant, on a see-through background. A renderer saves the frames as video that keeps the see-through parts. Then ffmpeg lays them over the footage, frame-exact, and makes a subtitled and a clean version in one pass.
>
> Every number carries its source. Anything simulated gets a notice card, word for word as the client approved.
>
> One lesson is almost funny. An upscaler turned "1,000 ppm" into "1.000 ppn". So the text goes on last.
>
> The method's only real outing so far is the graphics for an unfinished documentary, on a branch. Eight fresh reviewers scored eight reels. The best was 7.7. The bar was 8.5. The log says so plainly.
>
> And for that film, Osita set a different rule: no labels on screen, ever. The narration carries the sources.

---

## 8. Sources

**On `origin/main`**: `motion-graphics/README.md`; `.claude/skills/cines-engine/references/motion-graphics.md` (§1–11); `.claude/skills/cines-engine/assets/gfx_template.html`; `.claude/skills/cines-engine/assets/plan_example.json`; `.claude/skills/cines-engine/scripts/canvas_render.js`; `.claude/skills/cines-engine/SKILL.md` (lines 17, 23, 40, 41); `references/sound.md` (lines 46–49, 64–67, 82–87); `references/ai-film.md` (lines 103, 110); `references/external.md` (MengTo, cinetic).

**On `origin/ccr-1ecbd2a4-3qp65v`** (`P` = `claude-youtube/prize-that-became-a-prison`): `P/gfx/README.md`; `P/gfx/route.html`; `P/design/DECISIONS.md` (Tools, On-screen labels, Lanes after the handbacks, Story type look, Animation and text, Text look); `P/design/reviews/GFX_REVIEW_01.md`; `P/design/boards/type_looks.jpg`, `place_supers.jpg`, `chapter_titles.jpg`; `P/design/gfx/relief_pacific.jpg`.

**Commits**: `ddc72309` (the studio and the skill); `04573078`, `a7496871`, `8f88e3d3` (the other FloWell mentions); on the prize branch `0b4e34ad`, `e79d6012`, `65794a91`, `abab361f`, `07f27a53`, `2530cfcb`, `bfd96b81`, `2a7bd5ca`, `9cfe2568`, `86e1e4e1`, `b4e40da0`, `7f32ff56`, `47a49e82` (tip).

**Earlier notes**: `research/03_cines_engine.md` (lines 48, 69–70, 95, 282), `research/05_prize_blender.md` (§2.12, §7.3; the rest of the prize film).

**Measured here**: the template stills, the alpha clip and its probe, the two composites, the prize route still (5.2); the search of all 19 remote branches for `motion-graphics/` and FloWell; board dimensions (ffprobe).
