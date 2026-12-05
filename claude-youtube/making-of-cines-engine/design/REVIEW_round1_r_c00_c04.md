# Review, round 1: chapters C00 to C04 (reviewer r_c00_c04)

"How We Make Films with Claude", reviewed fresh on 3 December 2026 (23:20 to 23:45 UTC) from the working tree at commit
`df0702f5`: `film/seq/C00_cold.js` (22:49), `C01_hook.js` (23:11), `C02_overview.js` (23:13), `C03_engine.js` (23:11),
`C04_recipe.js` (23:11), `film/mk_a.js` (23:11), `audio/vo/words.json` (23:12). None of them changed while I looked.

**Verdict: none of the five chapters passes yet** (bar: mean 7.5 or more, nothing under 6). The words are tightly
anchored and most of the material shown is real and checked; what holds the chapters back is the hero's one expression,
collisions and frame-edge crowding, several beats that are over before they can be read, code text that is small on a
phone, and two faults of content: the branch diagram that contradicts its own sentence (C03) and two promised chapters
that the film does not yet contain (C02).

## Scores

Rubric: 1 beat clarity with the sound off · 2 sync to the words · 3 the picture adds · 4 characters and acting ·
5 staging · 6 motion · 7 phone text · 8 pacing · 9 tone · 10 polish.

| Chapter | Span (s) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mean | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C00 cold open | 0.00–11.95 | 7 | 7 | 8 | 7 | 7 | 7 | 9 | 7 | 8 | 7 | **7.4** | fail by 0.1 |
| C01 the hook | 11.95–47.89 | 7 | 8 | 8 | 6 | 6 | 7 | 7 | 7 | 8 | 6 | **7.0** | fail |
| C02 what you'll get | 47.89–74.10 | 7 | 8 | 6 | 6 | 6 | 6 | 7 | 6 | 8 | 5 | **6.5** | fail (one score under 6) |
| C03 what cines-engine is | 74.10–134.76 | 7 | 7 | 8 | 6 | 6 | 8 | 7 | 7 | 8 | 6 | **7.0** | fail |
| C04 build your own | 134.76–216.46 | 7 | 8 | 8 | 6 | 6 | 7 | 6 | 7 | 8 | 6 | **6.9** | fail |

C00's acting score is for the clips' own performances (no kit character appears); its sound was not heard (see the end).

## One fault that runs through C01 to C04: the hero has one face

The hero wears `expr: 'happy'` in almost every shot, and the kit draws that as a laugh with the eyes shut. So:

- every `look` and `blinks` value in these sequences is invisible: the "eyelines" rule cannot be met with closed eyes;
- the hero "watches" the film at 35.5–37.5 s with the eyes shut, and laughs while thinking (92.5, 185.6 s) and while
  pointing at a decisions file (97.5 s), a quote (188.8 s) and a small machine (204.5 s);
- the head faces the lens while the arm points sideways, so the hero never looks at the thing shown.

Open-eyed frames in three and a half minutes: 38.4 (neutral, the only real look at the laptop), 43.9 (proud) and the
shut-eyed "thinking" at 210.0. The figure does breathe and sway (measured: the hero's pixels change between 53.0, 53.5
and 54.0 s), so this is a fault of acting, not of a frozen frame. Fix it once, in all four sequences: default to an
open-eyed `neutral`/small smile with the head turned to the object, and keep `happy` for the three or four beats of
delight (the Copy-this cards, "eyes, ears and a handbook", the stars at 72.2). It is counted below as one fix, under C03.

## C00 · cold open (0.00–11.95) · mean 7.4

Five straight cuts of the two films and the title. In and out points checked on the source films: the finger is up from
about 83.2 to 84.2 s inside the 82.70–84.55 clip; "Jesus Christ." (263.60–264.70) and "That's depressing."
(265.20–266.15) sit whole inside 263.33–266.18; "I don't know." (440.55–440.97) sits whole inside 439.35–441.15.

1. **C00 · 10.35 s · medium.** The title is fully drawn from about 10.55 s and starts to lift at 11.95: 1.4 s to read
   six words, on an empty wall. Then, on the cut at 11.95, the hero, the desk and the laptop appear in that same room in
   a single frame. A viewer who was still on Stan's face misses the title, and the pop reads as a glitch.
   *Fix:* give the title 2.2 s (take the time from fix 3), keep it up through "Two films" until the first poster covers
   it, and draw the hero and the desk in C00's title shot exactly where C01's first shot has them.
