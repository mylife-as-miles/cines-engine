#!/usr/bin/env bash
# Stills for C04 "Twelve reference sheets" and C05 "The prompt", into out/media/omc/c04_05/ (git-ignored). Run from the
# production folder. Sources (read only): the film's sheets in ../../ai-film/one-more-christmas/refs/ (the line-up as the model
# drew it, and the clean copies), its board of the twelve, and one trailer frame from its source/frames/ (the trailer's pink wash).
# Nothing is generated: every picture here is a scale, a crop or a cut-out of a file that already exists.
set -euo pipefail
F=../../ai-film/one-more-christmas
O=out/media/omc/c04_05
mkdir -p "$O"
jpg() { convert "$1" "${@:3}" -quality 90 "$O/$2.jpg"; }

# C04 · the line-up: as drawn (guide lines and all) and as pasted back to size, both at 1920 wide
jpg "$F/refs/C00_lineup_drawn.png" lineup_drawn -resize 1920x
jpg "$F/refs/clean/C00_lineup.png" lineup_clean -resize 1920x

# C04 · the four figures cut out of the clean line-up (native 2688 px scale), the paper made transparent from the corners and from a seed between the legs (closed off by the shadow).
# Boxes measured on refs/clean/C00_lineup.png (paper 214,202,188; everything further than 28 from it): officer 200,556-568,1339;
# Gingerbread 770,430-1284,1343; child 1484,888-1775,1338; father 1975,448-2489,1341. Each crop keeps 12 px of paper round it.
cut() {   # name x0 y0 x1 y1 seed_x seed_y (a seed between the legs, in crop px)
  local x=$(( $2 - 12 )) y=$(( $3 - 12 )) w=$(( $4 - $2 + 25 )) h=$(( $5 - $3 + 25 ))
  convert "$F/refs/clean/C00_lineup.png" -crop "${w}x${h}+${x}+${y}" +repage -alpha set -fuzz 6% -fill none \
    -draw "color 0,0 floodfill" -draw "color $((w-1)),0 floodfill" -draw "color 0,$((h-1)) floodfill" -draw "color $((w-1)),$((h-1)) floodfill" -draw "color $6,$7 floodfill" \
    "$O/fig_$1.png"
}
cut officer 200 556 568 1339 216 671
cut gb 770 430 1284 1343 270 840
cut child 1484 888 1775 1338 135 402
cut father 1975 448 2489 1341 268 775

# C04 · the gate and hall sheet at full size (the shot zooms from the whole sheet to its four steps)
jpg "$F/refs/clean/E03_gate-and-hall-exterior.png" e03_full

# C05 · Gingerbread's front view from C01 (its locks: three buttons, mitten hands and feet, the mouth line)
jpg "$F/refs/clean/C01_gingerbread_sheet.png" c01_front -crop 476x840+28+330 +repage
# C05 · the officers' close-up from C02 (the scowl the sheet drew in every drawing)
jpg "$F/refs/clean/C02_reindeer-officers_sheet.png" c02_scowl -crop 620x620+2030+760 +repage
# C05 · the trailer's pink wash (trailer frame 573, 23.88 s: the four officers under the pink glow)
jpg "$F/source/frames/shot03_mid_f573_23.88s_four_officers_run_to_camera.png" trailer_pink -resize 1280x

ls -la "$O"
