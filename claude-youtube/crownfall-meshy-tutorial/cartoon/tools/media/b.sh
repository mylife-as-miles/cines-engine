#!/usr/bin/env bash
# Team member B's media: stills, crops, thumbnails and waveforms from The Weight of Heaven for C05-C10.
# Run from the production folder (claude-youtube/making-of-cines-engine): bash tools/media/b.sh
# Everything lands in out/media/b/ (git-ignored). Free and local: ffmpeg, ImageMagick, pdftoppm. Nothing is generated.
set -euo pipefail
cd "$(dirname "$0")/../.."
F=../../ai-film/the-weight-of-heaven
O=out/media/b
mkdir -p "$O" "$O/takes" "$O/refs" "$O/wf"

# one frame of a video at a time (seconds), scaled to a width (default: the source's)
still() { # src t out [width]
  local vf="format=yuvj420p"; [ -n "${4:-}" ] && vf="scale=$4:-2:flags=lanczos,$vf"
  ffmpeg -v error -y -ss "$2" -i "$1" -frames:v 1 -vf "$vf" -q:v 2 "$3"
}
shrink() { convert "$1" -resize "$3" -quality 88 "$2"; }   # src out geometry

# ---- cut v32 (992x432, 2.39:1 matted): the frames the chapters show
V=$F/out/review/film_v32a_full.mp4
still $V 126.0 $O/v_underside.jpg     # the underside of Orison with its chain
still $V 182.0 $O/v_hallwide.jpg      # the hall, the warrants on the floor, the lamp
still $V 137.0 $O/v_vale.jpg          # Sarn Vale (vale green)
still $V 29.0  $O/v_seal.jpg          # her seal (seal red)
still $V 188.0 $O/v_lamp.jpg          # the shard and Karst's lamp (lamp amber)
still $V 291.0 $O/v_dusk.jpg          # the fleet in the dusk cloud (dusk amber)
still $V 87.5  $O/v_collar.jpg        # Serath and the gold collar
still $V 143.0 $O/v_yard.jpg          # the yard montage
still $V 301.0 $O/v_depth.jpg         # Q14 shot 3: a shoulder near the lens, the signalman, the far ship
still $V 5.0   $O/v_nave.jpg          # the cathedral nave