2. **C00 · 5.70 s · medium.** The last two clips carry their point only in the sound: with the sound off they are two
   people standing in a kitchen and a face. `publish/how_we_make_films.en.srt` starts at 11.95 s, so the cold open has
   no captions at all. *Fix:* add the clips' three lines to the captions: "Jesus Christ." 5.97–7.07, "That's
   depressing." 7.57–8.52, "I don't know." 9.75–10.17 (clip start plus source offset; recompute if the cuts move).
3. **C00 · 8.55 s · low.** The last clip holds 1.2 s of silence on Stan before its three words. Among cuts of 1.9 s it
   plays as a stall, and without the question the line answers nothing. *Fix:* start it at about 440.05 (half a second
   of look, then the line) and give the 0.7 s saved to the title.
4. **C00 · 1.95 s · low.** The finger is a small thing in a wide two-shot and is up for one second; on a phone it is
   easy to miss, and it is the open's one purely visual joke. *Fix (the author's choice, since it reframes their
   shot):* lay the clip in at about 130 % centred on Stan's raised hand, or hold the clip 0.3 s longer.

## C01 · the hook (11.95–47.89) · mean 7.0

1. **C01 · 25.5 s · medium.** The Weight of Heaven's four counters start late and roll for 0.9 s each: "$102 on fal"
   settles at 25.9 s and "267 Higgsfield credits" at 26.4 s, 0.4 s before the cut at 26.85. At 25.6 s the frame reads
   "$97" and a grey "58". The hook's hard numbers go by unread. (The D-Word's three at 30.6–32.7 s hold 1.6 s and are
   fine.) *Fix:* start the first counter at "The first" (23.3 s), 0.4 s apart, roll 0.5 s, so all four stand for 1.5 s;
   or keep the column on screen beside the council take.
2. **C01 · 13.3 s · medium (a rule question).** On "one film-maker" the hero steps forward and points, between "two
   films" (the posters) and "and Claude" (the laptop). The picture's grammar makes the hero the film-maker, and the next
   line names Osita Miles: the author is, in effect, drawn. The script's own device for the author, an empty director's
   chair, appears nowhere in C00–C04. *Fix:* put the empty chair (or the "Written by Osita Miles" page) on that word and
   keep the hero as the onlooker who turns to it. In the same shot the arm points flat at mid-wall, below the posters
   the hero is supposed to be looking up at.
3. **C01 · 33.5 s · medium.** Staging slips a viewer sees. (a) 31.8–34.3 s: the wall's rail runs straight through
   "running time", like a strike-through (plain at 480 px too). (b) 12.0–16.2 s: the frame is jammed to both edges: the
   Weight of Heaven poster is about 25 px from the left edge, the desk is cut by the right edge and the "Claude Code"
   chip is 40 px from it; the hero's head touches the corner of the D-Word's nameplate. (c) 21.7–23.3 s: THE MIX card's
   "stings" lane is empty, and the lanes are drawn from a seeded random, not from the real mix. *Fix:* (a) lift the
   counters (y0 200, gap 190) or lay a plain panel behind them; (b) bring the posters and the desk 60 px in and drop
   the hero's head clear of the plate; (c) draw the lanes from the D-Word mix's own cue times, or guarantee three sting
   blocks.
4. **C01 · 17.0 s · medium.** The D-Word treatment's logline, forty words at 46 px, is on screen for 1.5 s (settled for
   1.0 s) while the voice says five words. Nobody can read it, and it pulls the eye off the highlighted "Osita Miles".
   *Fix:* show the treatment as a title page that matches the screenplay's: "THE D-WORD · Employee of Eternity ·
   treatment by Osita Miles", the name highlighted on "both".
5. **C01 · 34.33 s · medium.** "It's finished" is a 1.2 s shot of Stan typing. The Weight of Heaven got a pause sign on
   "on hold"; the D-Word gets nothing, so with the sound off the contrast the hook is built on (paused / done) is half
   there. *Fix:* on "finished" land the kit's green tick over the frame, where the pause sign sat, or hold the film's
   own end-credit frame under it.

