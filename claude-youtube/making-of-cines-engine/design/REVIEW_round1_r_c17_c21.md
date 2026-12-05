# Review, round 1: chapters C17 to C21 (reviewer r_c17_c21)

An independent review of "How We Make Films with Claude", chapters 17 to 21 (895.69 s to 1100.29 s): how Claude listens and
makes sound, skills/agents/reviews, where it falls short, cost and what we'd keep, the end card and its end screen. I had not
seen the work before and did not make it. Picture and sync only; I did not listen to the mix.

Pass bar: mean 7.5 or more and nothing under 6.

## Verdict

| Chapter | Mean | Under 6 | Result |
| --- | ---: | --- | --- |
| C17 How Claude listens and makes sound | 7.70 | none | pass |
| C18 Skills, agents and reviews | 7.45 | none | fail, narrowly (mean) |
| C19 Where it falls short | 7.25 | characters 5.5, staging 5, polish 5.5 | fail |
| C20 Cost, and what we'd keep | 7.55 | staging 5.5 | fail (one score under 6) |
| C21 End card | 8.20 | none | pass |

What is strong across all five: the picture shows the real thing almost everywhere (real commands, verdicts, commit hashes,
rubric, receipts, error messages, line counts), and the picture changes on the word nearly every time. What drags the scores
down is the same handful of causes repeated: layouts drawn right up to the 60 px margin and then pushed past it by the shot's
slow zoom; a small hero parked at the bottom edge; and three places where a counter or icon says something slightly different
from the voice.

## Scores

Rubric order: (1) beat clarity, picture alone (2) sync to the words (3) the picture adds to the words (4) characters and acting
(5) staging and composition (6) motion (7) phone text (8) pacing (9) tone (10) polish.

| Chapter | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C17 | 8.5 | 8.5 | 9 | 7 | 6.5 | 8 | 7 | 7 | 8.5 | 7 | 7.70 |
| C18 | 7.5 | 7 | 8 | 7 | 6.5 | 7.5 | 7 | 8 | 9 | 7 | 7.45 |
| C19 | 8 | 8 | 9 | 5.5 | 5 | 8 | 8 | 8 | 7.5 | 5.5 | 7.25 |
| C20 | 7.5 | 9 | 8 | 6.5 | 5.5 | 7 | 8.5 | 8 | 9 | 6.5 | 7.55 |
| C21 | 8.5 | 9 | 7.5 | 7.5 | 8 | 7 | 9 | 8.5 | 9 | 8 | 8.20 |

## C17 How Claude listens and makes sound (895.69 to 968.89 s, 16 shots)

Why these scores. Fifteen ideas in 73 s, and nearly every one has its own real device: the match verdict, the ranked takes, the
window sliding along a long take, six bells turning into doorbells, the key dial, the word strip running on this narration's own
clock. Sync is on the word throughout. It loses marks on staging (things pushed to the frame edge in seven shots), on the size
of the three words the prompt beat exists to teach, and on one beat that is too dense to read.

Fixes, most damaging first:

1. **Things jammed against the frame edge (medium).** 962.2 s: the earshot ear with its "?" ends about 8 px from the right edge.
   936.2 s: the "$0.08 a cue" card ends about 20 px from the right edge, and the hero's shoes sit on the bottom edge. 940.6 s: the
   chip "E♭ major · the series key" straddles the bottom margin (about 12 px clear). 901.0 s: the "earshot doctor --load" terminal
   is about 20 px from the right edge and 30 px from the top. 920.4 s: the "on the CPU" chip is about 25 px from the right edge.
   951.2 s: the Whisper strip is about 35 px from the right and bottom. The cause is the same each time: the layout is drawn to
   the 60 px line at scale 1 and the shot's push (1.04 to 1.08) carries it over. Fix: lay these shots out inside x 120 to 1800,
   y 90 to 990 (or cap pushes at 1.02 on card shots). Concretely: ear circle centre x 1700 to 1560; "$0.08" card x 1590 to 1480;
   key chip up about 60 px; terminal at 901 to x 900, y 90; hero y no lower than 1000 in the card shots.
2. **The three words of the prompt beat are the smallest text on screen (medium).** 921.2 to 924.2 s: the tags "texture",
   "source", "space" are 36 px pills (`labelPx` default in `MKD.prose`), about 8 px tall at 480 wide. The colours carry it, but
   the words do not read on a phone. Fix: `labelPx: 52`, and give the lines room (line height 190) or put the tag above each
   span. Same shot family: the chips at 901 s and the quoted descriptions in rank/find are 44 px, under the 48 px rule.
