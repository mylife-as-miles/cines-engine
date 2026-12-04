# Fixes, round 3: C17 to C21 (fixer c17_c21)

Files changed: `film/seq/C17_listen.js`, `C18_agents.js`, `C19_short.js`, `C20_cost.js`, `C21_end.js` and `film/mk_d.js`.
`tools/media/d.sh` needed no change. Every MKD signature other chapters call still works (MKD.studio only gained options).

**Clock.** All times below are global seconds on the current clock. Commit f0356321 added 12.8 s to C15, so the review's times
are 12.8 s earlier than these. Every time in these files is a word anchor (`W()`, `Wend()`), so the shift needed no hand edits.
I checked each new anchor against `audio/vo/words.json`. Chapter starts now: C17 1099.80, C18 1173.00, C19 1221.61,
C20 1258.55, C21 1290.44, film end 1304.38. I did not run narrate_gemini.py or film.js sync.

**Where the checks are.** Working frames are in `out/fix3/c17_c21/`, at full size and at 480 px (`*_480.png`). There is a
480 px sheet for C17 in `c17s_sheet.png`. The strips are `out/fix3/c17_c21/strip_C17.jpg` to `strip_C21.jpg` (one frame a
second), all made after the last edit. None has a warning or a placeholder. Every run also prints the page-wide "missing media"
lines for other owners' keys (`c_cuea`, `c_pa_*`, F's `f_title_hold` / `f_tapestry`) and one `ERR_FILE_NOT_FOUND`. None of
them comes from these chapters: every `out/media/...` file my five sequences and `mk_d.js` name exists.

**Clips.** `node tools/inserts.js` lists three clips in this span, all in C19 and all `audio: false`: the D-Word's finger
(`a_dw_final`) and Q08's two rounds (`b_q08a_t1`, `b_q08b_t2`). No clip with sound is here, so nothing moved out of a pause.
The posters on the dark monitors are those clips, not missing pictures.

## Coordinator's update and the whole-film review

- **Agents and reviewers are Claude: confirmed, fixed.** C18 has no kit figure left: no `c.fig` with `MK.REVIEWERS` or
  `MK.agentFaces`.
  - The six agents and the orchestrator are `MK.agent` windows.
  - The fresh reviewer and the two scoring reviewers are `MK.reviewer` windows (the new small Claude Code windows in
    `film/mk.js`).
  - The old walk-in (line 139) is now a reviewer window that slides in. The old score-card holders (line 183) are now two
    reviewer windows, each with its level.
- **The orange wipe goes only into chapter cards: fixed.**
  - C17, C18, C19 and C20 open on a wipe into their chapter card. Every other shot cuts, or slides where a slide was already
    the move.
  - C21 has no chapter card, so it now opens on a cut. The end card was already a cut.
  - Cuts that replaced wipes: C17 match, bells, prompt, Lyria, voices, limits and rule; C18 history onwards; C19 voices,
    Q08, branches and the closing can; C20 shots 2 and 3.
- **"Not shown" uses a padlock card: nothing to do here.** None of C17 to C21 has hatching or a not-shown card.
- **Every chapter card the same size: fixed.**
  - C17's card was `{ x: 1245, y: 185, scale: 0.42 }`, about 58 px. It is now `STAGE.chapterCard`'s default, as in C18,
    C19 and C20.
  - The card ends at +1.75 s, before the terminal slides in on "earshot". So the layout moved, not the card.
  - Checked at 1100.8 at full size and at 480 px.
- **MKD.studio shows the handbook on the shelf: fixed in `mk_d.js`.**
  - The shelf now stands the book (9 pages) by default, so it shows in C17, C19 and C20. C21 shows 12 pages.
  - `o.book` sets its pages; `o.book: false` or `o.shelf: false` leaves it off.
  - C18 does not use the studio.
- **C20: the hero does not stand in front of the author's chair: fixed.**
  - In the studio shot, the chair is at x 1766 (s 0.62) and you are at x 1584, clear of it.
  - In the wall shot you stand between the bills (x 880); the chair is not in that shot.
  - In the keep shot the chair is on the shelf, above you.

## C17 How Claude listens and makes sound

### C17-1 (medium): the rank shot lasted 1.5 s (now 1110.42 to 1111.92): confirmed, fixed
- **Fix:** rank and find are now one split frame from "It ranks" (1110.42) to "Bells" (1115.02).
  - The rank card enters centred.
  - On "finds" it moves to the left half and the find card slides in on the right.
  - Both stay up to the cut, so the rank is readable for 4.6 s.
