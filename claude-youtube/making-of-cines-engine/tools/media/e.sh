#!/usr/bin/env bash
# Team member E's media for B01 (the added chapter "A documentary built in Blender": how The Prize That Became a Prison is
# made). Every picture is read from git, from the film's own branch (never checked out), into out/media/e/ (git-ignored).
# Run from anywhere: bash tools/media/e.sh      Needs git (the branch fetched) and ffmpeg.
# Only the film's own Blender frames, sheets and boards are taken: statues, sets and props rendered by the production.
# Nothing here generates, calls a paid service or installs Blender.
set -euo pipefail
cd "$(dirname "$0")/../.."
REF=origin/ccr-1ecbd2a4-3qp65v                       # the film's branch (tip 47a49e82, 30 Nov 2026); not merged into main
P=claude-youtube/prize-that-became-a-prison          # the film's folder on that branch
O=out/media/e; mkdir -p "$O"
FF="ffmpeg -hide_banner -v error -y"
# one file out of git, as committed: pull <path under P> <name in out/media/e>
pull() { git show "$REF:$P/$1" > "$O/$2"; }

# C22_02, C22_04, C22_17: the check-in hall, one lit desk in a dark hall (1920x1080, the film's grade)
pull frames/graded/checkin_hall/wide.jpg e_checkin_wide.jpg
# C22_04 step 1: the same hall straight out of Blender, the first test render (960x540, noisy, ungraded)
pull frames/raw/checkin_hall/wide.png e_checkin_raw.png
# C22_02: the airport contact sheet (2448x1120: tiles 480x270 on a 488x278 grid from 8,8; its fifth column is empty, so
# the sheet is cropped to its four filled columns)
pull frames/sheets/1_airport.jpg e_sheet_airport_full.jpg
$FF -i "$O/e_sheet_airport_full.jpg" -vf "crop=1960:1120:0:0" -q:v 2 "$O/e_sheet_airport.jpg"
# C22_05, C22_11: the detention corridor (1280x720), with the film's grade and straight out of Blender (the raw PNG)
pull frames/graded/detention_corridor/corridor.jpg e_corridor.jpg
pull frames/raw/detention_corridor/corridor.png e_corridor_raw.png
# C22_06: the ten statues in a row, in rest pose (2400x820)
pull frames/cast_lineup_graded.jpg e_lineup.jpg
# C22_07: three statues at a steel table (1280x720); a wet street where every sign is a blank glowing panel (1280x720)
pull frames/graded/inspection_room/two_shot.jpg e_two_shot.jpg
pull frames/graded/hongkong_street/wide.jpg e_street.jpg
# C22_08: the three Tripo handbags lit by the film (2560x1440 in git; brought to the video's own width)
pull frames/graded/inspection_room/handbags.jpg e_handbags_full.jpg
$FF -i "$O/e_handbags_full.jpg" -vf "scale=1920:1080:flags=lanczos" -q:v 2 "$O/e_handbags.jpg"
# C22_10: one set seen by four of its cameras (the board is one strip, 1920x270: four frames of 480x270)
pull design/boards/latest_checkin_hall.jpg e_board_checkin.jpg
# C22_14: the arrest contact sheet cut into its frames (2448x1676, the same 488x278 grid): tile <col> <row> <name>
pull frames/sheets/3_arrest.jpg e_sheet_arrest.jpg
tile() { $FF -i "$O/e_sheet_arrest.jpg" -vf "crop=480:270:$((8 + 488 * $1)):$((8 + 278 * $2))" -q:v 2 "$O/$3"; }
tile 1 0 e_arrest_1.jpg      # the inspection room, wide: the steel table and the scanner
tile 4 0 e_arrest_2.jpg      # the three handbags on the table
tile 0 2 e_arrest_3.jpg      # the room from high up, three statues at the table

rm -f "$O/e_sheet_airport_full.jpg" "$O/e_handbags_full.jpg"
ls -la "$O"
