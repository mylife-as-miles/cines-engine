#!/usr/bin/env bash
# Stills for C06 (Takes in CapCut) and C07 (The edit, and the review), into out/media/omc/c06_07/ (git-ignored).
# Run from the production folder. Sources: the renders in out/media/film/ (git-ignored copies of the film's out/ folder).
# Frame numbers are at 24 fps. The mapping between the cut before the recut (OLD, the joined, colour-fixed cut) and the
# final beat 1 (the first 45.125 s of FULL) follows ../../ai-film/one-more-christmas/tools/recut_beat1.sh:
#   OLD 0-311 = FULL 0-311; OLD 336-427 (the bakery) = FULL 312-403, cropped 1200x675 at (380,160) and scaled up;
#   OLD 428-463 (the platter) = FULL 404-439, then held 24 frames; OLD 464-1048 = FULL 464-1048, with the gate shot
#   (679-804) cropped 1280x720 at (160,200); FULL holds frame 1048 to 1082. OLD's last frame is 1082.
set -euo pipefail
O=out/media/omc/c06_07
mkdir -p "$O"
M=out/media/film
FULL=$M/OMC_full_90s.mp4
OLD=$M/OMC_beat1_before_recut.mp4
# one frame by its number (exact), 1280 px wide
fr() { ffmpeg -v error -y -i "$1" -vf "select=eq(n\,$2),scale=1280:-2" -vframes 1 -q:v 2 "$O/$3.jpg"; }
# a small frame by time, 320 px wide (for the film strips)
th() { ffmpeg -v error -y -ss "$2" -i "$1" -frames:v 1 -vf scale=320:-2 -q:v 3 "$O/$3.jpg"; }

# C06: the first frame of beat 1's clip 1 as it came back (the take plays on the monitor from 0.5 s)
fr $M/B1_clip1_raw.mp4 12 c_b1a_in
# C06: the film strips, a frame every 2 s (at 1, 3, 5 ... s) of each raw clip
for i in $(seq 0 11); do th $M/B1_clip1_raw.mp4 $((2 * i + 1)) "c_t_b1a_$i"; done   # beat 1 clip 1, 24.06 s
for i in $(seq 0 10); do th $M/B1_clip2_raw.mp4 $((2 * i + 1)) "c_t_b1b_$i"; done   # beat 1 clip 2, 21.04 s
for i in $(seq 0 10); do th $M/B2_clip1_raw.mp4 $((2 * i + 1)) "c_t_b2a_$i"; done   # beat 2 clip 1, 22.08 s
for i in $(seq 0 11); do th $M/B2_clip2_raw.mp4 $((2 * i + 1)) "c_t_b2b_$i"; done   # beat 2 clip 2, 23.07 s

# C07: the join (beat 1's clip 1, last frame 576; clip 2, first frame)
fr $M/B1_clip1_raw.mp4 576 c_join_a
fr $M/B1_clip2_raw.mp4 0 c_join_b
# C07: the police glow at 6.5 s of beat 1 (frame 156): the raw clip (pink), then the final film (red)
fr $M/B1_clip1_raw.mp4 156 c_pink
fr $FULL 156 c_red
# C07: the old ending: the clip's first frame as played (42.4167 s = frame 1018) and the cut's last frame (1082)
fr $OLD 1018 c_old_in
fr $OLD 1082 c_old_last
# C07: the held frame 1048 (he faces us, the officer gestures); and the recut as played into it (42.75 s = frame 1026)
fr $OLD 1048 c_f1048
fr $FULL 1026 c_full_in
# C07: the push-ins, before (OLD) and after (FULL): the bakery (OLD 380 = FULL 356), the gate (frame 740 in both)
fr $OLD 380 c_bak_wide
fr $FULL 356 c_bak_push
fr $OLD 740 c_gate_wide
fr $FULL 740 c_gate_push
# C07: the platter insert (FULL 420, inside the held insert)
fr $FULL 420 c_platter
echo "stills in $O"