- **Layout:**
  - Cards are 820 px wide. Titles: "rank · four takes of a line" and "find · the best window".
  - Quotes and names are 52 to 56 px. The window chip is 56 px.
  - After the push the cards sit about 100 px inside both edges.
- **Hero:** none in this shot, which also breaks the run of "card left, you right" (finding 5).
- **Checked:** 1111.0, 1112.1 (the move) and 1114.6, at full size and at 480 px.

### C17-2 (medium, honesty): music drawn into a take that passed (now 1128.34 to 1132.28): confirmed, fixed
- **What changed:** the car door's real waveform is no longer in this shot.
- **Prompt card:** the prompt's real last words stay on top, "… close perspective, no music". "No music" lights on its word,
  and the "no" is struck on "hear the no".
- **Ghost take:** under the prompt, a dashed outline labelled "what can come back" draws a hand-made wave.
  - It shows a thunk first.
  - On "It doesn't hear the no", orange music bars grow under it and a note slides in.
  - It is plainly a sketch of what can happen, not the take that passed.
- **Not done:** I did not swap a new phrase ("dry, a single thunk") into the prompt. The card is the real prompt, and the
  voice does not say a replacement.
- **Checked:** 1129.0, 1130.2 and 1131.9, and at 480 px.

### C17-3 (low): the "+3" lit before "measures it and shifts it": confirmed, fixed
- **Fix:** the table now fills in step with the voice.
  - The table ("five Lyria beds") shows its column heads (bed, key, shift) and grey bed names from the cut.
  - Each key appears on "measures" (1143.16).
  - The shift column and T2's highlight come in on "shifts" (1143.98).
- **Hold:** the next shot (the voices) now starts on "Gemini" (1145.91) instead of "Voices", so the finished table holds
  for about 2 s. It no longer cuts 0.9 s after "shifts".
- **Checked:** 1142.2, 1143.6 and 1145.6.

### C17-4 (low): the Copy card arrived early and repeated the line: confirmed, fixed
- **Fix:** the card now says an action the voice does not say: "Measure with earshot. Decide by ear."
- **Timing:** it arrives on "The author's ears" (1170.38) and holds to the chapter's end (about 2.6 s).
- **Why not on "decide":** starting on `T.decideEnd` would leave it 1.2 s, too short to read.
- **Checked:** 1171.2 and 1172.6, and at 480 px.

### C17-5 (low): the same device for ten shots: confirmed, fixed
Three reactions now carry meaning, and two shots lose the hero:
- **Lyria:** a keen look up and a thumbs up on "eight cents a cue".
- **The three voices:** a pair of headphones drops onto your head as the first voice plays. It uses the figure's head anchor
  from `c.fig`.
- **The loudness meters:** hands over your ears and a wince on "louder for YouTube", then a smile on "quieter for film". The
  meters moved left (x 450 and 1170, r 310) to make room.
- **Shots without you:** the rank-and-find split and the key shot.

Not done: the wince at "doorbell". The bells shot uses the full width for six cards.

## C18 Skills, agents and reviews

### C18-1 (high): agents and reviewers drawn as people: confirmed, fixed
Every agent and reviewer is now a Claude Code window, as the coordinator and BUILD.md now ask. No kit faces are left.
- **The team (1178.14):** six `MK.agent` windows (characters, sets, engine, sound, packaging, thumbnails).
  - They pop on "team" and type their work.
  - Each has its role chip at 48 px. A folder and its filename (48 px) arrive on "owning its own files".
  - The orchestrator window docks above them.
  - On "messages" its rows light and envelopes fly to the team. On "snapshots" two commit rows light.
  - On "reviews" two reviewer windows pop out of it.
  - This shot now starts on "team" (it started 1 s earlier on "Big jobs", on an empty frame), and the first window pops
    with the cut.
- **The fresh reviewer (1186.94):** a new reviewer window slides in, blank, beside the team's three small working windows.
  A "?" pops inside it on "never seen". You point it out.

### C18-2 (medium): "the lower score counts" did not show with the sound off: confirmed, fixed
- **Fix:** the beat now shows without sound.
  - Two reviewer windows side by side at s 2.0, each with a level track.
  - The pass mark shows on both on "The".
  - A red ring goes round the lower on "lower".
  - On "counts" the higher window dims and the lower level is carried down into the bar, which has its green dashed pass line.