Smaller, not counted: the desk is bare wood for half a second at 18.5–19.0 s ("Claude wrote the"); at 40.7–44.4 s the
top 40 % of the frame is empty wall, the sheet and the headphones say "eyes" and "ears" only to someone who already
knows (an eye and an ear above them would also fill the wall), and the book is named "cines-engine" twice (its cover and
a chip); the laptop is a metre wide at 35.5–40.7 s and an ordinary laptop on the same desk one cut later.

## C02 · what you'll get (47.89–74.10) · mean 6.5

1. **C02 · 59.99 s · high.** The voice promises "two more kinds of film: a documentary built in Blender, and a game
   trailer", and the board lights two rows with an empty time column (every other row has its time). The film does not
   contain those chapters: `audio/vo/script.json` and `words.json` run C01 to C21 with nothing between C16 (14:08) and
   C17 (14:55), there is no such sequence in `film/seq/`, and the mix report skips "C22, C23". As rendered, the video
   promises two chapters it never plays, and the blank rows look unfinished. *Fix:* do not ship line C02_03b or this
   group until both chapters are in the timeline. When they are: check the rows show their times, that the group sits
   where the chapters really play (the scripts are numbered C22 and C23, after the end card's number, while the board
   lists them before "the sound"), and re-read every later time, which will all move. If they slip, cut the line and
   let the board drop a group whose chapters have no start.
2. **C02 · 70.9 s · medium.** On "Each step ends with one thing worth copying" the board pulls back to rows about
   24 px high (6 px on a phone): the one moment a viewer would pause to read the contents is the moment they cannot.
   The board's top is cut by the frame, its bottom edge is a few pixels from the frame's, it sits left of centre with dead
   space either side, and the stars mean nothing yet (the orange card they belong to first appears at 129.7 s).
   *Fix:* lay the full list in two columns that fill the frame at 40 px or more, and bring in the real orange COPY THIS
   card as the legend the stars fly out of.
3. **C02 · 53.0 s · medium.** Twenty-six seconds of one device: a text list, a slow drift, the hero holding a point
   with the same shut-eyed laugh. The picture names the chapters and shows nothing of them. *Fix:* as each group lights,
   slide one real still beside its header (the cathedral, the D-Word title art, a waveform, a review's score line: own
   material only), and give the hero a different beat per group (reads the board with open eyes, counts on fingers,
   winces on "falls short").
4. **C02 · 48.67 s · low.** "The engine" is said at 48.67 s; its rows light at 49.59 s, because the chapter card holds
   the top of the board for 1.7 s. *Fix:* start the tilt on "First" and light the group on "engine".
5. **C02 · 65.57 s · low.** Two group headers print the narration's own words as it says them: "TWO MORE KINDS OF
   FILM" and "SOUND, REVIEWS, WHERE IT FALLS SHORT". *Fix:* name them instead ("ALSO MADE HERE"; "HOW IT'S CHECKED").

Checked and right: the eighteen times on the board equal the chapters' first words in `words.json` (1:14 … 17:34).

## C03 · what cines-engine is (74.10–134.76) · mean 7.0

1. **C03 · 102.5 s · high.** The voice: "Each production also lives on its own branch." The picture: one orange branch,
   `ccr-0244e8fe-7z8rbw`, carrying three productions (the-weight-of-heaven, twelve, d-word). That is what happened
   (research/04), and it is the opposite of the sentence; anyone who reads the diagram catches the film contradicting
   itself. The branch's name is noise to a viewer. And the hero stands on the diagram: main's line runs into the head
   and hides its last commit, the legs are cut at the thigh by the frame. *Fix:* draw the rule with films it is true of:
   three branches leaving main, one each for Long Distance, Seven Days of No and Firstborn, which the next shot (104.6 s)
   then merges, in the same colours and layout so the two shots read as one move. If the film wants to own up to the
   three-on-one branch, that belongs in "Where it falls short". Take the hero out of the shot, or stand them clear.
