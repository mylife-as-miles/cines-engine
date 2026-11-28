# The film so far, cut v29: cut v28, then "Come down" played whole

Made on 28 November 2026, after the author's "Go A" and "Now B" for Q12's two takes. Editing only: the cut itself generated nothing. **The author has not judged this cut.**

`out/review/film_v29.mp4` · 248.96 s (4:09.0), 5,975 frames · built by `tools/combine_film_v29.py` · edit list `edit/film_v29.edl.json` · a smaller copy of the whole film: `out/review/film_v29_full.mp4` · from the end of the descent to the end: `out/review/film_v29_hall.mp4`

## What it is

Cut v28, frame for frame, to the end of Serath's look (3:36.9). Then the new scene, both takes whole and in order:

| Film time | Picture | Words |
| --- | --- | --- |
| 3:36.9 | Karst before the plain, from behind his shoulder (7.8 s; Q12 take A, shot 1) | KARST: "That will carry you." ... "It is stone." ... "It has no children." |
| 3:44.7 | Serath close, her eyes on his back (5.2 s; shot 2) | SERATH: "And your price." |
| 3:49.9 | Karst, facing her (6.8 s; take B, shot 1) | KARST: "The fleet at anchor, colours struck." ... "And the lands that carry you are no longer yours." |
| 3:56.75 | Serath close; her eyes come up to him (3.75 s; shot 2) | SERATH: "You would have us fall." |
| 4:00.5 | Karst (5.1 s; shot 3) | KARST: "No." ... "We would have you come down." |
| 4:05.6 – 4:09.0 | Serath, silent (3.3 s; shot 4) | none |

No shot is shortened, slowed, re-framed or re-graded, and every line is on the one who says it.

## Sound

- Cut v28's sound is unchanged, to the sample, up to 3:32.5 (its song taken out and put back by the same arithmetic).
- The song no longer goes out at 3:36: it comes up to 17 dB under its full level over her look and the first second of the plain, then lies 25 dB under through the whole of this talk as one stretch, without coming up between the lines.
- **The song itself ends here.** Its last note is at 4:12 of the film, and it is already fading from 3:57. Whatever follows this scene needs other music, or none.
- Each take's own sound carries its talk, both about 5 dB down so that the voices stand where Q11's stand (300 to 3,400 Hz: Q11's lines -25 to -31 dB, these -24 to -29 dB). The room's air, made from take A's own, runs across the two joins. Nothing else is added.

## Checked

- 5,975 frames in the file; frames 100, 4000 and 5204 identical to cut v28's (its picture stream is copied).
- The frames either side of every new cut, looked at: the shots named above, in order; the matte is on all of them.
- No hole in the sound from 3:36 to the end (quietest 50 ms: -49 dB, the room); peak -1.9 dBFS.
- **Every new line is still heard in the finished mix** by the speech model that runs here (`tools/hear.py` on the mix from 3:32 on): all eight phrases, in order. It heard "You would have us fall." as "... full." in the mix (as "fall" in the take alone): her line is the quietest and wants a human ear.
- **Not listened to by a person, nor by an outside model** (lesson 181). The levels are measurements.

## Known

- The cut from her dark face to the white sky of the plain is the biggest jump in brightness in the film so far, and the cut back is as big. It is what the two pictures are.
- Karst's "... no longer yours." runs to within a frame of the cut to her; the take gives no air after it.
- Her close shot is now seen six times running from 3:24 (twice in Q11, four times here), always the one set-up, and no frame holds the two of them together. The frame that would (over her shoulder, him and the plain) was left out of the take on the reviewer's advice and can be bought alone.
- "She puts her glove back on" is not in the cut. The hand lifting from the shard (`out/edits/Q11H_t1_lift.mp4`, free) waits for the author's word.
- The takes' own low bed is under the dialogue, with the song over it.
