#!/usr/bin/env bash
# Owner I (M01, chapter 26 "Motion graphics"): the stills its sequence shows, into out/media/i/ (git-ignored).
# Run from anywhere:  bash tools/media/i.sh
# Everything is drawn here, for free, by the repository's own code, read from git (nothing is checked out):
#   - the Motion Graphics template (.claude/skills/cines-engine/assets/gfx_template.html on origin/main) with its own example plan
#     (assets/plan_example.json: placeholder copy, "Product", "The tagline"; route stops like the ad's, but NOT the ad), rendered
#     by the skill's own renderer (scripts/canvas_render.js: headless Chromium through Playwright, frames piped to ffmpeg);
#   - the route map of the prize documentary's graphics lane (gfx/route.html on origin/ccr-1ecbd2a4-3qp65v, not merged), its
#     leg1 at 5 s: the Pacific, an arc from CHICAGO to HONG KONG, 9 DAYS. Nothing else of that film: it is about a real person, so
#     no name, no typetest.html, no photograph, footage or document composite is rendered, and none of the rejected serif boards.
# The template expects a fonts.css beside it; none is committed, so it renders with the browser's fallback sans (as measured in
# research/10 §5.2). The 84-second ad the method came from is not in the repository: nothing of it is made here.
# Needs git (origin/main and the prize branch fetched), node with playwright and its Chromium, ffmpeg, ImageMagick.
set -euo pipefail
cd "$(dirname "$0")/../.."
R=$(cd ../.. && pwd)                                     # the repository root, from the production folder
mkdir -p out/media/i; O=$(cd out/media/i && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FF="nice -n 10 ffmpeg -hide_banner -v error -y"
if [ -z "${NODE_PATH:-}" ]; then for d in /opt/node-tools/node_modules /usr/local/lib/node_modules_global; do [ -d "$d/playwright" ] && NODE_PATH=$d && break; done; fi
export NODE_PATH
GRAD="gradients=s=1920x1080:c0=0x1d3b4a:c1=0x0b1218:x0=0:y0=0:x1=1920:y1=1080:seed=1:duration=1,format=rgba"   # the research's test ground (a dark slate gradient)

# ---- the skill's template, example plan and renderer (origin/main)
git -C "$R" archive origin/main .claude/skills/cines-engine/assets/gfx_template.html .claude/skills/cines-engine/assets/plan_example.json \
  .claude/skills/cines-engine/scripts/canvas_render.js | tar -x -C "$T"
S="$T/.claude/skills/cines-engine"; RENDER="nice -n 10 node $S/scripts/canvas_render.js"

# C26_02 (and C26_06, C26_09, C26_15): the template's five modes at t = 3 s, each on a transparent 1920x1080 canvas
mkdir -p "$T/st"
$RENDER "$S/assets/gfx_template.html" stills "$T/st" supers:3 subs:3 title:3 endcard:3 notice:3 --plan "$S/assets/plan_example.json" > /dev/null 2>&1 || true
for m in supers subs title endcard notice; do [ -f "$T/st/${m}_3.png" ] || { echo "missing ${m}_3.png" >&2; exit 1; }; done
# each mode laid over the test ground, as the viewer sees it (1280 x 720)
for m in supers subs title endcard notice; do
  $FF -f lavfi -i "$GRAD" -i "$T/st/${m}_3.png" -filter_complex "[0][1]overlay=0:0,scale=1280:720:flags=lanczos,format=rgb24" -frames:v 1 "$T/m.png"
  convert "$T/m.png" -quality 92 "$O/i_mode_$m.jpg"
done
# supers and captions together (the clearest single picture of the studio): C26_15's phone check
$FF -f lavfi -i "$GRAD" -i "$T/st/supers_3.png" -i "$T/st/subs_3.png" \
  -filter_complex "[0][1]overlay=0:0[a];[a][2]overlay=0:0,scale=1280:720:flags=lanczos,format=rgb24" -frames:v 1 "$T/m.png"
convert "$T/m.png" -quality 92 "$O/i_comp.jpg"
# C26_06: two pieces of the rendered layers, cut out with their alpha: the super "Representative flowline" (its chip, top left)
# and the caption box (bottom centre), to lay on the drawn waveform
convert "$T/st/supers_3.png" -crop 540x96+88+64 +repage "$O/i_super_chip.png"
convert "$T/st/subs_3.png" -crop 1060x182+430+866 +repage "$O/i_caption.png"

# C26_07 and C26_08: the supers layer as a sequence with alpha (QuickTime RLE), 0 to 3 s, then every second frame (12 a second)
# as a 960 px PNG that keeps the alpha: the page drawn "at any moment" (the scrub) and laid over the ground (the overlay)
$RENDER "$S/assets/gfx_template.html" seq supers 0 3 "$T/supers.mov" --plan "$S/assets/plan_example.json" > /dev/null 2>&1 || true
[ -f "$T/supers.mov" ] || { echo "missing supers.mov" >&2; exit 1; }
rm -f "$O"/i_sup_*.png
$FF -i "$T/supers.mov" -vf "select=not(mod(n\,2)),scale=960:540:flags=lanczos,format=rgba" -fps_mode passthrough -start_number 0 "$O/i_sup_%02d.png"

# ---- C26_12: the prize documentary's route map (its own page, its own fonts and relief, from the branch), leg1 at 5 s
P=claude-youtube/prize-that-became-a-prison
git -C "$R" archive origin/ccr-1ecbd2a4-3qp65v "$P/gfx/route.html" "$P/design/gfx" "$P/gfx/fonts" | tar -x -C "$T"
mkdir -p "$T/route"
(cd "$T/$P" && $RENDER gfx/route.html stills "$T/route" leg1:5 > /dev/null 2>&1 || true)
[ -f "$T/route/leg1_5.png" ] || { echo "missing route leg1_5.png" >&2; exit 1; }
convert "$T/route/leg1_5.png" -resize 1280x -quality 92 "$O/i_route.jpg"

ls -l "$O" | awk 'NR>1{print $5, $9}'
