# Director: the pre-round intro and the three cinematic ultimates

## Phase table (the Composer's contract) — UNCHANGED

`introBeat = 28` ticks at 60 Hz (128.571 BPM). `timeline` in `storm/intro.mjs` stays exactly as it was:

| Phase | Beats | Frames | Downbeat cue |
| --- | --- | --- | --- |
| bgs | 4 | 0–112 | drum @ 0 |
| book | 2 | 112–168 | drum @ 112 |
| rival | 4 | 168–280 | drum @ 168 |
| faceoff | 2 | 280–336 | drum @ 280 |
| versus | 2 | 336–392 | boom @ 336 |
| round | 2 | 392–448 | boom @ 392 |
| fight | 1.5 | 448–490 | boom @ 448 |

Total 490 frames (8.17 s). Cuts inside a phase land on whole beats and every cut keeps a `drum`/`boom` cue in
`introCues`; the cue kinds stay `drum`, `boom`, `snap`, `rush` (the ones `intro-sound.mjs` can voice). One cut was
added inside a phase: **beat 11 (frame 308)**, the faceoff's second shot, with a `drum` and a `rush` at 10.5. Every cue
now carries a `what` label naming the picture event (see `storm/intro-cues.mjs`).

### Hit points for the score (frames at 60 Hz)

| Frame | Beat | Cue | Picture |
| --- | --- | --- | --- |
| 0 | 0 | drum | cut: BGS hero (medium-full, low) |
| 28 | 1 | snap | **the book snaps up beside his face, pages to the lens** (arrives on this frame) |
| 56 | 2 | drum | cut: BGS close-up |
| 84 | 3 | snap | the glasses settle (finger on the frame, head lifts) |
| 112 | 4 | drum | cut: book insert |
| 140 | 5 | snap | **the book is thrown up into guard** |
| 168 | 6 | drum | cut: rival hero |
| 196 | 7 | snap | **the rival reaches into the lens** (the lens recoils) |
| 210 | 7.5 | snap | he beckons |
| 224 | 8 | drum | cut: rival close-up |
| 252 | 9 | snap | chin up |
| 266 | 9.5 | snap | head snaps round to BGS |
| 280 | 10 | drum | cut: faceoff standoff (long lens) |
| 308 | 11 | drum | cut: ECU, BGS's glasses |
| 322 | 11.5 | snap | the glint on the glasses |
| 336 | 12 | boom | **VERSUS lands** (full size on frame 337, ink burst, lens punch) |
| 364 | 13 | snap | the two names land, VS pulses |
| 392 | 14 | boom | **ROUND 1 lands** |
| 448 | 16 | boom | **FIGHT! lands**, the lens glides into the fighting camera until 490 |

A paper `rush` sits half a beat before every cut after the first: frames 42, 98, 154, 210, 266, 294, 322, 378, 434
(several share their frame with a snap). Exact list: `node -e "import('./abuja-blockout/character-lab/arsenal-rig/storm/intro-cues.mjs').then(m=>console.log(m.introCues))"`.

## 1. The intro as it was (captured 3 Dec at a 6-tick stride, `scratchpad/director/base_intro/`)

| # | Frames | Shot | Size / lens | Move | Performance | Type |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0–56 | BGS hero | full figure, very low, 57° vertical | slow creep | reading, static | gold card: 3 rows INTELLECT / ALCHEMIST in ink on gold + paper outline row across the legs; **menu caption "I assume you have prepared adequately?" still on screen** |
| 2 | 56–112 | BGS portrait | CU, 36° | creep | finger to glasses | BGS rows behind, metal BGS title lower left |
| 3 | 112–168 | book insert | rolling arc tracking the book | tracks the book | coil (hand and book over the face), snap at ~137, into stance | REQUIRED READING paper card; the top of the frame cuts his face at the nose |
| 4 | 168–224 | rival hero | full figure, very low | slow creep | shoulder roll, point at BGS (off screen) | teal card, paper fill rows CHALLENGER |
| 5 | 224–280 | rival portrait | CU | creep | chin up | steel ACADEMY RIVAL |
| 6 | 280–336 | faceoff | low wide two-shot | creep | both idle | letterbox with tickers |
| 7 | 336–392 | versus | wide two-shot | lateral drift | idle | split card, VS full size ~8 frames after its boom |
| 8 | 392–448 | round | high crane, extreme wide | crane | idle | ROUND 1 |
| 9 | 448–490 | fight | wide | glide into play | idle | FIGHT! |

### Critique against the rubric

- **Staging**: BGS's hero is a thin full figure lost in three rows of near-black lettering; his dark trousers merge
  with the ink letters (no figure–ground separation). The menu caption bar sits on top of it.
- **Camera language**: sizes run full → CU → insert → full → CU → wide → wide → extreme wide → wide: the last four are
  two-shots of similar size in a row. Moves are creeps that do not answer anything the actors do.
