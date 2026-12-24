# Build the basement set

*Helper report, 2026-12-22 03:44 UTC*

The phone_close_signal preview is queued with your exact command. It was 22nd in line at 12:07 UTC and will come out as /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/basement_room/c3_phone_close_signal.png (+ _graded).

**Angle differs from your last note**
- I did not use the `phone` camera's angle. It looks down at 68°, and with the glass at 40–45 % of the width the phone would be taller than the frame.
- I kept the low angle from your first phone_close note: 37° down, phone turned 26° with its top away to the left.
- The glass is 40 % of the picture width, its middle at 50 % across and 62 % down.

**To look now instead of waiting**

My own graded tests at 640x360. Their key lamp is about 5 % brighter than in the queued version, and `dark` was made before the glass-corner fix below. All are in $WORK/bsmt/:
- t_phone_close_dark_full_g.png
- t_phone_close_on_full_g.png
- t_phone_close_signal_full_g.png
- t_phone_close_signal_crop.50_.60.png (weave at the final's 2560 scale)

**Match between the states**
- All three use one build, seed and camera, and their corners are identical. In my tests, on and signal line up with no pixel shift.
- The light on the wool matches the plates you are already using. At 1–2 cm from the phone the added red light is 0.248 against 0.258 for signal, and 0.094 against 0.093 for on.
- The wool is modelled yarn by yarn for these cameras, so the weave holds up close.

**Queue place:** I took the entry out twice to fix faults my tests showed: wool too dark, and square glass corners sticking out past the phone's round body. That put it behind the relay_void previews. To move it up, add it again with -1.

**Not tested:** a full 2560x1440 frame, so I don't know its memory use. My small tests peaked at 2.0 GB without the figure loaded.

**Also done**
- I checked color_call_wide with her head enlarged: only the back of her hair above the hood, no facial feature. Mean 47, p90 89, p99 159.
- I deleted my old previews c1_call and c1_wall.
- basement_room.py, basement_room_mats.py and basement_room_close.py have changed since your last commit.

On your go I queue the three finals with the command you gave.