2. **C03 · 94.45 s · medium.** The starter command is still being typed when the wipe takes the shot: at 94.45 s it
   reads `new_production.py \ <stu`, so its arguments are never seen. On the other half of the frame five folder rows
   arrive at the same time, in 3.6 s. And "built the same way every time" is not shown: there is one folder. *Fix:* show
   the sameness (three folder cards, d-word, the-weight-of-heaven, firstborn, stamping out the same five rows), and
   type only the short form `new_production.py ai-film d-word "The D-Word"`, complete by 93.6 s. (The second terminal,
   at 99.5–101.6 s, finishes "Karen keeps her office." about a tenth of a second before its cut: start it 0.4 s sooner.)
3. **C03 · 86.3 s · medium.** The doors beat collides with what came before. From 86.3 to 90.8 s the two film screens
   cover the roof sign and leave "ine" sticking out beside them; the commit strip, its count and "5 Nov" stay on, now
   irrelevant and half covered. From 80.5 to 85.1 s the strip is sliced by the right edge of the frame as the camera
   pushes to the doors. From 78 to 80.5 s the word "commits" sits on the end of the roof. *Fix:* fade the strip and its
   labels out on "Inside" (80.5 s); move the count clear of the roof; place the two screens under the sign, or raise
   the sign above them.
4. **C03 · 97.5 s · medium.** Acting, for the whole run from C01 to C04: see "the hero has one face" above. In this
   chapter: laughing with a hand on the chin at 92.5 s, pointing at the lit decision at 97.5 s with the face to the
   lens, standing idle in the branch diagram at 102–104 s. *Fix:* open eyes, head to the object, one acting choice a
   shot; leave the hero out where they have nothing to do.
5. **C03 · 113.9 s · medium.** Two shots that outrun the frame or the eye. At 108.5–114.2 s the commit cards start
   39 px from the left edge and the book's pages end 20 px from the right (the rule is 60). At 114.2–116.5 s the open
   book shows nine lines of file names for 2.3 s, the last arriving 0.2 s before the cut. *Fix:* scale the diagram to
   about 92 % and centre it; open the book with the right page already written, or carry the spread under the next
   line and inset the description editor over it.

Checked and right: 1,803 commits, 5 Nov to 3 Dec (research/04); the three merge and three skill hashes (`git log`); SKILL.md's 73 lines (on main; 71 on this branch); the "Stan is
the boss" entry, both quotes and "Stan, Level 9-B Manager" word for word from `ai-film/d-word/design/DECISIONS.md`;
SKILL.md's description; the brief of 1 December; the accent question and its answer "Mixed".

## C04 · build your own (134.76–216.46) · mean 6.9

1. **C04 · 190.8 s · medium (with a rule question).** Three reviewers under "the bar: 7.5" score 7.2, 7.0 and 7.4, the
   real scores, all three short of the bar, and all three pump their fists. The bar is a line of text, not a bar, so
   the shot does not show the point of the sentence: the work is stopped before the author sees it. *Fix:* draw the bar
   as a line at 7.5 with the three scores rising and stopping under it, the reviewers level-faced, and a closed door (or
   the empty chair) beyond it. The rule question: these reviewers, and the six agents at 193.5–198.3 s, are Claude. The
   team note allows kit faces for them; the author's rule as given to me is that Claude is never a face. Ask the author,
   or make them six small laptops with the same role chips, which is also closer to the truth.
2. **C04 · 213.0 s · medium.** Phone text. The finished recipe, the frame people will screenshot, has twelve rows at
   about 30 px (7 px at 480 wide). The code windows run at 34–38 px with their lit lines the same size as the rest:
   SKILL.md at 144.3–148.8 s (three lines lit at once), the clone lines at 177.3–180.3 s, the `git show` at
   198.3–203.8 s. C03's description shot (119.5 s) does it properly: the lit line grows. *Fix:* let the clipboard take
   the full height of the last shot with rows of 44 px or more (shelf smaller, top right); enlarge every lit code line
   to 48 px.
3. **C04 · 152.0 s · medium.** "One reference per studio, only from finished work, with exact commands": the picture is
   two tables of contents (sections 4, 6, 7 of claude-film.md; 1, 4, 8 of sound.md). It shows none of the three claims,
   sound is not a studio, and no command appears on "exact commands". *Fix:* six file tabs in the six door colours
   (claude-film.md … claude-blender.md) on "one per studio"; then one real command line from a reference, lit and
   large, on "exact commands".