- **Timing**: cuts are on the beat, but nothing inside a shot is: the book snap lands at ~137, the rival's point at
  ~206, VS reaches full size about 8 frames after its boom, ROUND/FIGHT 3 frames after theirs. The figures are also
  posed one render behind the camera (the pose layer read the intro clock before it advanced).
- **Performance**: the hero shot is an idle; the insert's coil puts the book and the hand over his face; the rival's
  point goes to someone off screen, not to us; the faceoff has no beat at all.
- **Typography**: the hero cards are the heaviest lettering in the sequence while the subject is smallest; the calls
  have no punctuation beyond a small jolt.
- **Clarity/safety**: the caption and the front row cover the hero; the curtains keep every cut a single luminance
  change (good, kept).

## 2. The new direction (built)

Shot sizes: **MS → CU → insert → MS → CU → wide (long lens) → ECU → low medium two-shot → crane EWS → low wide into
play.** Every move is one eased stage (`glide = 1 − (1 − t)^1.8`); where an actor's beat answers a move, the move is a
new stage starting on that beat.

**Screen direction.** BGS's lenses and all two-shots stand on the audience side of the line. In the 3D sandbox the
rival's figure is turned round rather than mirrored (`arsenal-viewer.js` reflects only on the practice lane), so his
chest, his point and his gaze face the far side of the line; a lens on the audience side saw his back and his
finger going away from us. His two solo shots therefore stand on the side his chest faces (`rivalFront`, from the
fighting mode): on the practice lane that is the audience side, in the sandbox the far side, where he faces right like
BGS did. The cut back to the standoff at 280 puts him on the right looking left; his head snap to BGS on 9.5 is the
look that carries the cut.

| # | Frames | Subject | Size / lens | Move | Performance | Type | Sound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0–56 | BGS | medium-full → cowboy, low 3/4, 37°→32° | one push-in over the shot; a 4.5 % lens punch on the snap | reads; **anticipation** 10–22 (book sinks to the hip, chest winds away, eyes find the lens); **hold** 22–26; **snap** on beat 1: square to the lens, rise, book out at the shoulder beside his face, pages to the lens (facing 0.98); overshoot 30, settle 40 | tonal card (amber rows on gold, one ink outline row); the paper outline row whips across the legs on the snap | drum 0, snap 28 |
| 2 | 56–112 | BGS face | CU, 36° | creep | book back to the chest; finger to the glasses, the head lifts on beat 3; the book sinks out of frame for the insert | metal BGS + sub, left | drum 56, snap 84 |
| 3 | 112–168 | the book | insert, 29°, framed at the collar (the face is never half in it) | one rise from book height to a high angle, the frame leading toward the rival | holds the book low at the belt, coils, holds, **throws it up into guard on beat 5** | REQUIRED READING | drum 112, snap 140 |
| 4 | 168–224 | rival | medium-full → cowboy, low 3/4 on his chest side | walks the lens in while he winds up; **the reach on beat 7 knocks it back** (second stage) + 3.5 % punch | ignores us; neck crack left/right; head snaps to the lens 22; winds the hand to the chest; **reaches into the lens on beat 7**; palm up, two beckons (7.5) | tonal teal card (deep rows), gold outline row whips in on the point | drum 168, snaps 196, 210 |
| 5 | 224–280 | rival face | CU, face right of centre, card left | creep | chin up on beat 9, head snaps round to BGS on 9.5 | steel ACADEMY RIVAL, left | drum 224, snaps 252, 266 |
| 6a | 280–308 | the gap | wide, long lens (26°), square to the line at eye height | one push-in | both in guard | letterbox + tickers | drum 280 |
| 6b | 308–336 | BGS's eyes | ECU from across the gap, his book a dark foreground wedge | one push-in | guard; a star glints on the far lens on 11.5 | letterbox | drum 308, snap 322 |
| 7 | 336–392 | both | low medium two-shot, 46° | lateral truck; 5 % punch on the slam, 3 % on beat 13 | guard | **VS full size on frame 337**, ink-ray burst + gold ring; names land together on beat 13 | boom 336, snap 364 |
| 8 | 392–448 | both | crane, extreme wide | one crane-down stage; 5 % punch | guard | ROUND 1 lands on 393 with a burst | boom 392 |
| 9 | 448–490 | both | low wide behind BGS's shoulder, looking up so both heads sit under the call | 6 % punch, then one glide into the fighting camera from 454 to 490 | guard | FIGHT! lands on 449 with a burst | boom 448 |

Other fixes: the menu caption is hidden from the first frame of the intro (`data-named` is set in `start()`; BGS's
spoken line still plays). The pose layer now reads the intro frame of the render it is drawn in (`intro.at(now)`),
so a performance beat lands on its tick instead of a render late.