- **Levels have no numbers:** no recorded pair of two reviewers' scores for one work exists in the repo.
  - Seven Days of No's review has one reviewer a round (7.2, 7.0, 7.4).
  - Long Distance is unscored. The Weight of Heaven's critics use other scales.
  - So I did not invent numbers.
- **`hold_card`:** superseded, because reviewers are not figures.
- **Checked:** 1196.2 to 1197.9.

### C18-3 (medium): the work under a cloth read as a placeholder: confirmed, superseded
- The cloth is gone. The fresh-reviewer beat is now the blank reviewer window with its "?" (see C18-1).

### C18-4 (low): the Copy card arrived early; STOP covered round 4: confirmed, fixed
- **Copy card:** it now starts on "tell the author" (1219.01).
- **STOP sign:** it sits at x 1010, y 170, clear of the points and the red box.
- **Checked:** 1218.4 and 1219.8.

### C18-5 (low): agent chips at 44 px: confirmed, fixed
- Every role chip in C18 is now 48 px: the agents', the reviewers', "the team" and "reviewers".

### Also in C18
- **Team note:** the old note on the team table is gone. The voice does not mention it, and the space went to the
  orchestrator and reviewers.
- **Footsteps:** the walk-in's footsteps are gone. New cues: a pop for the reviewers, a whoosh for the fresh reviewer, a
  click on "lower" and a whoosh on "tell".

## C19 Where it falls short

### C19-1 (medium): REFUSED floated in space; the tag hung from nothing: confirmed, fixed
- **The stamp:** the dimmed author's chair stands right of the monitors (x 1250, s 0.74). REFUSED lands on its back on the
  second "refused" (1241.19), as the NO does at 1231.
- **Why not `MK.chair`'s `o.stamp`:** its box is a fixed 240 px wide, and REFUSED overflows it. So I added
  `MKD.chairStamp(g, chair, text, k)` in `mk_d.js`, which sizes the stamp to its word.
- **The tag:** it hangs by its string from a hook under the round-1 monitor and swings in on "$10". It reads "≈ $10.67" over
  "two rounds".
- **Checked:** 1240.3 and 1241.8.

### C19-2 (medium): the branches' drift could not be seen; "OREN" alone: confirmed, fixed
- **Fix:** each branch now ends in its own book.
  - Each book sits at the end of its branch line, with its thickness set from its line count.
  - The difference from main is exaggerated 20 times, and the order is true: Oren's 4,898 thickest, the Dawn Hunt branch's
    4,065 thinnest.
- **Names:** the chips read "main", "the AI films", "MY NAME IS OREN" and "THE PRIZE THAT BECAME A PRISON" (48 px;
  the two film titles in capitals). Each has
  its "lines" figure at 48 px.
- **Checked:** 1250.8.

### C19-3 (low): the closing can close-up cut the thumbnail; the laptop competed; it dissolved in: confirmed, fixed
- **Fix:** the shot now comes in by a cut, the laptop is out of shot and the whole shelf is inside the frame.
  - The camera is at zoom 2.1, centred x 470, y 257, the laptop off (`MKD.studio({ book: 9, laptop: false })`).
  - After the push the first poster is about 150 px from the left edge and the title chip about 200 px from the right.
- **Checked:** 1256.1 and 1258.5.

### C19-4 (low): upper-case card headers: confirmed, fixed
- The headers are now "words read back (Whisper)" and "speaker match, median".

## C20 Cost, and what we'd keep

### C20-1 (medium): The Weight of Heaven's bill flashed past and was pinned unreadably: confirmed, fixed
- **First shot:** the bill prints line by line on the voice. Its last line, "six days · on hold", is up by 1265.3.
- **Second shot (cut on "The D-Word", 1266.22):**
  - The bill is pinned at full size on the left, with a red pin.
  - The D-Word's bill prints beside it, line by line.
  - Both stay up to 1275.29, so the first bill is readable for 9 s and the two can be compared.
- **Checked:** 1265.6 to 1274.9.

### C20-2 (medium): you covered the chair; the laptop was dead; no cable: confirmed, fixed
- **Placing:** the chair is at x 1766 and you are at x 1584, as the review asked; they do not overlap.
- **The laptop:** it shows Claude's ledger.
  - "● costs: The Weight of Heaven" heads it.
  - Each line appears as it prints, the newest lit gold.
- **The cable:** it runs from the printer on the wall to the laptop. In the wall shot it leaves the printer and runs off the
  frame's bottom, clear of you.
