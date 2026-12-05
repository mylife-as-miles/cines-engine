# Fixes, round 2: chapters C00 to C04 (owner A)

Files changed: `film/seq/C00_cold.js` to `C04_recipe.js`, `film/mk_a.js` (MKA). `tools/media/a.sh` is unchanged this round
(the media it made in round 1 still covers every still in use). Times are global seconds on the current clock (C01 starts
at 11.95, C04 ends at 216.46). Every finding below was checked on a frame or strip of my own and against its cited
source before it was fixed. Where I disagree with a finding, the reason is given.

Checks run on the finished state:

- Strips `out/fix_a/strip_C00.jpg` to `strip_C04.jpg` (every 2 s, 480 px tiles, so the phone-width read is the strip
  itself): no warnings, no placeholders, no missing media.
- An edge sweep of C01 to C04, a frame every 1.7 s at full size, flagging ink within 60 px of an edge. What is still
  flagged is listed below under "Accepted near the edges"; each item is a set piece or a frame in mid-move, and none is
  text or a picture.
- The opening test: `node tools/export.js out/fix_a/t40.mp4 --workers 2 --from 0 --to 40 --crf 22 --no-audio`, then
  `node tools/inserts.js` (53 inserts, 8 with sound) and `python3 tools/inserts.py out/fix_a/t40.mp4
  out/fix_a/t40_in.mp4 --crf 22`. I read frames of `t40_in.mp4` at 0.5, 1.3, 2.5, 2.7, 4.3, 5.5, 7.1, 8.5, 8.7, 9.6, 9.8,
  11.9, 12.3, 13.5, 16, 24, 26, 27.5, 33, 35, 36 and 38.5 s. The real clips land in their rects, the finger is up at 1.3 s,
  the title stands from 9.75 s, and the C01 clips (the council take, Stan typing, the twist) play where drawn.
- B01 and G01 (which call `MKA.clipboard`, `MKA.machine` and `MKA.deskScene`) were re-rendered to scratch after the MKA
  changes: no warnings.

## The round-2 standards, applied

- **Picture on the word, never before the voice.** Every early offset was removed (`T.x - 0.1` starts in C01 and C03).
  Each beat now starts on its word's `t0` or after it. C03: the repository tilt, the plates, the reason card, the later
  terminal, "even if", the typed request and the question all start on their words.
- **60 px clear of the edges.** Fixed this round:
  - C01: the title pages, the desk of files (its push removed, the four cards pulled in), both counter panels and posters,
    and the posters' nails (`MKA.OPEN` posters at y 140).
  - C02: the board is inset (BX 150), its zoom is held at 1.04 or less, and its rows fade into the paper where the board
    runs past the frame.
  - C03: the street counter, the cornice, the plates close-up (zoom 1.17, which also brings the hero's head back into
    frame), the doors push (1.02), the terminals, the DECISIONS card, the copy shelf and the SKILL.md panel.
  - C04: all panels end by x 1810, and figures stand at y 1012.
  - `MKA.DESK` is now 1,700 wide, so the desk runs off the right edge instead of ending 25 px from it.
- **Text.** Titles 64 px, other lines 48 px. Mono runs 34 to 40 px only where the line that matters is lit and enlarged
  (44 to 60 px): C01's fix script, C03's SKILL.md, C04's reference command, seed line, clone line and git show.
- **Something changes every 4 to 8 s.** Every hold over 4 s has a landing, a light, a tick or a camera move inside it.
  The C02 board travels and lights per group. The C04 steps tick on their words.

## C00 · cold open (0.00–11.95)

The cuts, counted back from "Two films" (11.95):

| Time (s) | Clip |
| --- | --- |
| 0.00 | D-Word finger, own sound, source 82.10–84.70 |
| 2.60 | Weight of Heaven cathedral, picture only, source 5.6 |
| 4.25 | D-Word "Jesus Christ. That's depressing.", own sound, 263.38–266.18 |
| 7.05 | Weight of Heaven fleet, picture only, source 289.2 |
| 8.55 | D-Word Stan "I don't know.", own sound, 440.05–441.25 |
| 9.75 | Title |

