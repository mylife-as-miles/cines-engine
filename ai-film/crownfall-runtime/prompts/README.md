# The prompts, in the order they are made

| Step | File | Model and settings | Credits (quoted) |
| --- | --- | --- | --- |
| R01 | `refs/R01_cael_identity.md` | gpt_image_2_6, high, 2k, 2:3 | 2 |
| R02 | `refs/R02_liora_identity.md` (green sash) | gpt_image_2_6, high, 2k, 2:3 | 2 |
| R03 | `refs/R03_boy_identity.md` | gpt_image_2_6, high, 2k, 2:3 | 2 |
| R04 | `refs/R04_captain_and_standard_bearer.md` | gpt_image_2_6, high, 2k, 4:3 | 2 |
| R05 | `refs/R05_solforiz_and_the_crown.md` (green banners) | cinematic_studio_2_5, 2k, 21:9 | 2 |
| R06 | `refs/R06_forecourt_stair_arch.md` (amber lantern, green flag) | cinematic_studio_2_5, 2k, 21:9 | 2 |
| R07 | `refs/R07_the_first_ship.md` | gpt_image_2_6, high, 2k, 16:9 | 2 |
| R08 | `refs/R08_cael_sheet.md` (R01 attached) | gpt_image_2_6, high, 2k, 16:9 | 2 |
| R09 | `refs/R09_liora_sheet.md` (R02 attached) | gpt_image_2_6, high, 2k, 16:9 | 2 |
| TX | `TX_the-clash.md` (the war from above, at night; made, passes) | happy_wan, 8 s, 480p, 21:9, sound on | 8 |
| TX2 | `TX2_witness-experience-understand.md` (five shots at night, from the author's notes on TX) | happy_wan, 21 s, 480p, 21:9, sound on | 21 (42 at 720p) |
| G1 | `G1_B1-1_cael-alone.md` (film 0:00–0:05; two stills) | happy_wan, 5 s, 720p, 21:9, sound on | 10 |
| G2 | `G2_B1-2_the-war-from-above.md` (film 0:05–0:11; the author's video of two armies closing, first 3 s, and two stills) | happy_wan, 6 s, 720p, 21:9, sound on | 12 |
| G3 | `G3_B1-3_into-the-war.md` (film 0:11–0:15; the author's effects reel, first 5 s, and one still) | happy_wan, 5 s, 720p, 21:9, sound on | 10 |
| G4 | `G4_B1-4-8_the-war-from-the-ground.md` (film 0:15–0:44; five shots in one take; seven stills) | happy_wan, 30 s, 720p, 21:9, sound on | 60 |
| G5 | `G5_B2-2_the-ruin-then-the-world.md` (film 0:50–1:00; the author's third video, 3.05–6.0 s turned upright, and two stills) | happy_wan, 10 s, 720p, 21:9, sound on | 20 |
| G6 | `G6_B2_the-fleet.md` (film 0:44–0:50 and 1:00–1:26.5; seven shots in one take, the three lines; seven stills) | happy_wan, 35 s, 720p, 21:9, sound on | 70 |

First pass: 206 credits at 720p, 116 at 480p, from a balance of 613.58. No 1080p (the author's rule). Every generation is filed in the author's Higgsfield project Runtime Hackathon. Quotes are not always what the balance falls by; each run is checked against the balance after it.

The music is not generated here: it is the author's song, cut to the film's clock by `../tools/make_music.py`.

## The fourth plan: six generations (12 December, 22:00 UTC)

The author asked for B1-1, B1-2, B1-3 and B2-2 to be generated on their own, three of them with a video of theirs as the reference for camera and motion, and changed B2-2 to the ruined kingdom followed by the world from orbit with the ships arriving. The two 45 s beat prompts moved to `archive/` as they stood; `../tools/build_shot_prompts.py` writes the four single-shot prompts and derives the two longer takes (G4, G6) from the archived beats, dropping the shots now made on their own and moving the times. Edit the script, not the `G*.md` files.

The six were quoted with their exact prompts on 12 December at 22:20 UTC: 182 credits at 720p, from a balance of 543.58. None has run. The three video references are other artists' clips: they are given to the model for camera and motion only, with makers' handles blurred out, and are not in the repository.
