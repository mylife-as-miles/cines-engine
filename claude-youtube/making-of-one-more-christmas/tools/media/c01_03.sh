#!/usr/bin/env bash
# Stills for C01 (the hook), C02 (the brief) and C03 (from 3D to 2D), into out/media/omc/c01_03/ (git-ignored).
# Run from anywhere: bash tools/media/c01_03.sh. Needs ffmpeg, ImageMagick convert and pdftoppm (poppler).
# Sources, all local: the 90 s film and beat 1 before the recut (out/media/film/, git-ignored renders), the contest trailer
# (ai-film/one-more-christmas/source/trailer.mp4, never committed; 3D, 30.04 s), the trailer hand-off frame the film's intake cut
# (source/frames/handoff_f708_29.50s_snow_cloud.png), the twelve clean sheets (refs/clean/, committed) and the author's bible PDF
# (design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf). Nothing generated, nothing downloaded.
set -euo pipefail
cd "$(dirname "$0")/../.."
F=../../ai-film/one-more-christmas
O=out/media/omc/c01_03; mkdir -p "$O"
FULL=out/media/film/OMC_full_90s.mp4
OLD=out/media/film/OMC_beat1_before_recut.mp4
TR=$F/source/trailer.mp4
shot() { ffmpeg -v error -y -i "$1" -ss "$2" -frames:v 1 -vf scale=1280:-2 -q:v 2 "$O/$3.jpg"; }

# C01: beat 1 before the recut, the last 3.2 s on the monitor: him facing us (42.0 s), then his back to us at the gate (45.08 s, the last frame)
shot $OLD 42.0 old_42
shot $OLD 45.08 old_last
# C02: the trailer's last seconds on the monitor: the officers (22.5 s, the clip's first frame) to the snow cloud (its last frame)
shot $TR 22.5 tr_2250
ffmpeg -v error -y -i "$F/source/frames/last12_f720_30.00s.png" -vf scale=1280:-2 -q:v 2 "$O/tr_last.jpg"
# C03: the trailer into the cloud (28.5 s), the hand-off frame (29.50 s, f708); the hot-pink police glow on the snow (24.5 s)
shot $TR 28.5 tr_2850
ffmpeg -v error -y -i "$F/source/frames/handoff_f708_29.50s_snow_cloud.png" -vf scale=1280:-2 -q:v 2 "$O/tr_2950.jpg"
shot $TR 24.5 tr_pink
# C03: the film's first 2D frames (painted snow strokes over the street: 0.0 s, 0.5 s) and its police red on the snow (beat 1, 26.1 s)
shot $FULL 0.0 fm_0000
shot $FULL 0.5 fm_0050
shot $FULL 26.1 fm_red

# C03: crops of the clean sheets at their full 2688 x 1520 (squares, 600 px): the line (C01's first close-up face), flat colour with
# one shadow tone (C01's 3/4 view, the chest and arm), a painted background (E01, the street, the cart and the houses)
crop() { convert "$F/refs/clean/$1.png" -crop "$2" +repage -resize 600x600 -quality 90 "$O/$3.jpg"; }
crop C01_gingerbread_sheet 440x440+1515+262 crop_line
crop C01_gingerbread_sheet 400x400+500+480 crop_flat
crop E01_village-side-street 1000x1000+700+300 crop_bg

# C02: the bible's text pages (the screenplay, 3-5; the brief, 2, whose two pictures are trailer frames; the feel, the edit map and
# the checks, 9-11) as page prints, and page 2's top (title, logline, dramatic question) at 200 dpi for the lit logline
PDF=$F/design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf
T=$(mktemp -d)
pdftoppm -r 100 -jpeg -jpegopt quality=88 "$PDF" "$T/p"
for n in 02 03 04 05 09 10 11; do cp "$T/p-$n.jpg" "$O/bible_p$n.jpg"; done
pdftoppm -r 200 -f 2 -l 2 -png "$PDF" "$T/hi"
convert "$T/hi-02.png" -crop 1654x900+0+0 +repage -quality 90 "$O/bible_p02_top.jpg"
rm -rf "$T"
echo "stills in $O: $(ls "$O" | wc -l)"
