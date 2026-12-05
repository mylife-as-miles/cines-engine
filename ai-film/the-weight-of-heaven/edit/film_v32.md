# The film so far, cut v32: the fleet comes down, played whole

Made on 29 November 2026, after the author's "Make shot 3 (Recommended)" and "Package Q15 after the Q14 cut". Editing only: the cut itself generated nothing. **The author has not judged this cut, nor yet the takes of Q14's shots 3, 4 and 5, and has not chosen between the two ways the strings are laid in the hall (cut v30, A or B), so this cut exists both ways.**

7,564 frames, 315.17 s (5:15.2) · built by `tools/combine_film_v32.py` · edit list `edit/film_v32.edl.json`

| File | What |
| --- | --- |
| `out/review/film_v32a.mp4` · a smaller copy: `film_v32a_full.mp4` | The whole film, music as cut v30 A: the strings enter on her hand on the shard (3:21) |
| `out/review/film_v32b.mp4` | The whole film, music as cut v30 B: the strings carry the whole hall from 2:34 |
| `out/review/Q14_scene.mp4` | The new scene alone, as it stands in v32a, from the gloved hand before it (32.1 s) |
| `out/edits/Q14_effects.wav` | The scene's made sound alone, without the strings |

Cut v31 is not changed.

## What it is

Cut v31's picture, frame for frame (its stream is copied), to its end: her gloved hand takes the shard, and a ring of dust is left on the sheet by the lamp. A straight cut, then Q14's five shots, each whole, in the scene's order:

| Film time | Picture | From |
| --- | --- | --- |
| 4:48.1 | The fleet comes down over the armies and the Weir (6.4 s) | take Q14B, its two small ships painted out |
| 4:54.5 | One hull: its ten gunports open, bow to stern (5.4 s) | take Q14A, its sky moved |
| 4:59.9 | Past an officer's shoulder, a sailor chalks down the flagship's lamp: a flash, a stroke; a flash, a stroke (5.4 s) | take Q14E, the lamp laid in |
| 5:05.3 | Two young gunners at an open port; one leans in to look at the ground (4.4 s) | take Q14C, as it came |
| 5:09.8 – 5:15.2 | Five of the armies from behind; the hull comes lower; one after another they look up (5.4 s) | take Q14D, as it came |

MAGI-2's takes are 25 frames a second: every frame is shown, at the film's 24 a second, so nothing is dropped and each runs 4 % longer. Scaled to the film's height, the sides trimmed, the film's matte on them. No shot is shortened, slowed further, re-framed or graded. No word is spoken in the scene.

## Sound

- Before 4:46.5 each version is cut v31's own sound (A or B), to the sample.
- **The takes' own sound is not used, with one exception, the chalk.** Everything else heard in the scene but the strings is made here: the film's own sounds (`audio/sfx`: the two winds, cloth, rope, the cutter's timber) and five made for this scene with local Stable Audio (`tools/sfx_q14.py` -> `audio/sfx/q14`, record `made.json`): three takes of a gunport lid, the hull's timber, a rank's gear. **The chalk is the take's own sound, on the author's word** (29 November: "Use the take's own chalk sound"): half a second of take Q14E's sound at each stroke, where the take has it, 9 dB down.
- The plain (shots 1 and 5): the vale's wind; the armies' gear; the fleet's timber, far and low in shot 1, close overhead in shot 5. The ports: the wind at altitude, the hull's timber, and one lid for each of the ten ports at the moment it opens in the take (measured), bow to stern, left to right, three different lids in turn. The signal: the wind, cloth as his hand rises, the take's own chalk at each stroke he makes. The gun deck: the wind heard through the port, timber and rope, cloth as he leans. Each shot's sound stops at its cut.
- The strings do not go out where cut v31 ended. They carry on at the level they have where nobody speaks and something is seen, come up 3 dB as the fleet comes down, and go out over the last second and a half of the film as it stands.

## Checked

- 7,564 frames in both films; the frames either side of each of the five new cuts looked at; the matte is on all of them.
- Both films are cut v31's sound to the sample before 4:46.5 (largest difference 0.0). Across the old ending the strings hold their level (no dip where cut v31 took them out). No click at any cut (largest sample step 0.03). Peak -1.9 dBFS, which is the film's own, earlier; the scene's loudest sample is -5.9 dBFS.
- What earshot's ear model hears in the made sound alone, without the strings (a forced choice; a fail is evidence for a person's ears, not a veto):

| Stretch | Heard as | |
| --- | --- | --- |
| A single lid, in its place in the ports shot | "a heavy wooden hatch or door thudding open" (82 % of the choice) | pass |
| The ten lids in a row | "footsteps" (52 %) before "heavy wooden doors banging open one after another" (5 %) | **fail**: a row of knocks is footsteps to it. With the picture each knock is on a lid |
| The gun deck | "a wooden ship creaking" (96 %) | pass |
| The armies under the hull | "a large wooden ship creaking in the wind" (97 %) | pass |
| The two winds, each alone | its own first words for both: "a gust of wind rushing past" | read as wind |
| The chalk, the take's own, at the second stroke | "chalk scraping on a blackboard" (86 to 94 % of the choice, by how the stretch is cut) | pass |
| The chalk, the take's own, at the first stroke | chalk ahead (34 %) of "a zipper" (25 %), without a clear margin; its own first words: "a quick swipe", "a metal scrape" | **fail**, narrowly |

- **The chalk.** No local source gave a stroke of chalk that the ear model could tell from other dry scrapes (four Stable Audio takes heard as a zipper; two more, of "writing on a chalkboard", lost to a pencil or to sandpaper; four computed scrapes heard as a match or a zipper; earshot's own design heard as sandpaper). The first build of this cut used that last one, and **laid its first stroke 0.7 s early**: I had timed the first stroke by the first white seen on the slate, which was the chalk stick itself, not the stroke. The take's own sound shows where the strokes are drawn (2.0 to 2.3 s and 3.8 to 4.1 s of the take), and the frames agree (the first stroke is drawn in frames 51 to 56). The cut as it stands has the take's own sound at both, in time by construction.
- Not done: I have not heard the cut (I cannot), and no listener other than the ear model has.

## Open, for the author

- The takes of shots 3, 4 and 5, and this cut.
- Shot 5: from about 3 s the hull's keel is behind the spear points; it can be mended in the take's frames, free.
- Which of the two ways the strings are laid in the hall (A or B).
