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
