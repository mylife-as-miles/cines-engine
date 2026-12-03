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
| 28 | 1 | snap | **the book snaps up to the lens** (arrives on this frame) |
| 56 | 2 | drum | cut: BGS close-up |
| 84 | 3 | snap | the glasses settle (finger on the frame, head lifts) |
| 112 | 4 | drum | cut: book insert |
| 140 | 5 | snap | **the book is thrown into guard** |
| 168 | 6 | drum | cut: rival hero |
| 196 | 7 | snap | **the rival points into the lens** (lens recoils) |
| 210 | 7.5 | snap | he beckons |
| 224 | 8 | drum | cut: rival close-up |
| 252 | 9 | snap | chin up |
| 266 | 9.5 | snap | head snaps round to BGS |
| 280 | 10 | drum | cut: faceoff standoff (long lens) |
| 308 | 11 | drum | cut: ECU, BGS's glasses |
| 322 | 11.5 | snap | the glint on the glasses |
| 336 | 12 | boom | **VERSUS lands** (frame 337 full size, ink burst, lens punch) |
| 364 | 13 | snap | the two names land, VS pulses |
| 392 | 14 | boom | **ROUND 1 lands** |
| 448 | 16 | boom | **FIGHT! lands**, the lens glides into the fighting camera until 490 |

## 1. The intro as it was (captured 3 Dec, `scratchpad/director/base_intro/`)

| # | Frames | Shot | Size / lens | Move | Performance | Type |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0–56 | BGS hero | full figure, very low (eye 0.16 m), 57° vertical | slow creep | reading, static | gold card: 3 rows INTELLECT / ALCHEMIST in ink on gold + paper outline row across the legs; **menu caption "I assume you have prepared adequately?" still on screen** |
| 2 | 56–112 | BGS portrait | CU, 36° | creep | finger to glasses | BGS rows behind, metal BGS title lower left |
| 3 | 112–168 | book insert | ECU, rolling arc | tracks the book | coil (hand and book over the face), snap at 137, into stance | REQUIRED READING paper card |
| 4 | 168–224 | rival hero | full figure, very low, **lens across the line** | slow creep | shoulder roll, point at BGS (off-screen) | teal card, paper fill rows CHALLENGER |
| 5 | 224–280 | rival portrait | CU (profile-ish) | creep | chin up | steel ACADEMY RIVAL |
| 6 | 280–336 | faceoff | low wide two-shot | creep | both idle | letterbox with tickers |
| 7 | 336–392 | versus | wide two-shot | lateral drift | idle | split card, VS slams at ~frame 344 |
| 8 | 392–448 | round | high crane, extreme wide | crane | idle | ROUND 1 |
| 9 | 448–490 | fight | wide | glide into play | idle | FIGHT! |

### Critique against the rubric

- **Staging**: BGS's hero is a thin full figure lost in three rows of near-black lettering; his dark trousers merge
  with the ink letters (no figure–ground separation). The menu caption bar sits on top of it.
- **Camera language**: sizes run full → CU → ECU → full → CU → wide → wide → extreme wide → wide: the last four are
  two-shots of similar size in a row. The rival's lens crosses the line, so both fighters look the same way on screen.
  Moves are creeps that do not answer anything the actors do.
- **Timing**: cuts are on the beat (good), but nothing inside a shot is on the beat: the book snap lands at 137, the
  rival's point at ~206, VS reaches full size about 8 frames after its boom, ROUND/FIGHT 3 frames after theirs.
- **Performance**: the hero shot is an idle; the insert's coil puts the book and the hand over his face; the rival's
  point goes to someone off-screen, not to us; the faceoff has no beat at all (both breathe in stance).
- **Typography**: the hero cards are the heaviest lettering in the sequence while the subject is smallest; the calls
  have no punctuation beyond a small jolt.
- **Clarity/safety**: the caption and the front row cover the hero; the curtains keep every cut a single luminance
  change (good, kept).

## 2. The new direction (built)

Shot sizes: **MS → CU → insert → MS → CU → wide (long lens) → ECU → low medium two-shot → crane EWS → low punch into
play.** Every move is one eased stage (`glide = 1 − (1 − t)^1.8`); where an actor's beat answers a move, the move is a
new stage starting on that beat. Both fighters' lenses stay on the audience side: BGS looks right, the rival left.

| # | Frames | Subject | Size / lens | Move | Performance | Type | Sound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0–56 | BGS | medium-full → cowboy, low 3/4, 37°→32° | one push-in over the shot; a 4.5 % lens punch on the snap | reads; **anticipation** 10–22 (book sinks to the hip, chest winds away, eyes find the lens); **hold** 22–26; **snap** on beat 1: square to the lens, rise, book high and open to camera (pages face the lens 0.96); overshoot 30, settle 40 | tonal card (amber rows on gold, one ink outline row); the paper outline row whips across the legs on the snap | drum 0, snap 28 |
| 2 | 56–112 | BGS face | CU, 36° | creep | book back to the chest; finger to the glasses, the head lifts on beat 3 | metal BGS + sub, left | drum 56, snap 84 |
| 3 | 112–168 | the book | insert, rolling arc | tracks the book | gathers it to the chest (face clear), holds, **throws it into guard on beat 5** | REQUIRED READING | drum 112, snap 140 |
| 4 | 168–224 | rival | medium-full → cowboy, low 3/4 (mirror of 1) | walks the lens in while he winds up; **the point on beat 7 knocks it back** (second stage) + 3.5 % punch | ignores us; neck crack left/right; head snaps to the lens 22; winds the hand to the chest; **points into the lens on beat 7** (pointing 0.94 toward the lens); palm up, two beckons (7.5) | tonal teal card (deep rows), gold outline row whips in on the point | drum 168, snap 196, 210 |
| 5 | 224–280 | rival face | CU, his face right with lead room left | creep | chin up on beat 9, head snaps round to BGS on 9.5 (motivates the cut) | steel ACADEMY RIVAL, left | drum 224, snaps 252, 266 |
| 6a | 280–308 | the gap | wide, long lens (26°), square to the line at eye height | one push-in | both in guard | letterbox + tickers | drum 280 |
| 6b | 308–336 | BGS's eyes | ECU from across the gap | one push-in | guard; glint on the lenses on 11.5 | letterbox | drum 308, snap 322 |
| 7 | 336–392 | both | low medium two-shot, 46° | lateral truck; 5 % punch on the slam, 3 % on beat 13 | guard | **VS full size on frame 337**, ink-ray burst + gold ring; names land together on beat 13 | boom 336, snap 364 |
| 8 | 392–448 | both | crane, extreme wide | crane down; 5 % punch | guard | ROUND 1 lands on 393 with a burst | boom 392 |
| 9 | 448–490 | both | low medium-wide behind BGS's shoulder | 6 % punch, then one glide into the fighting camera from 454 to 490 | guard | FIGHT! lands on 449 with a burst | boom 448 |

The menu caption is hidden from the first frame of the intro (`data-named` is set in `start()`); BGS's spoken line
still plays.

## 3. The ultimates

(See below once captured.)