- **Open on the finger, its own sound, then alternate:** done, as the table shows.
- **Weight of Heaven picture only:** done. The mix lays the film's own made sound under those two cuts: the bell and
  cathedral air, and the fleet's Q14 effects (`audio/sound_map.json` "made_sound", keyed by source time 5.6 and 289.2).
  Both stay inside their windows because the clips' srcIn did not move.
- **Cuts on whole words:** verified on the source's loudness at 50 ms.
  - "Jesus Christ." runs 263.60–264.55.
  - "That's depressing." runs 265.20–266.15, and the clip ends at 266.18, before the source cut at 266.21.
  - "I don't know." runs 440.55–441.00, inside 440.05–441.25.
  - The finger clip's new in-point (82.10) sits in room tone (about −34 dB), not on a word.
- **Title holds about 2 s:** now 2.2 s (9.75–11.95). It was 2.55 s; all five cuts moved 0.35 s later with their lengths
  unchanged. The title shot is `MKA.openingRoom`, the same chair, desk and hero C01 opens on, so nothing pops at 11.95.
- **R1 C00-1 (title too short, pop at the cut):** verified, fixed as above.
- **R1 C00-2 (no captions in the cold open):** verified. `publish/` is not mine (see the shared needs). New times on this
  cut:
  - "Jesus Christ." 4.47–5.42
  - "That's depressing." 6.07–7.02
  - "I don't know." 9.05–9.50
