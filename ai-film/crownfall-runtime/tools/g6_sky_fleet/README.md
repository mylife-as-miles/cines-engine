# G6: a far-off fleet in the sky after 1:04

This is a free edit, made in code, on the author's notes of 13 December 2026: "This place the sky supposed to be filled with the ships... So from 01:04 downwards", then "go lighter and farther off" and "drift slowly downward". It changes G6's shots after the face: the shaking hand (take frames 409 to 527), the captain (528 to 588), the closed hand (589 to 636) and the banners (637 to 840).

- **The ships** are the main view and the side view of the sheet R15 (`out/refs/R15/R15_t1.png`), keyed off its grey ground into `ship_hero.png` and `ship_side.png`. Those images stay outside the repo. Each ship is darkened, hazed toward the sky colour behind it (the farther, the more), and blurred to the shot's focus: 3.5 px for the hands, 6 for the captain and 1 for the banners.
- **Layout:** for the hands, nine small ships just above the horizon fleet, four in a middle row and two higher. The captain gets five, far off. The banners get twelve small, five middle and three higher. There are no huge ships overhead. Each ship sinks 8% of its own width over its shot.
- **Camera:** `track_g6b.py` measured the moves. Only the hand shot moves: about a 4% push and a 31 px rise by its last frame. It is tracked on the horizon fleet's row, not the ground, which has parallax. The closed hand is the hand shot's framing at (1.0124, +19.2, −35.5) and holds still; the captain and the banners are locked off. The figures used are in `motion.json`.
- **Matte:** the ships go only where the picture is sky. Each frame is compared with a local sky model (a normalised blur of its bright pixels), so the hand, the men, the poles, the banners and the horizon fleet all stay in front.

Usage: `build_g6_ships.py out/takes/G/G6_t1.mp4 video.mp4 motion.json <folder with the two ship PNGs>`. Then copy G6's own sound back in with `ffmpeg -i video.mp4 -i out/takes/G/G6_t1.mp4 -map 0:v -map 1:a -c copy out/takes/G/G6_t1_ships.mp4`.