What I did not change: the faceoff opens on the faceoff card's teal field for a few frames before the arena shows,
and the VS split card is still under ROUND 1 for its first frames. Both are the type plate's exits, as before.

## 3. The ultimates

Captured at a 6-tick stride against the practice dummy (`scratchpad/director/base_<move>/`, sheet.jpg in each).
Frames below are cinema frames; on screen the hit stop freezes the count for about 18 ticks and the slow motion after
it crawls, so the shot around the contact runs about twice its frame span.

### Before

**Tome of Oblivion** — invoke 0–16 (title card behind BGS) · catch 16–34 (over the shoulder) · rising-cover 34–62
(low wide, the cage of rulers forming) · under-the-tome 62–88 (low wide again, the same cage from the other side,
BGS half out of the left edge) · orbit 88–138 (the globe cutaway, scene camera) · re-entry 138–150 (scene camera) ·
shadow-falls 150–162 (low wide, 12 frames) · from-above 162–173 (top view, 11 frames) · ground-zero 173–192 (impact
plates, burst, aftermath) · closed-book 192–209 (under the end title).
Faults: two low wides back to back for 54 frames that differ only by a rotation; two cuts of 12 and 11 frames
before the landing, under the 18-tick floor.

**The Final Examination** — invoke 0–16 · chamber 16–40 (wide, the hall rises) · candidate 40–62 (medium-wide of
the desk two-shot) · examiner 62–80 (CU) · bound 80–102 (medium, low, the foe in ribbons) · grade 102–132 (medium-wide
of the same desk two-shot) · verdict 132–147 (impact plates, then the same desk framing again) · dismissed
147–161 (wide).
Faults: the grade repeats the candidate's framing and the verdict's settle repeats it a third time: three mediums
of one set-up, and grade → verdict are two similar sizes in a row.

**The Theory of Everything** — invoke 0–16 · ascend 16–44 (low wide, levitation) · armillary 44–72 (medium on BGS in
the rings) · framework 72–104 (wide, paper walls) · equation 104–130 (wide with the slate) · proof-lines 130–152
(wide with the slate, other side) · release 152–176 (impact plates, burst).
Faults: framework → equation → proof-lines are three wides in a row (80 frames); the slate is small in all of them.

The contact is clear in all three: impact plates first, then a burst in the middle of the frame, and the end title
arrives only after the burst.

### After (built in `storm/camera-cinema.mjs`, storyboards only)

- **Tome**: under-the-tome becomes **the-cage** (62–88): closer and from low behind BGS's shoulder, he fills the left
  of the frame while the tome closes over the cage, so the sequence runs wide → medium with a foreground → cutaway. shadow-falls is dropped and **from-above**
  runs 150–173 (23 frames): one long top view of the tome coming down, the shot the reference describes.
- **Exam**: **grade** (102–132) becomes the invigilator's view: high and wide over the hall while the grade is
  written, so the verdict drops to eye level for the contact (wide → medium). The verdict and dismissal keep their
  frames: the dismissal rides the folding roof and cannot start while the roof is still falling fast.
- **Theory**: **equation** (104–130) becomes an insert: low and square to the slate while ΣF=ma is written, the slate
  filling the frame between two wides.

Move logic, frame data, damage and hitboxes are untouched; only the storyboard tables changed.

One timing change outside the storyboards, asked for by Foley: in `arsenal-curriculum-cinema.mjs` the Tome's
"Moving on." line now opens on frame 191 instead of 181 (capture tick 219 instead of 208, so 11 ticks later on screen;
the slow motion has eased out by then), so the floor slam on frame 181 is heard clear. The text and
`scholarVoiceLines` are untouched. The line's caption is not drawn under the end title, before or after the change
(checked in `base_` and `final_tome-of-oblivion`), so only the voice moves.

## 4. Verification (what was looked at, and how)

All review material is in `scratchpad/director/` (session scratchpad): 1280×720 GPU captures (swiftshader) of the
real viewer, one PNG per 60 Hz tick unless noted.