- **R1 C00-3 (silence before Stan's line):** verified, fixed: the clip starts at 440.05, half a second of look, then the
  line.
- **R1 C00-4 (reframe the finger at 130 %):** not done. It reframes the author's own shot, which the reviewer marks as the
  author's call. The clip now opens the video and runs 2.6 s, with the finger up from 0.9 to 1.8 s.

## C01 · the hook (11.95–47.89)

- **Vary the hero's expressions:**
  - neutral in the room;
  - surprised, then proud, as the laptop wakes;
  - surprised, then worried with a shrug, as the film breaks up ("the way you do");
  - neutral, then proud as the eye and ear land;
  - happy (eyes shut) only on "handbook", the delight beat.
- **Numbers readable (R1 C01-1):** verified and fixed. The Weight of Heaven's four counters start on "first", 0.4 s apart,
  and roll in 0.5 s. All four stand settled from about 25.5 s to the cut at 26.85. At 26.0 s the frame reads 36 / 489 s /
  $102 / 267 quoted. The D-Word's three run the same way.
- **The film-maker is not drawn (R1 C01-2):** fixed. On "one film-maker" a light comes up on the author's empty black
  chair (`MK.chair`, the film-wide convention), and the hero turns and points to it.
- **Nothing struck through by the rail, no edge crowding (R1 C01-3):** fixed.
  - (a) The counters sit on a plain panel, so the rail never crosses the numbers.
  - (b) The posters, desk and laptop are in by 60 px or more. This round: posters at y 140, so the nails clear the top.
    The title pages are 860 tall under a 1.03 push. The desk of files has no push and its cards are pulled in (now
    83 px or more from the edges). Both counter panels and posters are in by 88 px or more.
  - (c) THE MIX draws the D-Word's real mix: the speech blocks, the music, and the five stings as laid
    (`out/media/a/c01_mix.json`).
- **Logline readable (R1 C01-4):** fixed. The treatment is now a title page: the title art, then "THE D-WORD: EMPLOYEE OF
  ETERNITY", then "the author's treatment", lit on "both". These are the treatment header's own words. There is no
  forty-word logline.
- **"It's finished" (R1 C01-5):** fixed. A green tick lands beside Stan's last hold on "finished", answering the Weight
  of Heaven's pause.
- **Smaller notes:**
  - The desk of files is never bare: each card lands on its word.
  - An eye and an ear land above the sheet and the headphones on "eyes" and "ears".
  - The pull-back starts on the same laptop the twist used: its first frame matches that shot's laptop, 68 px off by the
    room clamp, which I accepted.
- **F9, the fix script's line:** now the file's own `def harmonic_fill(img, mask, iters=1500):`.

## C02 · what you'll get (47.89–74.10)

- **B01 and G01 show their real times (R1 C02-1, F11):** verified, fixed. The two chapters exist now
  (`B01_blender.js`, `G01_game.js`). The board reads each sequence's own title and first word, so the rows show 14:55 and
  16:31, and they sit where those chapters play. The high finding is resolved by the chapters, not by cutting the line.
- **Stars only where a Copy-this card exists (whole-film 7b):** fixed. A chapter earns its star only if its sequence's
  code calls `MK.copyCard`. Today that gives 2 stars for the engine, 6 for The Weight of Heaven, 6 for the D-Word, 2 for
  "also made here" and 2 for "checks, limits, cost". C17 and C18 have cards; C19 and C20 do not.
- **The pull-back stops at 48 px headers (R1 C02-2, whole-film 7d):** fixed.
  - On "Each step ends" the rows fade and the five headers gather into one stack at 56 px.
  - This round, the long board also closes into one card that holds the stack, so the gather no longer ends on a board
    cut by the frame.
  - The legend question (stars meaning nothing yet) stands as built: the stars are the Copy-this card's own star. They
    land on "worth copying", the line that names them.
- **The hero's pose varies per group (R1 C02-3, whole-film 7e):** fixed.
  - The engine: point, neutral.
  - The Weight of Heaven: explain, with a nod.
  - The D-Word: finger up, smug.
  - Also made here: hand to mouth and surprised, then point and proud.
  - Checks: thinking, then a shrug and worried on "falls short".
  - Worth copying: thumbs up, happy.
  - This round the hero stands at y 1012, the studio's standard, instead of on the frame's bottom edge.
  - The suggested real stills beside each header were not added: the round-2 brief asks for the pose, and each group's
    material plays in its own chapter.
- **Tilt on "First", light on "engine" (R1 C02-4):** fixed.
- **Headers name, not quote (R1 C02-5):** fixed: "ALSO MADE HERE", "CHECKS, LIMITS, COST".
- **Edges, this round:**
  - The board is inset (x 110–1570) and its zoom is held at 1.04 or less, so its side borders stay 74 px or more in.
  - Where the board runs past the top or bottom of the frame, its rows fade into the paper over 120 px, so no row is
    sliced by the frame.
  - The board's own body running off the frame is a set piece (a list longer than the frame), like the building.

## C03 · what cines-engine is (74.10–134.76)

- **Claude's lines become `{who:'claude'}` (whole-film 3):** fixed. In the restates terminal:
  - the author's request is `>`;
  - Claude's restatement ("The brief…", "TWELVE parked…", "New folder…", "One question…") are orange bullets, lit one at a
    time as they are said;
  - the starter command is `$`.
- **The branch diagram matches its sentence (R1 C03-1):** verified and fixed. Three branches leave main, one each for
  long-distance, seven-days-of-no and firstborn (research/04). The next shot merges them into main at their real merge
  hashes, in the same layout, so the two shots read as one move. The hero is out of the diagram.
- **The starter command is not cut off (R1 C03-2):** fixed.
  - The command is typed whole and finished before the wipe: `python3 .claude/skills/cines-engine/scripts/new_production.py \`
    then `<studio> <slug> "<Title>"`.
  - "Built the same way every time" is shown: three folder cards (Long Distance, Seven Days of No, Firstborn) stamp out the
    same five rows.
  - The second terminal finishes "Karen keeps her office." before its cut.
- **F3 (the folder lists a file it does not have):** verified and fixed. Each of the three cards is a real folder. I
  checked `git cat-file` on origin/main for `claude-film/long-distance`, `claude-youtube/seven-days-of-no` and
  `claude-youtube/firstborn`: each has README.md, design/DECISIONS.md, audio/, tools/ and a .gitignore that keeps out/ out
  of git.
- **Doors beat collisions (R1 C03-3):** fixed.
  - The commit strip and its labels fade on "Inside".
  - The count sits clear of the roof (y 164, "commits" at 230, 63 px from the top).
  - The two film screens sit under the sign.
  - This round, the plates close-up is reframed (zoom 1.17, y 745), which brings the hero's head and the window back
    into frame. The doors shot's push is now 1.02, so the cornice clears 60 px.
- **Acting (R1 C03-4):** fixed. Open eyes, head to the object, one choice a shot; the hero is left out where there is
  nothing to do (the branch diagrams).
- **Frame and eye (R1 C03-5):** fixed.
  - The commit cards and the book sit 60 px or more in.
  - The book opens with its right page already written.
  - This round, the SKILL.md panel moved in (130, 110, 1420 × 860): 98 px left, 89 px top under its 1.05 push.
- **F9 (the author's correction, trimmed):** fixed with the mark: "…I mistakenly positioned Karen above him…".
- **F10 (1,803 commits is a snapshot):** kept. It is shown with its dates, "5 Nov" and "3 Dec", which makes it true as
  shown (git log --all at 14:46 on 3 December, research/04).
- **Rule question (the author's own correction, large):** kept and flagged for the author. These are their own words, it
  is not mocking, and it is the real reason in the file.

## C04 · build your own (134.76–216.46)

- **The hero does not tap Go (whole-film 2):** fixed. On "go" `MK.cursorTap` rises from the author's black chair (right)
  and taps "Go, 6 s (Recommended)". The hero thinks, then stands and nods.
- **Agents and reviewers as C18 (whole-film 14):** fixed.
  - The six agents are `MK.agent` with `MK.agentFaces`: characters, sets, engine, sound, packaging, thumbnails, with
    their own role chips. Each takes its folder on "owning".
  - The reviewers are `MK.reviewer` with `MK.REVIEWERS`, so 19:44 pays off 3:09.
  - The rule question (Claude as faces) is settled by the round-2 standard, which names these helpers.
- **Reviewers do not cheer failing scores (R1 C04-1):** verified and fixed. A dashed line at 7.5 is drawn on "judge".
  The three bars rise to 7.2, 7.0 and 7.4 and stop under it. The faces are level (firm, flat, neutral). The author's
  chair waits beyond, dim.
- **Code that matters is lit or enlarged (R1 C04-2):** fixed.
  - The final recipe is two columns at 48 px.
  - The step board during the steps is a slim progress column with no small text.
  - The lit code lines are 44 to 60 px: the reference command grows to 48 px on "exact", "Use OTM.rng(seed)" is 60 px, the
    earshot clone line is 46 px, and the git show lines are 44 px.
- **The handbook step becomes the book (whole-film 12):** fixed. Step 2 is `MK.book`. It drops on "SKILL.md", opens on
  the description with "Use it for any / video job …" lit large, and takes the three requests ("a trailer", "a YouTube
  Short", "an ad") into its pages as they are said.
- **References show their claim (R1 C04-3):** fixed.
  - "One per studio": six tabs in the six door colours.
  - "Only from finished work": claude-film.md lights with Autopilot and One Too Many's prints, ticked.
  - "Exact commands": one real line from the reference, `node tools/strip.js Q05 1`, lit and enlarged on "exact".
  - sound.md is no longer shown as a studio.
- **The small machine shows its claim (R1 C04-4):** fixed. On "small" the machine shrinks beside the dashed outline of a
  big graphics tower. On "four cores" all four light together (`MKA.machine` `coresLit`). The memory and the empty
  graphics slot light on their words. There are no numbers.
- **Collisions (R1 C04-5):** fixed.
  - The production chips sit in the card's column.
  - The hero stands right of the cables.
  - The role chips are MK.agent's own, clear of the heads.
  - The look board holds 2.3 s, centred under the icon row, covering none.
  - The headphones land on the terminal's top edge.
  - The hero stands clear of the terminal.
- **Smaller notes:**
  - `FILM.rng(42)` is replaced by Autopilot's real line, `OTM.rng(seed)`, with its rule above it.
  - The last shelf holds the five finished films, as C03's does.
- **Rule questions:**
  - § marks dropped from every row and title. This matches the author's standing rule of no citation tags on screen.
  - The handles in the clone lines are kept: they are real commands, and the author's call.
  - Google Drive is replaced by fal. Drive was for sharing and is not a paid service; fal is, at $102 for The Weight of
    Heaven. FrameThrower stays, because it charges credits.
- **Facts re-checked on the sources:** the clone addresses, the scripts' 62/53/45 lines, FILM.md's first lines, Q15's
  62.5 credits in 2.5 · 15 · 30 · 15, `git show cf8ede1a --stat`, and the three means 7.2 / 7.0 / 7.4 against 7.5.

## Whole-film findings that touch A

- **2 (the author's stand-ins):** C01's chair is lit on "one film-maker", and C04's Go is a cursor from the chair. The hero
  only watches, points and reacts in C00 to C04.
- **3 (terminal speakers):** C03 and C04 use `>` for the author's typed words only, an orange bullet for Claude, and `$`
  for shell commands.
- **7 (the chapter list):** times, stars, the 56 px header stack and the per-group poses are done. 7c (C05's card) is
  B's.
- **8 (opens on silence):** fixed by opening on the finger with its own sound. The reviewer's "use the raw takes" is
  superseded by the round-2 instruction: Weight of Heaven cuts are picture only, with the made sound in the mix.
- **12 (terminals wear thin):** C04 step 2 is the book, and step 10 is faces and bars.
- **13 (two title lock-ups):** A's lock-up is `MKA.title`. The end card is not mine (see shared needs).
- **14 (different casts):** as C18; see C04.
- **15 (chip case):** A's chips that name things are upper case (THE WEIGHT OF HEAVEN, THE D-WORD, ALSO MADE HERE). Tool
  and file names keep their own spelling (earshot, cines-engine, references/claude-film.md).

## Accepted near the edges (still flagged by the sweep)

- Figures' feet and chair legs on the floor, 45 to 59 px from the bottom.
- Room rails and skirting where a window or the desk interrupts them.
- The street ground.
- The building's walls running off the top in the plates close-up.
- The C02 board's body running past the frame (its rows fade).
- The desk running off the right edge.
- Wipe frames and frames in mid-camera-move: the poster drops, the pull-backs, and the tilt onto the street.

## Shared needs (not in my files)

- **Cold-open captions in `publish/how_we_make_films.en.srt`:**
  - "Jesus Christ." 4.47–5.42
  - "That's depressing." 6.07–7.02
  - "I don't know." 9.05–9.50
- **The made sound (`audio/sound_map.json`)** is keyed by source time and needs no change. The two Weight of Heaven cuts
  now play at 2.60–4.25 and 7.05–8.55 (their "when" window [0, 12] still covers both).
- **B01** calls `MKA.clipboard`, which now draws its rows a little differently: a disc number, a line, and a tick that
  scales with the row. It also uses `MKA.machine` (new optional `coresLit`), and `MKA.deskScene` inside the building
  window (the desk now runs 150 px further right, clipped by the window). B01 and G01 render with no warnings.
- **The end card (C21)** could take A's lock-up (`MKA.title`), scaled to end by x 640 (whole-film 13).