- **Checked:** 1259.5, 1261.2 and 1262.6.

### C20-3 (low): the hero hardly acts: confirmed, fixed
- Brows up and a round mouth at "$102".
- Wry at "on hold".
- Relief (a smile) at "free credits", and a laugh (hand to mouth) at the eight cents.
- A look back at the first bill.
- In the keep shot, you turn to each thing as it lands and nod, smiling at the book.

### C20-4 (low): the GO card simply appeared: confirmed, fixed
- The GO card lands grey on "nothing" (1276.79).
- The author's cursor (`MK.cursorTap`) taps it on "go." (1278.07) and it turns green.
- **Checked:** 1277.6 and 1278.3.

### Not done in C20
- **Splitting the keep shot at its natural turn:** something changes in it every 3 s or less, and a push would crop the GO
  card.
- **Stamping the bill's total on the chair:** optional; skipped.

## C21 End card

### C21-1 (medium): the end card's text under the phone floor: confirmed, fixed
- **The title:** it is now three lines, HOW WE MAKE / FILMS / WITH CLAUDE, at about 68 px. It uses `MKD.titleLines`, a new
  helper that sets the lock-up's type.
- **Lines under it:** the "cines-engine" chip is its own chip at 48 px, and "a film by Osita Miles" is at 52 px.
- **Placing:** the whole lock-up and the small studio (chair, book and you) stay in the left third, x 69 to about 633, with
  the slow push.
- **The right two-thirds:** quiet for YouTube's end-screen elements to the film's end (about 9 s).
- **Checked:** 1295.3 to 1304.3, and at 480 px.

### C21-2 (medium): the dissolve showed two of everything: confirmed, fixed
- A straight cut now goes to the end card on the end of "watching" (+0.25 s).
- The whole-film review's note to keep a fade conflicts with the brief's "no long dissolves". I followed the brief and this
  review.

### C21-3 (low): a blank "screenplay": confirmed, fixed
- The card on the seat is lettered SCREENPLAY at 50 px at the chair's full size, with two lines under it.
- At the end card's small scale it is a prop label of about 31 px. The readable version is the one in the studio shot.

### C21-4 (low): the headphones were missing from the chair: confirmed, fixed
- They hang on the back's right post in both shots. The screenplay takes the seat, where chapter 20 had the headphones.

### C21-5 (low): the laptop was empty on "Claude keeps the handbook": confirmed, fixed
- On "Claude keeps", Claude Code prints "● handbook" and "12 pages" (gold) at 54 px.
- On "handbook" the book on the shelf (12 pages) gets its star, with a ding.

### Also in C21
- C21 opens on a cut (see the wipe rule above).
- You wave on "Thanks for watching". At the end card you wave twice, glance right at the end screen and nod.

## Changes to `film/mk_d.js`
- **`MKD.studio`:** new options, all off unless asked; nothing an existing call passes changes.
  - The book stands on the shelf by default (9 pages); `o.book` sets the pages, and `o.book: false` or `o.shelf: false`
    leaves it off.
  - `o.laptop: false` leaves out the laptop.
  - `o.deskW` sets the desk width; `o.laptopX` sets the laptop's x.
- **`MKD.titleLines(g, x, y, s)`:** new. The title in three lines in the lock-up's type; returns the last baseline.
- **`MKD.chairStamp(g, chair, text, k, o)`:** new. A stamp on the chair's back, sized to its word.

## Asks for shared files (not edited)
- **`film/mk.js`, `MK.chair` `o.stamp`:** let the box take its width from the text (or take `o.stamp.w`). A fixed 240 px
  box overflows for REFUSED. `MKD.chairStamp` works around it for now.
- **`film/mk.js`, `MK.titleLockup`:** an optional three-line mode, so the end card could use the lock-up itself instead of
  `MKD.titleLines`.
- **`film/mk.js`, `MK.reviewer` / `MK.agent`:** `o.bar` means the title-bar colour in `MK.agent` but the pass mark in
  `MK.reviewer`'s score. One of them could be renamed (for example `o.pass`) to avoid surprises.
- **`film/mk.js`, `MK.copyCard`:** its "COPY THIS" header is about 36 px, under the 48 px floor for non-title lines. The
  takeaway line itself is 48 px. This is for the owner of `mk.js` to decide; it affects every chapter.
- **Media:** `f_title_hold` and `f_tapestry` (G01/F) and the `c_cuea` / `c_pa_*` keys show as missing media on every page
  load. They are not mine.