3. **The "earshot" tag rides the headphones onto the author's chair (medium).** 967.3 to 968.9 s: the headphones leave the
   laptop and land on the director's chair on "The author's ears decide", and the orange "earshot" tag pops back on them there.
   That says the tool now sits in the author's seat, the opposite of the line. Fix: leave the tag on the desk (or fade it at
   966.4 s as the headphones lift); the headphones on the chair are unlabelled in C20 and C21 already.
4. **Rank and find: too much to read in 4.6 s (medium).** 906.3 to 910.9 s: two full cards, two quoted descriptions in grey,
   four bars with numbers, a waveform, a moving window, a time chip and a z score. The winner and the window read; the quoted
   lines do not get read at all, and the three losing rows compete with the winner. Fix: cut each quoted description to a
   three-word label at 48 px or more, dim the three losing rows once V10c lights (907.0 s), and drop "z +4.9" so the window and
   its "11.0 s → 36.5 s" chip are the only things to read on the right card.
5. **The separator beat leaves more than half the frame empty (low).** 947.4 to 950.2 s: three thin rows at the top, nothing
   below y 520 until the Whisper strip slides in. Fix: draw the three rows large and centred (y 220 to 820), let "the take"
   visibly split downward into "voice" and "background", then tighten them upward as the strip arrives.

Seen and left: the meter needle covers the "−18" tick it points at (955.0 to 956.4 s), harmless because "−18 LUFS" is printed
underneath. A question for the author rather than a fix: the Lyria request at 934 to 937 s reads "Purely instrumental: no
vocals" a few seconds after "Never ask it for no music. It doesn't hear the no." It is the real request and a different model,
but a reader may feel the contradiction.

## C18 Skills, agents and reviews (968.89 to 1017.50 s, 10 shots)

Why these scores. The most honest chapter of the five, and the Seven Days of No chart with its "still short" list and the tick
on the empty chair is the best beat in my span. It misses the bar on one clear sync miss, one beat that does not say its point
without the voice, and a few quiet frames.

Fixes, most damaging first:

1. **"Twenty" is said at 970.45 s; the counter shows 5, then 18, and reaches 20 at 973.10 s, 0.1 s before the wipe (medium).**
   The birth commit lights gold in the same instant and is gone. The viewer hears the number and never sees it settle. The cause
   is the 0.08 s floor per line starting at 971.49 s. Fix: start the log at the chapter's first word (terminal already up under
   the chapter card), run the count so it lands on 20 by "times" (971.1 s), light the first commit on "born" (972.25 s) and hold
   it to the cut.
2. **"The lower score counts" does not say "score" (medium).** 991.9 to 994.5 s: two people hold up cards with a tall green
   block and a short orange block; the orange one is circled. With the sound off it is two colour swatches. The code comment
   says the numbers were left off because no real pair was recorded, which is the right instinct. Fix that stays honest: draw
   the same ten-step ruler on both cards so the blocks read as levels on a scale, and replace the circle with the pass line
   from the next shot crossing both cards, the short bar under it. Also the reviewers' raised arms cover most of their faces.
3. **The rubric beat pairs one film's picture with another film's scores (medium).** 986.1 to 991.9 s: the contact sheet is the
   D-Word; the scores beside it (Hook 6, Clarity 8 ... Ending 6) are Seven Days of No's round one. A viewer who has watched
   D-Word frames for eight minutes will read these as the D-Word's scores. Fix: use a contact sheet of Seven Days of No (its
   own frames are the author's), or leave the score column empty until the next shot names the film. Small: the two 6s are red
   beside "none under 6", but 6 is not under 6; colour them neutral.
4. **Two quiet, under-filled frames (medium).** 1003.8 to 1007.7 s: a small notebook left of centre on an empty desk, the right
   half bare, and the only motion is hairline scribbles (frame-to-frame change is near zero for 2.5 s). Fix: notebook larger
   and centred, pen strokes thicker, then slide it left as the screenplay page arrives. 977.3 to 982.8 s: the table shrinks to
   a small group in the middle with wide empty margins and its labels fall to about 30 px. Fix: keep the table at its first
   size and dock the orchestrator window in the top-left third.
5. **Small collisions (low).** 996.9 to 999.1 s: the "7.4" over the third bar is struck through by the dashed pass line; put
   the value inside the bar top or give it a halo. 985.1 to 986.1 s: the fresh reviewer stops and holds the blank card over her
   own mouth and nose, and the card overlaps the "?" board; lower it to chest height and stop her 80 px further right. She also
   wears the hero's teal hoodie, so "you" appears twice in the frame; give her another colour. 994.04 s: the cut to the Seven
   Days of No chart lands on "Days" (994.46 s), 0.4 s after "Seven".

