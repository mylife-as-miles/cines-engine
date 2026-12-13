# The foggy, grainy grade (free edit)

The author, on v7: "Can you color grade all of them to look foggy and grain like 00:11 to 00:14". 0:11.0 to 0:14.96 is G3 (film frames 264 to 358). `grade.py` grades every other frame to that look, and leaves G3 and the black and title card (frame 1932 to the end) untouched.

`python3 grade.py IN.mp4 OUT_video.mp4 [START_S DUR_S]` grades a whole cut (video only; mux the cut's audio back with `-c copy`), or a piece of it with the film's frame numbers kept. Every run is identical: each frame's grain is seeded from (2026, frame number). libx264, preset slow, tune grain, crf 16, BT.709. The rgb24 pipes use `flags=accurate_rnd+full_chroma_int` with explicit BT.709 matrices: without them a round trip darkened every frame by about 1.2 levels.

The steps, in order (the parameters are in `P` at the top of the script):

1. A slight softening (sigma 1.3) and a mist layer (sigma 6, 0.18).
2. Diffusion: the frame mixed with a wide blur of itself (sigma 30; 0.20 at night, 0.18 at dawn).
3. A fog veil: blacks lifted and tinted, whites lowered. Night (before frame 1063, 44.29 s): black (22, 29, 39), blue-grey, white 0.86, gamma 0.90. Dawn: black (37, 34, 32), warm grey, white 0.90.
4. Desaturation: 10% at night, 4% at dawn, so the green and the crimson stay.
5. A glow round lights: above 0.68, sigma 16, gain 0.38.
6. Grain: coarse clumps of 2 to 3 px (2.7) over a little fine grain (1.2), a soft mottle at about 1/12 size (1.3) and a little chroma, weighted toward the mid-tones.
7. The burned-in subtitle "Burn the sky!" (frames 1866 to 1915) is laid back over the grade so it stays crisp and white.

KEEP, DAWN, SUB and SUB_BOX are frame numbers and pixel positions in the 1,998-frame cut (v7 and v8). Change them if the cut changes.

Measured (luma percentiles 0.5/5/50/95/99.5, saturation): G3 at 12.5 s is 28/35/65/105/149, 0.34. The graded night shots land inside G3's ranges (29-35/33-48/46-76/86-120/102-163, 0.17-0.36). Dawn stays bright and warm on purpose, with lifted blacks and less contrast and colour. The graded shots are grainier than G3 itself, which reads as grainy mostly from its haze and mottling; the grain was kept visible because the author asked for grain.

## grade2.py: fog only in the fight, lighter grain, one film (v9)

The author, on v8: "It is too foggy and I want to change it. So I want it to only be during the fight, during that first scene when they collide, and the other part when they are running out ... So to be the fogginess and reduce the grain ... I want the whole videos to seem similar ... The other part, then you should just improve and work on the color grading and everything." `grade.py` stays as v8 was made; `grade2.py` is the new grade, with the same command line, pipes, encode, KEEP and subtitle restore.

- **FOG** lists the whole shots that keep the fog (a touch lighter than v8: softening 1.0, mist 0.14, diffusion 0.16, veil black (20, 26, 34), white 0.90, glow 0.66/0.30). It starts as `[(120, 263), (359, 501)]`, the armies colliding (0:05 to 0:11) and the soldiers running at the camera (0:15 to 0:21), either side of G3; add `(788, 907)` for the people running out through the arch (0:33 to 0:38).
- **Every other graded shot** gets a clean film grade with no fog. At start the script measures each shot in SHOTS on three frames of the input and pulls its black, mid, white, grey balance and saturation toward its section's target: night (black (5, 8, 11), mid 40, white 180, a cool grey) and dawn (black (6, 7, 9), mid 86, white 216, a warm low sun). Then a gentle logistic S-curve with a soft roll-off above each shot's white, and saturation by hue from the Visual Bible: blood red and Solforiz's green keep theirs, fire and skin 0.92, everything else 0.80.
- **Grain** is the same on every graded frame and about 0.4 of v8's (fine 1 px and 2 px luminance grain, a little colour grain, no slow mottle).

SHOTS, FOG, DAWN, SUB and SUB_BOX are frame numbers in the 1,998-frame cut.

## grade3.py: lighter fog, the yellow subtitle (v11)

The author, on v10: "Make it lighter..." (the fog) and "change the burn the sky to yellow subtitle". `grade3.py` is grade2 with the fog at about half (softening 0.6, mist 0.07, diffusion 0.08, veil black (12, 16, 22), white 0.94, glow 0.20) and the subtitle laid on after the grade: the cut is made with `make_cut.py --no-subtitle`, and `SUB_PNG=<png> grade3.py IN OUT` composites the PNG on the frames where make_cut's overlay would sit (78.05 to 79.55 s), so the letters keep their colour and take no grain. The PNG is make_cut's `subtitle_png(path, 1920, 816, (245, 205, 66))`, a warm yellow; `make_cut.py --sub-rgb 245,205,66` burns the same subtitle directly.