| Piece | Capture | Review files | Flash check |
| --- | --- | --- | --- |
| Intro | ticks 1–489, every tick (`final_intro_v1/`: `final_intro/` with ticks 170–222 from `final_intro_rival2/`, the rival shot re-captured after re-keying the reach; tick 0 is the menu before the click) | `intro_v1.mp4` (60 fps, 8.17 s), `sheet_intro_v1.jpg` (every 7th tick) | PASS: worst second 3 full-screen reversals (limit 3), red 2 swings, general 6 swings (limit) |
| Theory of Everything | ticks 0–236, every tick | `theory_v1.mp4` (60 fps, 3.95 s), `sheet_theory_v1.jpg` (every 4th tick, cinema frame on each tile) | PASS: worst second 2 full-screen reversals, red none, general 6 swings at the release (limit) |
| Tome of Oblivion | ticks 0–246, every 2nd tick (`final_tome-of-oblivion/`); the landing again every tick, 130–220 (`flash_tome/`) | `tome_v1.mp4` (30 fps from every 2nd tick, 4.13 s), `sheet_tome_v1.jpg` (every 4th tick) | landing (130–220) PASS: worst second 2 full-screen reversals, 5 swings, red none |
| The Final Examination | ticks 0–246, every 2nd tick (`final_the-final-examination/`); the grade into the verdict again every tick, 96–200 (`flash_exam/`) | `exam_v1.mp4` (30 fps from every 2nd tick, 4.13 s), `sheet_exam_v1.jpg` (every 4th tick) | grade → verdict (96–200) PASS, **at the limit**: worst second 3 full-screen reversals (138 plates, 156, 196 title; limit 3), general 6 swings (limit), red 2 swings |

The splice is seamless: the re-capture renders every tick from 150, and its ticks 166–169 and 223 are pixel-identical
to `final_intro/`, so the joins at 169/170 and 222/223 cannot pop. (A capture that strides six ticks at a time up to
its range is not: the rival's springs and his floating ball keep per-render state, so the first splice attempt,
`final_intro_rival/`, was 24 px off at its edges and was not used.) The MP4s convert RGB to YUV with the BT.709
matrix they are tagged with; a first encode used ffmpeg's default BT.601 maths and was about 5 levels dark in red and
green, so all of them were re-encoded.

Looked at, frame by frame where it matters:

- **Intro.** The snap lands on tick 28 with the book clear of the face (ticks 26–40 one by one). The insert never
  shows half a face except a one- to two-frame edge of the cheek at 138 while the book is whipped past it. The rival
  faces the lens through both solo shots, and his reach is fully out on 196 with the gold outline row whipping in on
  the same tick (it landed on 198 before re-keying; `chk_reach_v1.jpg`, ticks 190–201 one by one). The glint sits on the far lens, peaking at 322.
  VS is readable full size from 338 (the curtain covers 334–337). ROUND 1 lands on 393, FIGHT! on 448–449 with its
  burst. The glide reaches the play camera by 489.
- **Small type at 1:1:** THE INTELLECT ALCHEMIST, THE CHALLENGER, both tickers, the VS names, the HUD and the theory's
  PROOF COMPLETE and slate are crisp (`crops_intro_final.png`, `crops_intro_subs.png`, `crops_theory.png`).
- **Tome.** Low wide with the cage forming → **the-cage** (BGS large in the left foreground, the cage behind him) →
  the orbit cutaway → re-entry → **from-above**, one top view of the tome coming down (cinema 150–172) → impact plates →
  burst → the closed book → title. The burst is never under type; the title lands on the floor slam (181) as before.
- **Exam.** Chamber wide → candidate → examiner CU → bound (low) → **grade**, raised and wide over the hall with the F
  between them (102–130) → verdict plates → burst → settle → dismissal wide → title. The settle after the burst is still
  a desk medium close to the grade's set-up; the plates and burst separate them, but it is the weakest cut of the three.
- Captions (You may begin. / Unfortunately, you have failed. / Class is now in session.), the HUD and the end titles are
  crisp at 1:1 (`crops_tome*.png`, `crops_exam.png`).
- **Theory.** Wide → equation insert (slate fills the frame while ΣF=ma is written, 104–130) → wide; the impact plates
  and the burst are never under type; the title comes after the burst.

Known and left: FIGHT! at full slam size covers the tops of both heads for ticks 449–452 (they sit under it from 460).
After ROUND 1 exits there are eight frames (440–447) of the crane wide with the dome filling the top two thirds, a
breath before FIGHT!. The SKIP INTRO button sits over the right end of the top ticker in the faceoff. The faceoff card's
teal field (280) and the VS card under ROUND 1 are the type plate's exits, as before.

Tests: `node --test tests/storm-intro.test.mjs tests/storm-camera.test.mjs tests/storm-motion.test.mjs
tests/bgs-curriculum-cinema.test.mjs` 55/55; with `tests/storm-score.test.mjs` 21/21 after the sync call below. Full suite
`node --test tests/*.test.mjs`: 357/359, the two failures being the texture-pack and physics tests that failed before this
work. `calm`: the intro hands back the play view (`if(!ctx.options?.camera||ctx.calm)return view;`), so none of the new
lens moves or punches run in it, and the cinema storyboards only apply when `cinematicCamera&&!calm`; the calm camera
test in `storm-camera.test.mjs` passes.

Composer's request: `intro.mjs` calls `sound.sync?.(frames())` on each intro update while sound is on (next to
`sound.stop()`). No phase or cut has been re-timed since the cue was rendered: `intro-cues.mjs` was last written at
09:42, and `introScoreCurrent()` is `true` against the live table.