4. **C04 · 204.5 s · medium.** "Claude's machine is small" is drawn as the largest object in the chapter, 850 px wide,
   with nothing to compare it to; two of the four cores glow orange in turn, which reads as two cores. With the sound
   off the shot says "a computer". *Fix:* put it beside the outline of a big graphics tower for scale, or shrink it on
   "small"; light all four cores together on "four cores".
5. **C04 · 144.0 s · medium.** Collisions. 142.0–144.3 s: the chip "claude-youtube/firstborn/" ends 15 px from the
   right edge. 181.0–185.3 s: the ElevenLabs cable runs down behind the hero's head and back. 195.2–198.3 s: the
   "Sound" chip sits on the agent's head wrap. 167.2–168.6 s: the Autopilot look board flashes for about a second, too
   short to take in, half covering the speaker icon. 178.5–180.3 s: the headphones fade in through the terminal and
   settle in mid-air in front of the skirting. 177.3–180.3 s: the hero's head touches the terminal's lower edge.
   *Fix:* pull the chips into the card's column; stand the hero right of the cable; raise the role chips 30 px; give
   the look board two seconds, centred, over a dimmed row, or drop it; land the headphones on the terminal's top edge.

Smaller, not counted: the chip `FILM.rng(42)` (173–177 s) is an invented call: Autopilot's file, shown seconds
before, says `OTM.rng(seed)`, and this engine's takes a name; show a real one. The last shot's shelf holds three
thumbnails where C03's (129.7 s) held five.

Checked and right: the four clone addresses (sound.md §1); the scripts' 62, 53 and 45 lines; FILM.md's first lines; `contact_sheet.py`'s output line is the script's own print
format; Q15's quote, 62.5 credits in four steps of 2.5, 15, 30 and 15; `git show cf8ede1a --stat`, line for line; the
three review means (7.2, 7.0, 7.4 against 7.5, `REVIEW_preview2.md` on origin/main).

## Rule questions for the author (beyond the fixes above)

- **Citation-style captions.** The clipboard's rows "sound.md §1" and "claude-youtube.md §3" and the terminal title
  "references/sound.md §1: tool setup" (177.3 s) are section citations, and the script's own rule is "no source
  credits, citation tags or file names as captions". The recipe's design is "show the real file to copy", so file
  names are the content here; the "§" marks are the part that reads as a citation. Suggest dropping the "§n".
- **Handles on screen.** The clone lines at 177.3–180.3 s show four GitHub account names. They are real commands, not
  credits, but they do name other people's work on screen: the author's call.
- **The author's own correction, large.** 98.3–101.6 s puts "I mistakenly positioned Karen above him." on screen as the
  example of a reason. It is the author's own words and it is not mocking; they may still prefer an example that does
  not turn on their slip.
- "Connect the paid services" plugs in Google Drive and FrameThrower beside Higgsfield, Gemini and ElevenLabs
  (180.3 s): check that all five are paid.

## What I looked at, and what I did not

Looked at: the five existing contact sheets (`out/strip_C00.jpg` to `strip_C04.jpg`, one frame a second, cut into
tiles); 187 frames rendered full size across 0–216.5 s and read at 960 px, the dense ones again at 480 px (two phone
sheets of sixteen frames each); the hook's first three seconds in steps of 0.1 s; detail crops at full size (the two
terminals at their cuts, the counters, the commit count, the left and right margins at 113.9 s, 15.6 s and 144.0 s);
the shot list and anchors from the engine (no warnings, no placeholders, no missing media); the cold open's source
frames and the loudness of its three spoken clips at 50 ms; the declared inserts (`out/inserts.json`); the facts above
against their sources. My frames and scripts are in `out/review/r_c00_c04/`.

Did not: hear anything (not the narration, the music, the effects or the clips' sound: the cold open's sound design,
the levels of the clips against the voice and every sound cue are unjudged); see any clip in motion inside the picture
(the video is laid in after the render; I saw posters and the source films); watch the chapters at speed (motion is
judged from frames 0.1 to 1 s apart, so easing, wipes and pop timing are inferred); check the music's rights; review
C05 onward.

I changed no file in `film/`, `kit/`, `tools/`, `audio/` or `design/` other than this one, made no commit and called no
paid or generating service.
