# The film so far, cut v31: the truce, played whole

Made on 29 November 2026, after the author's "Now take A and B" (Q13's two talk takes; take C was made earlier the same day). Editing only: the cut itself generated nothing. **The author has not judged the takes or this cut, and has not yet chosen between the two ways the strings are laid (cut v30, A or B), so this cut exists both ways.**

6,914 frames, 288.08 s (4:48.1) · built by `tools/combine_film_v31.py` · edit list `edit/film_v31.edl.json`

| File | What |
| --- | --- |
| `out/review/film_v31a.mp4` · a smaller copy: `film_v31a_full.mp4` | The whole film, music as cut v30 A: the strings enter on her hand on the shard (3:21) |
| `out/review/film_v31b.mp4` · from the end of the descent: `film_v31b_hall.mp4` | The whole film, music as cut v30 B: the strings carry the whole hall from 2:34 |
| `out/review/Q13_scene.mp4` | The new scene alone, as it stands in v31a, from her silence before it (42.5 s) |
| `out/review/Q13_scene_alt.mp4` | **The other version of the scene, with two edits**, to accept or refuse each by itself (42.0 s) |

Cuts v29 and v30 are not changed.

## What it is

Cut v29's picture, frame for frame (its stream is copied), to the end of Serath's silence after "We would have you come down." (4:09.0). Then Q13's three takes, each whole, in the film's order:

| Film time | Picture | Words |
| --- | --- | --- |
| 4:09.0 | Karst (9.2 s; take A, shot 1) | KARST: "A truce." ... "No hand raised against anyone who comes down unarmed, until the harvest is in." |
| 4:18.2 | The new sheet: its grey seals and the empty place (3.0 s; shot 2) | none |
| 4:21.2 | Karst (7.8 s; shot 3) | KARST: "Ten." ... "The eleventh is in the courtyard, handing out spears." |
| 4:29.0 | Serath close (5.6 s; take B, shot 1) | SERATH: "Give me time." ... "I will put it to the Council." |
| 4:34.6 | Karst (5.0 s; shot 2) | KARST: "We gave you time once." ... "You are still spending it." |
| 4:39.7 | Serath, silent (3.4 s; shot 3) | none |
| 4:43.0 – 4:48.1 | Her gloved hand takes the shard; a ring of dust is left on the sheet (5.0 s; take C) | none |

No shot is shortened, slowed, re-framed or re-graded, and every line is on the one who says it.

## Sound

- Before 4:05 each version is cut v30's own sound (A or B), to the sample.
- Each take's own sound carries it, whole: take A 2.7 dB down and take B 4.7 dB down, so that the voices stand where Q12's stand; take C as it came. The room's air, made from take A's own quiet, runs across the three joins. Nothing is added: no effect, no made sound.
- The strings go on under the scene by cut v30's rule: 23 dB under their own full level while anyone speaks, 6 dB higher in a gap in the talk, 13 dB higher where nobody speaks and something is seen: **the seals**, and **her silence and the gloved hand** at the end. They go out over the last second and a half.

## Checked

- 6,914 frames in both films; the frames either side of every new cut looked at; the matte is on all of them.
- **Every one of the eight new phrases is heard in both mixes**, word for word, by the larger speech model that runs here (`tools/hear.py ... openai/whisper-small`, on each mix from 4:05 on).
- Voices in the scene, 300 to 3,400 Hz: -25 to -28.5 dB, with "A truce." at -31.4 (he says it quietly; it is the quietest line of the scene, level with the film's quietest so far). Between the lines the room and strings stand at -39 to -57 dB there (A) or -37 to -41 dB (B). Over the seals they come up to -35 dB (A) or -31 dB (B); over her silence and the hand to -36 and then -30 dB (A) or -26 dB (B): in B that is as loud as the voices were.
- Peak -1.9 dBFS in both.
- **Not listened to by a person, nor by an outside model.** The levels are measurements.

## Known, in the takes as they came

- **The seals: the picture says five, Karst says "Ten."** The take drew five seals whole, with the sheet's own left edge in view, and the empty place. A viewer who counts will count five.
- **The lantern in that shot is not the film's lamp.** It is wire-caged; the lamp seen beside the shard 22 s later (and three times before) is brass with a glass chimney.
- The insert is the brightest frame of the scene (pale paper filling it) between two dim shots of Karst. It is what the pictures are.
- His answer does not cut across her: there are 1.75 s between her last word and his first, as the take gave them.

## The other version: `Q13_scene_alt.mp4`

Two edits, independent of each other; each can be taken or left.

| Edit | What it does | What it costs |
| --- | --- | --- |
| **The seals closer** | The insert is framed 1.42 times closer: a seal cut by the left edge, four whole, the empty place. The row now runs out of the frame, so nothing says it starts there; and the lantern is out of the frame, only its warm light left on the paper | It is an enlargement of a 480p frame: a little softer than the shots round it. Nothing else changes |
| **His answer cuts across her** | Twelve frames (half a second) come out at the cut from "I will put it to the Council." to "We gave you time once.": six from the end of her shot, six from the start of his, all with both mouths closed. 1.25 s now lie between her last word and his first | Half a second of her look after she speaks |

All eight phrases are heard in this version too. The scene's other shots are frame for frame those of cut v31.
