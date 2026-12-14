# One More Christmas: fact sheet for the "how it was made" explainer

Every line of the narration must come from this sheet, and every bullet below ends with its source.

**How to read the sources.**
- A path in brackets is relative to `ai-film/one-more-christmas/` unless it starts with another top folder.
- An 8-character hex in brackets is a commit on branch `ccr-a1ca9fd6-0m96vq` (`git show --stat <hash>`).
- `origin/main:ai-film/d-word/...` is read from the `main` branch, because The D-Word's folder is not on this branch.
- "measured" means counted from the file itself, here (character counts, pixel sizes, frame arithmetic).

**Conventions.**
- All times are UTC on 13 December 2026 unless another date is given. A "about" time is the record's own wording.
- Gingerbread is "he", as in every file. The reindeer child is "they". The author, Osita Miles, is "the author" or "they".
- Where the record is silent, the sheet says "not recorded".

---

## 0. At a glance

- The film: *One More Christmas*, "a Christmas fairy tale", by Osita Miles. Tagline: "He was wanted as a cookie. He wanted to belong." [design/DECISIONS.md; design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- What was made: 90 s of new 2D cel footage in two 45 s beats, *Wanted* and *A Place at the Table*, continuing a 30 s 3D trailer. [design/DECISIONS.md]
- How the picture was made: the author generated it in CapCut Video Studio with Seedance 2.5, from prompts and twelve reference sheets prepared with Claude. [design/DECISIONS.md; prompts/K04_wanted.md]
- The sheets cost 24 Higgsfield credits in all (12 sheets at 2 credits). [refs/jobs.json; prompts/refs/RUN.md]
- The score was written in code with numpy; the edit was done with ffmpeg scripts. [tools/score_beat1.py; tools/score_beat2.py; tools/edit_beat1.sh]
- 24 commits, from 05:08:29 to 07:46:43, 2 h 38 min in all (measured from the commit times). The deadline was 07:59. [ec080f94; 74d927c4; design/COMPETITION.md]

---

## 1. The brief

### What the author gave

- A PDF, *One More Christmas: Screenplay + Visual Bible*, marked "Production development draft • 13 December 2026" and "CapCut × Machine Cinema / Wanted: Gingerbread". It has 11 pages. [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- The PDF plans "95 sec total": the "30-second supplied trailer + 65 seconds of proposed new footage", 16:9, 24 fps, no dialogue. [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- Its logline: "A living gingerbread man discovers he is the missing centerpiece of a Christmas feast. When a chance at freedom conflicts with a small act of kindness, he chooses to help a child and returns to the very table he fears." [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- Its dramatic question: "Is he a dessert or a guest?" [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- It holds seven scenes and a fifteen-shot edit map for 00:30–01:35. The decision log holds them "as written". [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf; design/DECISIONS.md]
- Its closing rule: "No dialogue, narration, explanatory flashbacks, villain speeches, exaggerated sobbing or moral at the end. No constant music." [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- The 30 s 3D trailer, kept as `source/trailer.mp4` and never committed. [design/DECISIONS.md]
- The trailer measures 1920×1080, 24 fps, 721 frames, 30.042 s of picture. It has five shots, joined by three hard cuts and one whip-pan. [design/TRAILER.md]
- The author's notes of 13 December added four visual influences: *Klaus*, *Ernest & Celestine*, *The Snowman* and *Wolfwalkers*. [design/DECISIONS.md]

### The competition

- Name: the CapCut Seedance 2.5 4K "Wanted: Gingerbread" Challenge, which the decision log calls the CapCut × Machine Cinema competition. Its page is hub.machinecinema.ai/competitions/capcut-seedance. [design/COMPETITION.md; design/DECISIONS.md]
- The pages were read at 05:04 through r.jina.ai; their hosts were added to the environment's network for this. [design/COMPETITION.md]
- Organiser, quoted: "Machine Cinema (Fantastic Day Corporation) runs the challenge and picks the winners. CapCut sponsors it and funds the prizes." [design/COMPETITION.md]
- The brief, quoted: "Watch the 30-second trailer, then show us what happens next." "Continue the chase, reveal the truth, or go somewhere unexpected." [design/COMPETITION.md]
- Dates, quoted: "Dec 2 – Dec 12". "Submit by Sat, Dec 12 at 11:59 PM PST", which is 07:59 UTC on 13 December. [design/COMPETITION.md]
- Winners announced "by December 28, 2026". [design/COMPETITION.md]
- The entry rules, quoted [design/COMPETITION.md]:
  - "Your own original work, made during the 10-day challenge."
  - "Made in CapCut Video Studio."
  - "A complete AI short film that continues the Wanted: Gingerbread trailer."
  - "At least 30 seconds of new footage."
  - "A clear link to the trailer's characters, world or premise."
  - "A story that holds together."
  - "Your CapCut project link." [design/COMPETITION.md]
- The model, quoted: "Seedance 2.5 4K" in CapCut Video Studio. "Pick Seedance 2.5 Draft in Video mode for quick, low-cost 480p versions", then "Generate 1080p/4K final". "Claim your credits first: they take 1 to 2 business days." [design/COMPETITION.md]
- References, quoted: "You can use the trailer's characters and CapCut's reference sheets for this challenge." [design/COMPETITION.md]
- The post: a public post on TikTok, Instagram, X or YouTube with `#CapCutUS #4KforSeedance25 #Gingerbread`. "Prizes need the post." [design/COMPETITION.md]
- Submitting, quoted: "Your film, the public post, and your CapCut project link. Enter as many films as you like, and edit them until the deadline." [design/COMPETITION.md]
- Rights, quoted: "you need the rights to everything in it: music, voices, and anyone's face or name." "Keep your project files, because we may ask for them." [design/COMPETITION.md]
- Judging is on "creativity, story and visuals", with no weights given. [design/COMPETITION.md]
- Prizes: 1st $3,000, 2nd $2,000, 3rd $1,000. [design/COMPETITION.md]
- The rules do not say [design/COMPETITION.md]:
  - the aspect ratio, resolution, frame rate or file format;
  - whether the trailer itself may be included;
  - any limits on other tools;
  - anything about a change from 3D to 2D. [design/COMPETITION.md]
- The run sheet planned the whole job in "about 2 h 50 min from 05:05 UTC". [design/CAPCUT_RUN.md]

---

## 2. The big decision: continue a 3D trailer in 2D cel, "made like The D-Word"

- The change of medium is in the author's own bible: "A deliberate change of form. 3D trailer → 2D cel animation. The world, action and emotional reality remain continuous." [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- The decision log: 3D trailer → 2D cel at about 00:30, "through the trailer's snow cloud (29.50 s), as a visual wipe, not a change of universe; no return to 3D." [design/DECISIONS.md]
- The bible's own test: "The snow cloud is a visual wipe, not a change of universe. Preserve the sound bridge, location, movement and palette." [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- The bible's transition: "No portal, flashback, dream effect or explanatory title." [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- The bible names its basis as "the agreed One More Christmas story and D-Word-inspired cel direction". [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf]
- Why 2D rather than 3D, beyond those lines: not recorded. [checked: design/DECISIONS.md; the PDF; the commit bodies]
- "Made like" in the decision log: *The D-Word*, with "bible, line-free take plan, one package per take, each take 'straight on from' the last take's last frame, free fixes first, the cel pass." [design/DECISIONS.md]
- The lesson carried over, quoted in the run sheet: a 2D reference holds the 2D look far better than a 3D one ("the D-Word's lesson: 'put the look in the reference frame'"). [design/CAPCUT_RUN.md]

### What The D-Word was

- *The D-Word: Employee of Eternity*, written and directed by Osita Miles: an 8:44 adult office comedy in 2D cel animation, made 1–2 December 2026. [origin/main:ai-film/d-word/README.md]
- The author made its fourteen takes in CapCut. Each take had one package, written on the skill's 2D auteur template. [origin/main:ai-film/d-word/README.md]
- Its credits say it was "Made with free credits from @CapCut". [origin/main:ai-film/d-word/README.md]
- Its 2D rule, from the author on 1 December: "we will use 2D terms, not 3D terms, not 3D or camera and film terms". This produced a 2D version of the auteur template, "same sections, same order, 2D words". [origin/main:ai-film/d-word/design/DECISIONS.md]
- *One More Christmas* reused that rule. Its sheet prompts say the photographic words in 2D terms, "as the author ruled for 2D films on 1 December 2026". [prompts/refs/README.md]
- Its takes are "written on the 2D AUTEUR template, as The D-Word's takes were". [prompts/H01_wanted-and-welcomed.md]

### The look rules

- **Line:** "a clean dark-brown line of even weight, a little heavier on the silhouette edges". The sheets use dark brown #2B1B17. [prompts/K04_wanted.md; prompts/refs/README.md]
- **Colour:** "flat local colour with one cel-shade tone and small warm highlight shapes". Backgrounds are "painted like gouache in flat layered planes". [prompts/K04_wanted.md]
- **Twos:** "Animated on twos, about 12 drawings a second, with held poses; quick impacts and the bolt on ones." [prompts/K04_wanted.md]
- **Effects:** snow, breath puffs, foot puffs, crumbs, light sweeps and speed lines are "drawn by hand as flat shapes". The look is "not 3D, not CG, not photoreal, not a render, no plastic gloss, no realistic fur". [prompts/K04_wanted.md]
- **Acting:** exaggerated in the chase, restrained in the emotional scenes: "subtle eye movements, held poses and silence". [design/DECISIONS.md]
- **Influences as grammar, not imitation.** Each influence goes into the prompt with its purpose. For example, "Klaus: painted winter light and warm windows against the blue night"; "Wolfwalkers: expressive chase movement, shape language and bold composition". The rule ends: "Grammar, never imitation: everything stays 2D cel." [prompts/K04_wanted.md]
- The decision log puts it the same way: "Principles, never copied designs or shots." [design/DECISIONS.md]
- The bible's creative DNA adds *The D-Word* (cel acting, held poses), *Paperman* (economical visual storytelling) and *Flow* (environmental emotion). [design/DECISIONS.md]
- **Cold outside, warm inside:** "Every window is warm amber, and the gift is the only strong red in the snow: cold outside, warm inside." [prompts/K04_wanted.md]
- **Never pink:** "Never pink, never magenta." This is in both beats' colour keys. [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]
- **Palettes:** the PDF's colour script. [design/DECISIONS.md]
  - Exterior: Night #16283F, Blue #435A76, Snow shade #8BA1B9, Snow #E1E7EC, Police red #C64B58.
  - Interior: Wood #472A26, Shadow #875039, Cookie #B77745, Amber #F2CB8A, Ribbon #A72E3E.
- **Layout:** "No camera moves, no depth of field, no lens effects." [prompts/K04_wanted.md]
- **No dialogue:** "No one speaks: no voices, no words, no singing, no narration." [prompts/K04_wanted.md]

---

## 3. The reference sheets

### Which twelve

- **Characters:** C00 line-up (everyone to scale), C01 Gingerbread, C02 reindeer officers, C03 reindeer child and family. [prompts/refs/README.md]
- **Places:** E01 village side street, E02 bakery window, E03 gate and banquet hall outside, E04 banquet hall inside. [prompts/refs/README.md]
- **Props:** P01 platter and picture card, P02 red gift, P03 chair, P04 cookies and the bite. [prompts/refs/README.md]
- C01 was asked for [prompts/refs/README.md]:
  - four views: front, 3/4, profile and back;
  - six expressions: neutral, fear, realisation, resolve, eyes closed, restrained smile;
  - "a scale bar in head heights". [prompts/refs/README.md]
- Every sheet asks for "no lettering, numbers or labels drawn on any sheet". No film is named in any sheet prompt. [prompts/refs/README.md]
- The background villagers have no sheet. [prompts/refs/README.md]
- Each sheet came back at 2688×1520 px (measured). [refs/*.png]
- The twelve prompts as sent total 107,896 characters (measured). They run from 3,985 (C00) to 12,506 (P01). [prompts/refs/sent/*.txt]

### Model, service, cost, accounts

- All twelve were made on GPT Image 2.6 (`gpt_image_2_6`) on Higgsfield: 16:9, quality high, 2k, one candidate. This was the author's choice. [prompts/refs/RUN.md; design/DECISIONS.md]
- That choice overrode Claude's suggestion of Nano Banana Pro for the four places. [prompts/refs/RUN.md; prompts/refs/README.md]
- The price was 2 credits a sheet, flat. It was quoted at 05:33 with 7, 5 and 2 references attached, so the number of references does not change it. Twelve sheets: 24 credits. [prompts/refs/RUN.md]
- Two Higgsfield accounts were used. [refs/jobs.json; prompts/refs/RUN.md]
  - Waves 1–4 (C01, E01, C02, P04, C03, C00) were made on an "ultra" plan account.
  - Waves 5–6 (P01, P02, P03, E03, E02, E04) were made on a "plus" plan account.
- At 06:16 the connector showed a different account: plan "plus", 216.75 credits, and none of waves 1–4 in its history. Waves 5–6 were held until the author said which account pays. [prompts/refs/RUN.md]
- The author's answer, quoted: "yes it's mine, make waves 5-6 on this account." [prompts/refs/RUN.md]
- The trailer frames were cut by frame number (time × 24) and uploaded to Higgsfield for free. They were never committed. [prompts/refs/RUN.md]
- Every prompt was checked after sending against its file in `sent/`: "all went out character for character". [prompts/refs/RUN.md]

### The waves

- The run goes in six waves, because a sheet that uses another sheet waits for it. [prompts/refs/RUN.md]
  - 1: C01, E01
  - 2: C02, P04
  - 3: C03
  - 4: C00
  - 5: P01, P02, P03, E03
  - 6: E02, E04
- The author said "Yes" to the whole chain at 05:35. [prompts/refs/RUN.md]
- The first six sheets (waves 1–4) were committed at 05:44:08. [7c7bbca6]
- Waves 5–6 were made at 06:22–06:27 and committed at 06:29:10. [prompts/refs/RUN.md; 7337a100]
- Between waves, each sheet was checked against its own traps. These are the counts and placements that drift: three buttons, white eyes with brown pupils, the wrist and ankle zigzags, no lettering, the four views at one scale. [prompts/refs/RUN.md]

### What the checks found (drift)

- **C01 Gingerbread** (pass): the back view has the wrist and ankle zigzags, which the prompt forbids. The close-ups show zigzags at the shoulders. "The scale bar's ticks are not head-heights." [prompts/refs/RUN.md]
- **E01 street** (pass): drawn at eye level, not from the trailer's high last frame. The cart carries snow and no gifts. [prompts/refs/RUN.md]
- **C02 officers** (pass): "They scowl in every drawing, including the close-up that asks for a neutral face." [prompts/refs/RUN.md]
- **C03 child** (pass): "The mother has small eyelashes (the prompt forbids them)." [prompts/refs/RUN.md]
- **C00 line-up** (**held**): everyone was drawn too large against Gingerbread. [prompts/refs/RUN.md]
  - Officer's cap: 0.87 of his height (asked 0.75).
  - Child: 0.55 (asked a little under 0.5).
  - Father: 0.91 (asked 0.8).
- **P01 platter** (pass): the card's buttons are drawn pink, not white with a pink rim. [prompts/refs/RUN.md]
- **P02 gift** (pass): the bow is about 0.8 of the box (asked about half). [prompts/refs/RUN.md]
- **P03 chair** (pass): the wood is a warmer red-brown than walnut (median 116, 63, 42 against 94, 59, 46). [prompts/refs/RUN.md]
- **E03 gate and hall** (pass): "Four steps, not five." The hall's interior shows through the doors. [prompts/refs/RUN.md]
- **E02 bakery** (pass): the card stands beside the platter, not in front of it. One basket, not a stack. [prompts/refs/RUN.md]
- **P04 cookies and E04 hall inside** (pass): no drift noted. [prompts/refs/RUN.md]

### The fixes made by hand (free)

- **C00 pasted to size.** Its own four figures were cut out, the guide lines painted out, and each figure rescaled by its body (not its antlers) to the scale table, all on one baseline. [prompts/refs/RUN.md; c9e1bc91]
  - Results: officer cap 0.75 H, child crown 0.45 H, father crown 0.80 H, Gingerbread 1.00 H.
  - The tool sets H = 900 px and the baseline at y = 1330. [tools/paste_c00.py]
  - The model's drawing is kept as `refs/C00_lineup_drawn.png`. [prompts/refs/RUN.md]
- **C01's scale bar cleaned.** `tools/clean_scale_bar.py` paints the bar out with the paper colour "so a video model is not shown a ruler to copy". It leaves Gingerbread's arm untouched (x ≥ 62, y 690–850). [tools/clean_scale_bar.py]
- No other sheet carried labels, guide lines or a scale bar. All twelve went into `refs/clean/`. [prompts/refs/RUN.md; 7337a100]
- **E03 changed the prompts.** H01 and K04 said "five broad steps". After E03 drew four, they say "broad stone steps" and give no count, "so they no longer contradict the picture". [7337a100; prompts/refs/RUN.md]
- The plan had been to mend any miss for free first, before any second paid try. [prompts/refs/README.md]

### "No more image generations"

- The author, about 06:50: "No more image generations". [design/DECISIONS.md; prompts/K05_a-place-at-the-table.md]
- The decision log: "The twelve sheets in `refs/clean/` are final. No new sheets, retakes or stills are made. Any fix to a sheet is made by hand from the existing images, free." [design/DECISIONS.md]
- The commit that records it is timed 06:38:58, earlier than the "about 06:50" in the log. The exact minute is not recorded. [5bb82198]

---

## 4. The prompts

### The auteur prompt, section by section (K04 and K05)

1. Title block: `# AUTEUR VIDEO PROMPT` and a scene title. Then a references line (@Image 1 to @Image 9) and a mode line: "Reference mode · 45 s · 9 cuts · 16:9 · 2D cel animation · no dialogue · no music". [prompts/K04_wanted.md]
2. SCENE INTENT
3. GLOBAL LOCKS: style, reference use, the character models, sizes, background continuity, and the props and their state.
4. COLOUR KEY, with the influences and the layout and timing rules.
5. VOICE DNA (immutable)
6. AUDIO DESIGN
7. OPENING LAYOUT
8. CUT-BY-CUT BREAKDOWN. Each cut has [TIME], [LAYOUT], [ACTING], [SFX] and [STATE OUT].
9. PERFORMANCE ARC
10. THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
11. ANIMATION LOCKS
12. AUDIO LOCKS
13. CONTINUITY LOCKS, as [POSITIVE] and [NEGATIVE].
14. GENERATION PRIORITY ORDER
15. FINAL STATE [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]

- Prompt lengths (measured): K04 14,964 characters; K05 13,487. [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]
- The earlier HappyWan prompt H01 was 20,508 characters, "the longest prompt the studio has sent". [prompts/H01_wanted-and-welcomed.md]

### The locks

- Gingerbread's model, quoted: "Exactly three small domed white candy buttons with red rims, in one vertical line down the front of his body." [prompts/K04_wanted.md]
- He has "plain round mitten shapes, with no fingers and no toes". There is "One white zigzag of icing across each wrist and each ankle. No other icing anywhere". [prompts/K04_wanted.md]
- ANIMATION LOCKS, quoted: "On model in every drawing: exactly three buttons, white with red rims; zigzags only at his wrists and ankles; no fingers, no toes. Timing on twos with holds; ones only for the bolt and the impacts. Mouths stay closed. No morphing between drawings, no motion blur." [prompts/K04_wanted.md]
- The officers: "Firm, calm and dutiful, never scowling, never cruel." [prompts/K04_wanted.md]
- The child: "two small rounded velvet antler buds", "one muted green knitted scarf; no uniform, no cap". [prompts/K04_wanted.md]
- Sizes: "an officer's cap reaches three-quarters of Gingerbread's height; the child's head reaches a little under half of it; a parent's head reaches four-fifths of it." [prompts/K04_wanted.md]
- AUDIO LOCKS. [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]
  - K04: "The only sharp sound is the SNAP, with silence before and after it."
  - K05: "Silence when his eyes close; the chair's scrape is the loudest sound."
- The NEGATIVE list in K04, quoted: "3D, CG, photoreal or live-action rendering · lens effects, a camera move · anyone speaking, words, music · lettering, letters or numbers anywhere · a model-sheet layout, side-by-side views, a grey sheet background, guide lines · a fourth button, solid red buttons, icing on his back, fingers, toes · a scowling or menacing officer, a weapon, a vehicle · the child in navy, in a cap or drawn as a small officer · faces on the biscuits · gifts on the cart · a lantern on the side street's lamp post · a pink or magenta wash · tears · a look out at the viewer · a character drawn twice in one layout". [prompts/K04_wanted.md]
- K05 adds to its negatives: "a glass dome on the platter in the hall", "eyelashes", "tears or sobbing", "him bitten, broken or harmed". [prompts/K05_a-place-at-the-table.md]
- Generation priority in K04, quoted: "1. The 2D cel style and Gingerbread on model in every cut 2. His step toward the gate, and his stop 3. The truth reads: the snap, the platter and the card, his three buttons 4. The cut times as written 5. Sound: no words, no music; the snap". [prompts/K04_wanted.md]
- In H01, each fault seen in the trailer or the sheets is named in the negatives ("Each of these is in the negatives"). That includes the buttons reading pink under the police light, the officers' scowl, the mother's eyelashes and the trailer's pink wash. K04 and K05 carry most of the same items. [prompts/H01_wanted-and-welcomed.md; prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]

### Nine @Image references per take, and the "Reference use" lock

- K04 (beat 1) attaches, in order: C01, C02, C03, C00, E01, E02, E03, P04, P02. [prompts/K04_wanted.md]
- K05 (beat 2) attaches, in order: C01, C02, C03, C00, E04, E03, P01, P03, P02. [prompts/K05_a-place-at-the-table.md]
- Why nine: "Nine is also the usual Seedance cap on reference images." The author confirmed at about 06:40 that CapCut takes more than three images. [prompts/K04_wanted.md]
- The "Reference use" lock, quoted: "the images are model sheets and painted plates. Take from them the designs, colours, sizes and places, and never their layout: no grey sheet backgrounds, no rows of views side by side, no guide lines." It was added at 06:38:37. [prompts/K04_wanted.md; 01a70735]
- On the rules, K04 says: "The sheets were made on Higgsfield, not in CapCut. The contest rules say the entry is made in CapCut Video Studio. They say nothing about where references come from. The author decides." [prompts/K04_wanted.md]
- Settings in both: "Seedance 2.5 · Video mode · 16:9 · 45 s · sound on. Make a 480p draft first, then 'Generate 1080p/4K final'." [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]

### Cut-by-cut timing

- **K04, beat 1, *Wanted*: 45 s, 9 cuts.** [prompts/K04_wanted.md]
  1. out of the snow cloud, 0.0–5.0 s
  2. behind the cart, 5.0–10.0 s
  3. the warm light, 10.0–13.0 s
  4. the window, 13.0–19.0 s (the SNAP at about 16.0 s)
  5. the truth, 19.0–24.0 s (the bolt at about 23.5 s)
  6. the flight, 24.0–28.0 s
  7. the gate and the gift, 28.0–34.0 s (the gift slips at about 30.0 s)
  8. he gives it back, 34.0–39.0 s
  9. he does not run, 39.0–45.0 s
- **K05, beat 2, *A Place at the Table*: 45 s, 7 cuts.** [prompts/K05_a-place-at-the-table.md]
  1. into the hall, 0.0–5.0 s
  2. the platter, 5.0–10.0 s
  3. eyes closed, 10.0–17.0 s (the chair scrapes off screen at about 16.0 s)
  4. the scrape, 17.0–22.0 s
  5. the chair, 22.0–31.0 s (he sits at about 29.0 s)
  6. a tiny smile, 31.0–37.0 s
  7. the window, 37.0–45.0 s (painted snow fills the frame at about 44.0 s, "as the film began")
- Each package carried a fallback in case CapCut capped a take at 15 s: run it as three takes, each started from the last frame of the one before. [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]
- K05's thematic line: "A plate becomes a seat. He is not rewarded with escape; he is recognised as a guest." [prompts/K05_a-place-at-the-table.md]

---

## 5. The route changes

### First: three CapCut takes, K01–K03 (05:08)

- The first commit, at 05:08:29, wrote three CapCut take packages, one per screenplay page. [ec080f94]
  - K01 "The snow and the truth": 17 s, six cuts.
  - K02 "The choice": 20 s, four cuts.
  - K03 "A place at the table": 28 s, six cuts. [prompts/K01_snow-and-truth.md; prompts/K02_the-choice.md; prompts/K03_place-at-the-table.md]
- They attached trailer stills or CapCut's own reference sheets. K03 had to say "The references are 3D: redraw them as 2D cel drawings, keeping their designs." [prompts/K01_snow-and-truth.md; prompts/K03_place-at-the-table.md]
- An optional "Step 0" asked for one 2D cel still of Gingerbread to be made in CapCut first. Whether it was made: not recorded. [design/CAPCUT_RUN.md]
- The takes were revised at 05:10:28 after "an independent check". Among the changes: "no lettered SNAP" and "nothing sharp named near him". [b310b130]
- Whether any of K01–K03 was generated: not recorded. They were replaced. [design/DECISIONS.md]

### Second: one 45 s HappyWan take, H01 (about 05:47)

- The author chose HappyWan (`happy_wan`) on Higgsfield: "one 45 s take holding two beats". The 65 s of screenplay were to be told in 45 s. [design/DECISIONS.md]
- The package was committed at 05:57:36. It has eleven cuts whose times add up to exactly 45.0 s, twelve reference sheets in order, and no dialogue or music. [32789c1a; prompts/H01_wanted-and-welcomed.md]
- Its quote: 45 credits at 480p, 90 at 720p, 180 at 1080p. [prompts/H01_wanted-and-welcomed.md]
- "HappyWan cannot combine a first frame with reference images", so the opening was described in words. [prompts/H01_wanted-and-welcomed.md]
- It carried a warning: "HappyWan footage does not meet the challenge rule 'Made in CapCut Video Studio' with 'Seedance 2.5 4K'. If this take is used, the film is not a valid entry." [prompts/H01_wanted-and-welcomed.md]
- Its take log ends: "Nothing generated." [prompts/H01_wanted-and-welcomed.md]

### Third: back to CapCut (about 06:10)

- "The author moved it to CapCut on 13 December 2026, about 06:10 UTC." [prompts/K04_wanted.md]
- At about 06:35, the decision log adds that the author generates the two beats in CapCut Video Studio themselves. [design/DECISIONS.md]

### The 26 s + 19 s split, and the author's correction to 45 s each

- At 06:11:06, H01's 45 s were split into two CapCut takes: K04 *Wanted*, 26 s and 6 cuts; K05 *A Place at the Table*, 19 s and 5 cuts. [b4cecd6e]
- The reason given: "Seedance 2.5 in CapCut cannot make the 45 s HappyWan take in one go." [b4cecd6e]
- The split itself was Claude's choice: H01 lists "Beat 1 gets 26 s and beat 2 gets 19 s" under "Choices of mine, for the author to overrule". [prompts/H01_wanted-and-welcomed.md]
- **This was a mistake, and the author corrected it.** At about 06:48 the author set each beat to 45 s: "90 s of new footage in all, with the same nine sheets per beat ... This replaces the 26 s + 19 s split." [design/DECISIONS.md]
- K04 became 9 cuts and K05 7 cuts. The commit, at 06:49:57, is titled "Make each beat 45 s, as the author set it". [28045490]
- That commit still left the old "(19 s)" and "45 s of new footage" in the notes. A second commit, at 06:50:04, is titled "Correct the take lengths in the K04 and K05 notes to 45 s each". [28045490; eed1c50d]
- The 26 s and 19 s versions are kept in history at commit caf02ebe. [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md]

---

## 6. Generation: the author, in CapCut

- The author ran CapCut Video Studio themselves; Claude generated no footage. The CapCut run sheet says: "every generation is yours, in your CapCut." [design/DECISIONS.md; design/CAPCUT_RUN.md]
- The model named in the packages is Seedance 2.5, and the making-of brief records the footage as made with "Seedance 2.5 4K in CapCut Video Studio". [prompts/K04_wanted.md; claude-youtube/making-of-one-more-christmas/design/DECISIONS.md]
- Whether 480p drafts were made, how many tries each beat took, and the exact CapCut settings used: not recorded. [checked: prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md; design/DECISIONS.md]

### Beat 1 came back as two clips (logged about 07:27)

- `One More Christmas | Clip 1` was 24.06 s and `Clip 2` was 21.04 s. Both were 1920×1080, 24 fps, AAC 32 kHz stereo: "45.1 s together, the whole beat". [prompts/K04_wanted.md; 39aa7a7c]
- The log's list for clip 1 ends with the empty window as he bolts. K04 had planned the cut after the bolt at 24.0 s. [prompts/K04_wanted.md]
- Loudness as delivered: −22.1 LUFS (clip 1) and −25.8 LUFS (clip 2), "not checked by ear". [prompts/K04_wanted.md]
- **What it got right**, from the take log. [prompts/K04_wanted.md]
  - Clip 1: "the street, behind the cart, the warm light, the bakery window (platter under its dome, picture card readable, held close at about 18 s), the truth on his face, and the empty window as he bolts".
  - Clip 2: "the flight past the officers, the gate and the hall, the gift dropped and given back, the lead officer at the gate gesturing him back".
  - "On model throughout (three buttons, zigzags, no fingers)."
- **What it got wrong**, from the take log. [prompts/K04_wanted.md]
  - "at about 6–7 s of clip 1 the officer running past is a tall, full-size reindeer, not the small chubby design";
  - "the red glow turns pink there and at about 22 s";
  - "the officer stands in front of the gate rather than behind him".
- Verdict: "usable as beat 1". [prompts/K04_wanted.md]

### Beat 2 came back as two clips (the score was moved to them about 07:45)

- The clips were `Beat 2 | Clip 1` (22.08 s) and `Clip 2` (23.07 s, cut in at 22.08 s). [tools/score_beat2.py]
- The edit uses 22.08 s of clip 1 and 23.072 s of clip 2. [tools/edit_beat2.sh]
- The hard cut at 22.08 s falls close to K05's planned cut from "the scrape" to "the chair" at 22.0 s. [tools/edit_beat2.sh; prompts/K05_a-place-at-the-table.md]
- Beat 2's resolution, frame rate, loudness, what it got right and wrong, and its verdict: not recorded. K05's take log has no result entry. [prompts/K05_a-place-at-the-table.md]

---

## 7. The edit

### The join and the colour fix (beat 1, about 07:28)

- The two clips are joined with a hard cut at 24.064 s. [design/DECISIONS.md; tools/edit_beat1.sh]
- The pink glow is pulled back to red with ffmpeg's `selectivecolor`. In the magenta range: magenta −0.25 and yellow +0.6. In the blue range: magenta −0.15. [tools/edit_beat1.sh; design/DECISIONS.md]
- The beat 2 edit has no colour correction step. [tools/edit_beat2.sh]
- The score sits "about 5 LU under the natural sound". The script's own note: "score sits at about -25 LUFS under the natural sound at -20". [design/DECISIONS.md; tools/edit_beat1.sh]
- The first mix came to about −17 LUFS, peak −1.4 dBFS. Committed at 07:31:22. [design/DECISIONS.md; 2149e1f9]

### The reviews

- **The sound check** found two things. Committed at 07:34:11. [850d06f2]
  - "loudnorm landing at -17.1 LUFS";
  - "a small spike where clip 2's sound starts hard".
- **The picture review** found "the last 1.3 s showed him walking to the gate, which reads as escape". Committed at 07:36:20. [8a4863e5]
- How many reviewers there were, whether they ran in parallel, whether the entry text was reviewed, and the review's verdict word (such as FAIL): not recorded in the files or commits. Only "the picture review" and "the sound check" are named. [design/DECISIONS.md; 850d06f2; 8a4863e5]

### The four fixes (the recut, about 07:35)

1. **The ending is held on his choice.** "The last 1.3 s, where he turned and walked to the gate, is replaced by a hold on frame 1048 (him facing us, the officer gesturing to the hall)." The script holds frame 1048 for 34 frames. [design/DECISIONS.md; tools/recut_beat1.sh]
2. **A push-in on the bakery** (frames 336–427): a 1200×675 crop scaled up to 1920×1080. The bakery and gate push-ins are there "so the bite, the gift and the gate read". [tools/recut_beat1.sh; design/DECISIONS.md]
3. **The platter insert is held 1 s longer** (24 frames, 36→60), and "the static first second of the bakery shot is dropped". [tools/recut_beat1.sh; design/DECISIONS.md]
4. **A push-in on the gate shot** (frames 679–804): a 1280×720 crop scaled up to 1920×1080. [tools/recut_beat1.sh]

- "The CapCut AI mark is laid back over each push-in": a 260×70 px patch from the top-left corner is put back at full size. [tools/recut_beat1.sh]
- The score is re-timed with the picture: "The score is rebuilt on the new clock, not cut." [design/DECISIONS.md]
- The recut beat 1: "45.1 s, 1083 frames, −16.2 LUFS, peak −1.8 dBFS, in 1080p and a 4K upscale." [design/DECISIONS.md]
- From the beat 1 log at 07:27:53 to the recut commit at 07:36:20 took 8 min 27 s (measured). [39aa7a7c; 8a4863e5]

### The loudness fix

- The fix, quoted: "A 10 ms fade-in on clip 2 removes the spike; a measured make-up gain under a limiter brings the final to -16.2 LUFS, peak -1.8 dBFS." [850d06f2]
- In the recipe: `afade=t=in:st=0:d=0.01` on clip 2, then `loudnorm=I=-16:TP=-1.5:LRA=14`. Then the result is measured again and made up to −16 LUFS under `alimiter` (limit 0.79). [tools/edit_beat1.sh]
- Beat 2 gets the same recipe: a 10 ms fade at each side of the join at 22.08 s, then a −16 LUFS target. [tools/edit_beat2.sh]
- Beat 2's measured loudness after the fix: not recorded. [checked: tools/edit_beat2.sh; 74d927c4; design/DECISIONS.md]
- The trailer's loudness, for comparison: −23.8 LUFS. The master target was −16 LUFS / −1.5 dBTP. [design/TRAILER.md]

### The 90 s film (07:46)

- Beat 2 is joined and scored, then beat 1 and beat 2 are joined into `One_More_Christmas_90s.mp4`. That is upscaled to `One_More_Christmas_90s_4K.mp4`. Committed at 07:46:43. [tools/edit_beat2.sh; 74d927c4]
- By the scripts' numbers, the parts are 45.125 s and 45.152 s. The exact length of the finished file: not recorded. [tools/recut_beat1.sh; tools/edit_beat2.sh]
- The scripts join only beat 1 and beat 2; the trailer is not part of them. Whether the trailer was put in front for the entry: not recorded. The CapCut run sheet had planned "trailer → take 4 → take 5 → black". [tools/edit_beat2.sh; design/CAPCUT_RUN.md]

---

## 8. The score

- It was written in code: "Built in numpy, seeded, deterministic" (beat 1), "Numpy only, seeded, deterministic" (beat 2). It is rendered at 48 kHz. [tools/score_beat1.py; tools/score_beat2.py]
- Every instrument is synthesised in the code; no samples or music model are named [tools/score_beat1.py; tools/score_beat2.py]:
  - a celesta with decaying partials;
  - a pizzicato with five decaying harmonics;
  - a string pad of detuned voices;
  - a bass;
  - "a short synthetic hall reverb". [tools/score_beat1.py]
- **The theme** is the "gingerbread theme on celesta, F major": F5 A5 C6 Bb5 A5 G5 A5 F5. [tools/score_beat1.py]
- **The chase** is a "D minor pizzicato ostinato, 132 bpm eighths, swelling as the officers pass". The flight comes back "faster", at 150 bpm. [tools/score_beat1.py]
- **The pad** is a string pad under both. [tools/score_beat1.py; design/DECISIONS.md]

### Beat 1 hit points

- 7.75 s: "he catches his breath: three slowing notes". [tools/score_beat1.py]
- 9.95 s: the theme enters on celesta for the warm light and the bakery. [tools/score_beat1.py]
- 16.83–24.06 s, the truth: "Thin, cold, a low pulse that quickens into the bolt". The pulse lands at 21.2, 21.9, 22.5, 23.0, 23.4, 23.7 and 23.95 s. [tools/score_beat1.py]
- 24.06–30.0 s, the flight: the ostinato "stops dead when the gift falls". [tools/score_beat1.py]
- 30.0–33.5 s, the choice: "one held high string note, nothing else". [tools/score_beat1.py]
- 33.5–38.9 s, "he gives it back: the theme again, warm, with the pad". [tools/score_beat1.py]
- 38.9–45.1 s, "he does not run: Bb to F, open and unresolved, the theme's first notes, fading". [tools/score_beat1.py]

### Beat 2 hit points

- The commit's summary of beat 2: "the open F chord carried over, the theme turned minor on the platter, silence for the chair's scrape, the theme rebuilt to full F major when he sits, and the whole theme at the window". [7ba3f826]
- The silence: the score's last thread ends at 15.0 s and the scrape is at 17.083 s, so "the chair's scrape lands in silence". [tools/score_beat2.py]
- The swell when he sits: at 30.0 s, a five-note F major chord at the loudest pad level in the cue (0.62). [tools/score_beat2.py]
- At the window, 36.955 s: "the whole theme, doubled at the octave, home to F as the snow fills the frame". [tools/score_beat2.py]

### Built on the real clock

- Beat 1 was re-timed for the recut. The truth section moved to the new insert time ("the platter insert now starts at 16.83"), so the cues are rebuilt rather than chopped. [tools/score_beat1.py; 8a4863e5; design/DECISIONS.md]
- Beat 2 was first written at 07:38:08 to K05's planned times. Its event times sit "in one table at the top, to be moved to the real cuts when the footage arrives". [7ba3f826]
- At about 07:45 the table was moved to the author's clips. Some of the changes: [74d927c4; tools/score_beat2.py]
  - scrape 16.0 → 17.083 s;
  - sits 29.0 → 30.0 s;
  - end 45.0 → 45.152 s.

---

## 9. The deadline run (13 December, UTC)

- 05:04 The competition pages are read. [design/COMPETITION.md]
- 05:08:29 First commit: the brief, the rules, and the three CapCut packages K01–K03. [ec080f94]
- 05:31:53 All twelve sheet prompts, the trailer intake and the run order. [4390f80c]
- 05:35 The author says "Yes" to the sheet run. [prompts/refs/RUN.md]
- 05:44:08 The first six sheets. [7c7bbca6]
- About 05:47 The author picks HappyWan. 05:57:36: the H01 package. [design/DECISIONS.md; 32789c1a]
- **About 06:10 The author moves the footage to CapCut.** [prompts/K04_wanted.md; design/CAPCUT_RUN.md]
- 06:11:06 The 26 s + 19 s takes. [b4cecd6e]
- 06:16 The Higgsfield connector shows a different account. 06:16:53: C00 is pasted to size and the clean copies are made. [prompts/refs/RUN.md; c9e1bc91]
- 06:22–06:27 Waves 5–6 on the second account. 06:29:10: committed. [prompts/refs/RUN.md; 7337a100]
- 06:38:37 K04 moves to nine sheets. 06:38:58: the sheets are recorded as final. 06:40:00: K05 moves to nine sheets. [01a70735; 5bb82198; caf02ebe]
- About 06:48 The author sets each beat to 45 s. 06:49:57 and 06:50:04: the prompts and notes follow. [design/DECISIONS.md; 28045490; eed1c50d]
- About 06:50 "No more image generations." [design/DECISIONS.md]
- 06:50:04 → 07:27:53 There are no commits for 37 min 49 s (measured) while the author generates in CapCut. [eed1c50d; 39aa7a7c]
- About 07:27 Beat 1 is back: two clips, 45.1 s, "usable". [prompts/K04_wanted.md; 39aa7a7c]
- 07:31:22 Beat 1's edit and score. [2149e1f9]
- 07:34:11 The loudness fix and the 10 ms fade at the join. [850d06f2]
- 07:36:20 The recut after the picture review. [8a4863e5]
- 07:38:08 The beat 2 score, on K05's planned times. [7ba3f826]
- About 07:45 The beat 2 score is moved to the author's two beat 2 clips. When the clips arrived: not recorded. [tools/score_beat2.py]
- 07:46:43 Last commit: beat 2's edit and the join of the 90 s film. That is about 12 minutes before 07:59. [74d927c4; design/COMPETITION.md]
- 07:59 The deadline. [design/COMPETITION.md]
- Whether the film was posted and submitted, and when: not recorded.

---

## 10. Deliverables and honest caveats

### What was made

- **Beat 1:** *Wanted*, 45.1 s, 1083 frames, 1080p, with a 4K upscale (`One_More_Christmas_Wanted_final.mp4`, `_final_4K.mp4`). [design/DECISIONS.md; tools/recut_beat1.sh]
- **The full film:** 90 s, 1080p, with a 4K upscale (`One_More_Christmas_90s.mp4`, `One_More_Christmas_90s_4K.mp4`). Beat 2 alone: `One_More_Christmas_Beat2_final.mp4`. [tools/edit_beat2.sh; 74d927c4]
- Where these files live: not recorded. They are not in git, and the scripts write to an output folder given when they are run. The source clips "are never committed (client footage)". [tools/edit_beat1.sh; tools/edit_beat2.sh]

### The honest caveats

- **The 4K is an upscale.** The scripts scale the 1080p film to 3840×2160 with lanczos in ffmpeg. [tools/recut_beat1.sh; tools/edit_beat2.sh]
- **The CapCut clips were 1080p:** beat 1's two clips were 1920×1080. [prompts/K04_wanted.md]
- **Drift stayed in the footage:**
  - the tall, full-size officer at about 6–7 s of beat 1's clip 1;
  - the officer standing in front of the gate rather than behind him. [prompts/K04_wanted.md]
- **The pink glow was corrected in grading, not regenerated,** and only in beat 1. [tools/edit_beat1.sh; tools/edit_beat2.sh]
- **Drift on the sheets:**
  - the officers scowl in every drawing on C02;
  - the mother on C03 has eyelashes;
  - P01's card draws the buttons pink. [prompts/refs/RUN.md]
  - Whether the scowl carried into the footage: not recorded.
- **Push-ins against the prompt.** The prompts forbid camera moves ("No camera moves"), yet the recut adds two digital push-ins in the edit. [prompts/K04_wanted.md; tools/recut_beat1.sh]
- **No cel pass.** The D-Word's cel pass on strict twos was planned in H01 (`cel_look.py --full --no-grade`). No such step appears in the three edit scripts. [prompts/H01_wanted-and-welcomed.md; tools/edit_beat1.sh; tools/recut_beat1.sh; tools/edit_beat2.sh]
- **Rules risk, stated at the time.** The sheets were made on Higgsfield, outside CapCut. The rules say nothing about where references come from: "The author decides." [prompts/K04_wanted.md]

---

## 11. Costs

- **Sheets:** 12 GPT Image 2.6 jobs at 2 credits each, 24 Higgsfield credits in all. [refs/jobs.json; prompts/refs/RUN.md]
  - 12 credits on the "ultra" account (waves 1–4).
  - 12 credits on the "plus" account (waves 5–6).
- **Balances on the ultra account:** 360.83 before wave 1 and 330.83 before wave 4. That drop includes "20 credits for a Happy Wan Video job at 05:40 UTC that did not come from this session". [prompts/refs/RUN.md]
- **Balances on the plus account:** 216.75 at 06:16, then 212.5 before wave 5 (4.25 of Nano Banana 3 at 06:18–06:19), and 187.75 after wave 6. Of the last 24.75, 12 were the six sheets. The other 12.75 were Nano Banana 3 images "not made from this session". [prompts/refs/RUN.md]
- **Free work:** uploads of trailer frames and sheets, the C00 paste, the scale-bar clean, the score and the edit. [prompts/refs/RUN.md; design/DECISIONS.md]
- **Other services:** the trailer intake used "Nothing paid". The FrameThrower study spent no credits. [design/TRAILER.md; design/REFERENCES_FRAMETHROWER.md]
- **HappyWan:** quoted at 45, 90 or 180 credits, never generated, so 0 spent. [prompts/H01_wanted-and-welcomed.md]
- **CapCut costs: not recorded.** No file or commit gives the credits, plan, drafts or finals spent in CapCut Video Studio. The rules note only "Claim your credits first: they take 1 to 2 business days." [design/COMPETITION.md; design/CAPCUT_RUN.md]

---

## 12. Other things a viewer may find useful or surprising

- **The "never pink" rule fights the trailer itself.** The trailer's police light reads hot pink on snow (#953063). The trailer has a pink wash. [design/TRAILER.md; prompts/refs/README.md]
- **The bible calls his buttons "red/pink"** and the picture card shows "three red buttons". The prompts insist on white with red rims instead: in close-ups they are white domed candy with a red-pink rim, and they only read solid red-pink under the police light. [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf; prompts/refs/README.md]
- **The trailer's officers wear a garbled "POLICE" badge.** The sheets ask for a plain shield with no letters, because "Video models copy writing into frames". [design/TRAILER.md; prompts/refs/README.md]
- **The snow cart lost its presents on purpose,** so that "only the child's red gift is red in beat 1". [prompts/H01_wanted-and-welcomed.md]
- **Careful wording around a cookie being eaten.** The bitten biscuit is always "a plain, faceless biscuit". In H01, "the words 'eat' and 'dessert' never appear". The independent check removed anything "sharp named near him". [prompts/H01_wanted-and-welcomed.md; b310b130]
- **The study references were for looking only, never attached.** None of the author's named influences is in the FrameThrower animation library. Its nearest match was *Jeremy no Ki* (1983), "a 16-minute hand-drawn watercolour Christmas tale". StillsLab's *Paperman* was looked at whole (58 frames). [design/REFERENCES_FRAMETHROWER.md; de6d6618]
- **The trailer's music:** G minor / B♭ major at about 101 BPM. It is cut mid-phrase at the last sample, with no fade. [design/TRAILER.md]
- **The two beats' joins land almost exactly where the prompts planned cuts.** Beat 1's clip 1 is 24.06 s against a planned cut at 24.0 s; beat 2's clip 1 is 22.08 s against 22.0 s. [prompts/K04_wanted.md; prompts/K05_a-place-at-the-table.md; tools/edit_beat2.sh]
- **The film grew past its bible.** The bible planned 65 s of new footage in a fifteen-shot edit map. The film has 90 s of new footage, and its two prompts plan 16 cuts (9 + 7). [design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf; design/DECISIONS.md]
- **Other spending on the same accounts.** While the sheets were being made, credits came off both Higgsfield accounts for images and a video that "did not come from this session" / were "not made from this session". Who made them: not recorded. [prompts/refs/RUN.md]
- **The production folder's paperwork is unfinished.** The README is still the blank template, and `design/SHOTS.md` is an empty table. [README.md; design/SHOTS.md]

---

## 13. Not recorded (do not narrate as fact)

- Why 2D rather than 3D, beyond the bible's "deliberate change of form" and "D-Word-inspired cel direction".
- Whether any K01–K03 take or the Step 0 still was ever generated.
- CapCut costs, plan or credits; the number of drafts or tries; whether 480p drafts were made.
- Beat 2's take log: resolution, frame rate, loudness, what it got right and wrong, verdict.
- The number of review agents, whether they ran in parallel, any entry-text review, and the picture review's verdict word.
- The 90 s film's measured length and loudness.
- Whether the trailer was included in the entry; whether the film was posted and submitted, and the post or CapCut project link.
- Where the delivered files are stored.