## C19 Where it falls short (1017.50 to 1054.44 s, 9 shots)

Why these scores. The content is the film's best argument for trusting it: real refused takes, the real error text, real line
counts per branch, 274 real lessons scrolling outside the book. The chapter fails on how the hero is staged, which is visible
in four of nine shots.

Fixes, most damaging first:

1. **The hero is cut off at the knees for about 19 s, and a red cross lands on his head (high).** 1024.9 to 1029.1 s (the voice
   experiment), 1032.6 to 1038.7 s (Q08) and 1038.7 to 1044.0 s (fal and Gemini): the hero stands at y 1075 to 1080, so the
   frame bottom cuts him at the knee; at 1023 to 1024.9 s the push does the same to his shins and runs the laptop off the right
   edge. At 1037.1 to 1038.7 s the "round 2" cross sits directly on top of his head, so he looks crossed out. At 1030 to 1032.6 s
   the three ticks end about 12 px from the right edge. Fix: hero y 1000 or higher and scale 0.45 or more in all four shots; in
   the Q08 shot stand him at x 1480, clear of the round chips; laptop at x 1420; chips and ticks 80 px further left; pushes
   capped at 1.02.
2. **The ear with a red cross reads as "the ear model failed" (medium).** 1027.6 to 1029.1 s: beside two ticked meters, an ear
   in a circle gets a cross. In C17 that same ear is earshot (on the laptop at 898 s; with "?" and an "earshot" tag at 961 s).
   Here it is meant to be the author's ear saying no. Fix: use the symbol C17 ends on for the author's ears, the headphones on
   the empty director's chair, with a thumbs-down or the cross beside it.
3. **"You watch, Claude measures" shows two stills (medium).** 1020.5 to 1024.9 s: the big screen holds one frozen D-Word frame
   while the hero laughs at it, and the laptop shows a contact sheet. The contrast the line needs is moving picture against a
   grid of stills and a waveform. Fix: make the big screen a real clip insert (picture only, 4.4 s), which also removes the push
   that causes the edge cuts in this shot.
4. **A grey, crying hero (medium).** 1018.5 to 1020.5 s: the dim turns his skin grey while the hoodie stays teal, and the "sad"
   face has tears; tears again at 1037 to 1038.7 s and 1040 to 1044 s. For "the money ran out" it is heavier than the film's
   voice, which is plain and a little wry. Fix: draw the hero after `MKD.dim` so only the room dims, and use a wince or a shrug
   without tears.
5. **"274" is said at 1048.25 s while the counter shows 3 (low).** It reads 72, then 195, and lands on 274 at about 1051.5 s,
   0.4 s before the cut; the cross between the list and the book arrives at 1050.4 s while the count is still running. Fix:
   finish the count by "Heaven" (1050.3 s), land the cross on "aren't", hold the settled frame for 1.5 s.

## C20 Cost, and what we'd keep (1054.44 to 1086.33 s, 5 shots)

Why these scores. The receipts are the right idea, itemised beyond what the voice says, printed on the word, and the hero's
laugh at "eight cents of music" is the wry note the film wants. One score is under 6: the layout breaks the 60 px rule on its
main subject for most of the chapter.

Fixes, most damaging first:

1. **The receipts are pressed against three frame edges (medium).** 1056 to 1071 s: the printer bars sit in the top 50 px and
   run off the left and right sides; by 1070.6 s the left receipt's paper is about 5 px from the left edge and its text 42 px.
   Fix: receipts 780 wide centred on x 500 and 1420, printers starting at y 70, push capped at 1.02.
2. **Half the frame is empty for six seconds, and the hero is wedged (medium).** 1056.4 to 1062.1 s: receipt one prints on the
   left while the right half is bare, and the lower 45% of the frame holds only a 44%-scale hero. From 1066 s he stands in the
   gap with his head against the second receipt. Fix: let the receipts use the height (row height 88, text 58), show the D-Word
   printer's header dimmed from the start, and stand the hero larger (0.6) at the far side of whichever receipt is printing.
3. **Two of the five icons do not say their rule (medium).** 1075.2 to 1078.9 s: a photograph with a paperclip for "image
   references only" and a code bracket for "free fixes first". With the sound off these are a photo and a web-code badge. The
   script asks for no words, so use marks: a "$0" price tag hanging on the bracket, and a struck-out "Aa" beside the photograph.