# ---- takes (992x432 Seedance; 2206x946 MAGI-2)
T=$F/out/takes
still $T/Q08A_t1.mp4 3.0 $O/q08a_t1.jpg        # the yard as written: the aide down on the ground
still $T/Q08B_t2.mp4 1.0 $O/q08b_t2.jpg
still $T/Q08A_t1.mp4 1.0 $O/q08a_t1_in.jpg     # first frame of the clip as it plays
still $T/Q15A_t1.mp4 3.0 $O/q15a.jpg 1600      # the "toy" wide
still $T/Q15A_t1.mp4 0.0 $O/q15a_in.jpg 1600
still $T/Q13C_t1.mp4 0.0 $O/q13c_first.jpg     # the gloved hand: first frame
still $T/Q13C_t1.mp4 4.95 $O/q13c_last.jpg     # and the last: the sheet, the dust, the lamp
still $T/Q14A_t1.mp4 4.9 $O/q14a_last.jpg 1600 # the gunports open (MAGI-2)
still $T/Q14A_t1.mp4 0.0 $O/q14a_first.jpg 1600
still $T/Q03A_t1.mp4 1.0 $O/q03a_t1.jpg        # the flat green shot (block-out attached)
still $F/refs/blockout/Q03A_blockout.mp4 1.0 $O/q03a_block.jpg 992
still $T/Q11H_t1.mp4 2.5 $O/q11h.jpg           # the hand alone, 5 s
still $T/Q11_t1.mp4 6.0 $O/q11.jpg             # the scene's take
still $T/Q01_t1.mp4 2.0 $O/q01.jpg             # the white cathedral (light above)
still $T/Q01_t1.mp4 0.5 $O/q01_in.jpg
still $F/out/review/cloud_test_before.mp4 0.0 $O/cloud_before.jpg
still $F/out/review/cloud_test_after.mp4 0.0 $O/cloud_after.jpg
still $F/out/review/cloud_test_after.mp4 2.0 $O/cloud_after2.jpg
still $F/out/review/Q14_animatic.mp4 2.0 $O/q14_animatic.jpg
still $F/out/review/film_so_far_with_Q15.mp4 317.0 $O/sofar_q15.jpg
still $F/out/review/film_so_far_with_Q15.mp4 312.4 $O/sofar_start.jpg
still $V 125.0 $O/v_125.jpg; still $V 135.0 $O/v_135.jpg; still $V 181.0 $O/v_181.jpg
# one middle frame of every take, small, for the reels and the take strips (36 takes)
for f in $T/*.mp4; do n=$(basename "$f" .mp4); d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f");
  still "$f" "$(python3 -c "print(round($d*0.5,2))")" "$O/takes/$n.jpg" 360; done

# ---- the stray man painted out (Q03A take 2, shot 5): the bottom row of the before/after board, split in two
B=$F/out/review/Q03A_t2_fixed_before_after.jpg
convert "$B" -crop 820x352+0+836 +repage -quality 90 $O/paint_before.jpg
convert "$B" -crop 820x352+830+836 +repage -quality 90 $O/paint_after.jpg

# ---- the visual bible (cover, "Light above, heavy below", "Villeneuve and Cameron") and the screenplay's first pages
pdftoppm -r 110 -f 1 -l 3 -jpeg -jpegopt quality=88 $F/design/source/The_Weight_of_Heaven_Visual_Bible_v1.pdf $O/bible
convert $O/bible-02.jpg -crop 860x155+40+50 +repage -quality 92 $O/bible-02_title.jpg   # its heading and its two lines (above the rule), enlarged on screen
pdftoppm -r 90 -f 1 -l 5 -jpeg -jpegopt quality=85 $F/design/source/The_Weight_of_Heaven_Screenplay_Draft3.pdf $O/script

# ---- reference sheets and boards, scaled for the screen (the committed originals are up to 3276 px wide)
for f in $F/refs/*.jpg; do shrink "$f" "$O/refs/$(basename "$f")" 420x; done          # the 64 locked references, thumbnails
for n in CHAR_C01_serath CHAR_C02_karst CHAR_C03_marl CHAR_C04_cassiel CHAR_C05_hierophant CHAR_C06_chancellor; do
  shrink $F/refs/$n.jpg $O/sheet_${n#CHAR_}.jpg 1400x; done
convert $F/refs/CHAR_C01_serath.jpg -crop 920x1536+1832+0 +repage -resize 900x -quality 90 $O/serath_face.jpg   # the three-quarter face panel
shrink $F/refs/candidates/C01_t1a.jpg $O/casting_serath.jpg 1400x
shrink $F/refs/candidates/P01_t1a.jpg $O/cand_bell_a.jpg 1100x
shrink $F/refs/candidates/P01_t1b.jpg $O/cand_bell_b.jpg 1100x
shrink $F/refs/PROP_P01_marriage-bell.jpg $O/bell_sheet.jpg 1600x
shrink $F/refs/crops/PROP_P01_marriage-bell_hero.jpg $O/bell_crop.jpg 900x
shrink $F/refs/ENV_E03_anvil-vale.jpg $O/vale_flat.jpg 1600x
shrink $F/refs/relit/ENV_E03_anvil-vale_low-light.jpg $O/vale_relit.jpg 1600x
shrink $F/refs/ENV_E01_cathedral.jpg $O/cathedral.jpg 1600x
shrink $F/refs/candidates/Q14A_plate_t1_shut.jpg $O/q14a_still.jpg 1600x
shrink $F/design/boards/Q14A_refs.jpg $O/q14a_refs.jpg 1400x
for r in 2 3 4 5; do shrink $F/out/BOARD_locations_round$r.jpg $O/loc_round$r.jpg 1500x1500; done
shrink $F/grade/look_board.jpg $O/look_board.jpg 2000x

# ---- waveforms: the 25 effects of cut v9 (made locally with Stable Audio and numpy), and one take's own sound
COLS=(E5675C EC9547 EDB549 6CC072 3A8594 7BAFE1 9C7BD8 D97BB0)
i=0
for n in $(python3 -c "import json;print(' '.join(json.load(open('$F/audio/sfx/v9/manifest.json'))['sounds']))"); do
  c=${COLS[$((i % 8))]}
  ffmpeg -v error -y -i $F/audio/sfx/v9/$n.flac -filter_complex "aformat=channel_layouts=mono,showwavespic=s=900x150:colors=0x$c:scale=sqrt" -frames:v 1 $O/wf/$n.png
  i=$((i + 1))
done
ffmpeg -v error -y -i $T/Q04_t1.mp4 -filter_complex "aformat=channel_layouts=mono,showwavespic=s=1600x220:colors=0xF2C37A:scale=sqrt" -frames:v 1 $O/wf/take_Q04.png
still $T/Q04_t1.mp4 6.0 $O/q04.jpg
# ---- the cloud test, round 2: the cloud bank behind the tower (x 370-590, y 60-330 of 992x432), 2.4 times its size, so the drift
#      past the still tower can be seen at all (C10); picture only, real time
for k in before after; do
  ffmpeg -v error -y -i $F/out/review/cloud_test_$k.mp4 -vf "crop=220:270:370:60,scale=520:638:flags=lanczos,format=yuv420p" -an -c:v libx264 -crf 16 $O/cloud_${k}_bank.mp4
  still $O/cloud_${k}_bank.mp4 0.0 $O/cloud_${k}_bank.jpg
done
echo "media b: done ($(find $O -type f | wc -l) files)"
