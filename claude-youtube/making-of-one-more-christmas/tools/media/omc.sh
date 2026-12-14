#!/usr/bin/env bash
# This film's stills for the explainer, into out/media/omc/ (git-ignored). Run from the production folder.
# Sources: the twelve clean sheets (ai-film/one-more-christmas/refs/clean, committed) and the renders in out/media/film/
# (git-ignored: the 90 s film and beat 1's cut before the recut, copied there from the film's out/ folder).
set -euo pipefail
F=../../ai-film/one-more-christmas
O=out/media/omc
mkdir -p "$O/sheets"
for p in "$F"/refs/clean/*.png; do
  ffmpeg -v error -y -i "$p" -vf scale=1280:-2 -q:v 3 "$O/sheets/$(basename "$p" .png).jpg"
done
FULL=out/media/film/OMC_full_90s.mp4
OLD=out/media/film/OMC_beat1_before_recut.mp4
shot() { ffmpeg -v error -y -ss "$2" -i "$1" -frames:v 1 -q:v 2 "$O/$3.jpg"; }
shot $FULL 13.8 f_bakery          # beat 1: the bakery (from 13.0 s): the baker, the empty platter, the picture card
shot $FULL 21.0 f_face_glass      # beat 1: his face at the glass
shot $FULL 44.5 f_gate_facing     # beat 1: the held last frame (43.67 s on): he faces us, the officer points to the hall
shot $FULL 84.0 f_window          # beat 2: the golden window in the snow
shot $OLD 44.6 f_old_ending       # beat 1 before the recut: he turns to the gate
shot $FULL 35.3 f_gift           # beat 1: the gift handed back on the hall steps (cold open)
shot $FULL 75.3 f_seated         # beat 2: seated beside the child (cold open)
echo "stills in $O"