4. **The icon row drifts to the left edge and the hero's shoes are cut (low).** 1078.6 s: the GO card is about 30 px from the
   left edge and the frame bottom cuts the soles of his shoes; at 1085.6 s the row has 30 px on the left and 62 px on the right.
   Fix: slots at 260, 610, 960, 1310, 1660; hero y 1000; push 1.02 centred on x 960.
5. **Two seconds of five empty plates (low).** 1071.5 to 1073.4 s: nothing moves until the GO card drops on "a go". Fix: drop
   it on "nothing paid" (1072.7 s) and let the hero turn to the first plate at "keep".

## C21 End card (1086.33 to 1100.29 s, 2 shots)

Why these scores. The screenplay settling on the empty chair and the book landing by the laptop say the two sentences without a
word on screen, the title and byline are large, and the right two-thirds are clear for YouTube. Passes.

Fixes:

1. **The hero's eyes are shut from 1086.5 s to the last frame (low).** The "happy" face is the closed-eye smile, so the look
   to the chair on "stories", the look to the book on "handbook", and the glance planned on the end card at +3.8 s cannot be
   seen. Fix: an open-eyed smile until "Thanks", the closed-eye smile only during the two waves.
2. **The end card is close to still for eight seconds (low).** 1092.5 to 1100.3 s: after the wave, frame-to-frame change is
   near zero. It is an end screen and YouTube's elements will move over it, so this is a nicety: a second small wave at about
   1097 s, or the headphones settling.
3. **The small studio's ground line starts 40 px from the left edge (low).** Start it at x 90, under the title's left edge.

## The author's rules, as I found them in C17 to C21

- No frames from other people's films, no illustrator-signed pictures: none seen. Every still is the author's own (D-Word
  frames, Weight of Heaven takes Q15 and Q08, the cathedral reference sheet, the series' own thumbnails).
- No source credits or citation tags: none. Nearest things, for the author to judge: the chip "free · MIT licence" (898.5 to
  902.3 s) and the labels "latch2 · CC0" and "CC0 recordings" (929 to 932 s). They name a licence, not a source; the voice
  already says "free", so "free" would do the same job.
- The author is never drawn; Claude is a laptop or terminal: kept everywhere. The empty director's chair carries the author.
- The Weight of Heaven's song: cannot be judged from picture. The Lyria beat draws the series bed T2, not that song.
- Phone text: titles are large. Under 48 px and not code: prompt tags 36 (C17), chips and quoted lines 44 (C17), chart labels
  38 (C18), receipt sub-rows 46 (C20), lesson rows 40 (C19, a deliberate blur). Terminals are 34 to 40 px with the key line lit
  but not enlarged.
- 60 px clear of the edges: broken in C17 (six shots), C19 (five shots) and C20 (all five shots), listed above.
- Something changes every 4 to 8 s: kept; the only near-still span over 6 s is the end card.
- The voice tells and the screen shows: kept. No narration sentence is printed.

## What I looked at, and what I did not

Looked at: fresh contact sheets of all five chapters at one frame a second (`out/review/r_c17_c21/strip_C17..C21.jpg`, 210
frames), 52 full-size frames, the same frames at 480 px for phone legibility, native-size crops of the frame edges with the
60 px line drawn on, four fine-step motion strips (the git log and wipe at 0.1 s; the reviewer's entrance, the headphones'
move and the end-card fade at 0.2 s), and a frame-to-frame change measure every 0.5 s across the whole span to find still
passages. Sync was judged against the Whisper word times in `audio/vo/words.json`. I read `design/SCRIPT.md` (chapters 17 to
21), `audio/vo/script.json`, `design/BUILD.md`, `design/DECISIONS.md`, and the five sequence files for anchors and sizes. I
spot-checked the on-screen numbers against `research/01` to `04`: the ones I looked up are backed (102.45, 10.89, 174.26,
17.76, 10.67, the four branch line counts, 42 of 42, 0.86 to 0.90, z +4.1 among 322, −18.9 LUFS / −2.1 dBTP / LRA 12.3,
7.2 / 7.0 / 7.4, 274, 29 hours).

Did not: listen to the narration, effects or mix; watch the film as moving video at 24 fps (motion is judged from stills 0.1
to 1 s apart); check chapters outside C17 to C21 or the hand-over from C16; verify "LRA 13.9" on the chip at 1023.5 s, which
I did not find in the research notes; read the other reviewers' files.
