#!/bin/bash
# tstills.sh ID frames [res] [spp]  -> out/anim_moves/test/ID_sheet.jpg
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
S=$WORK
id=$1; fr=$2; res=${3:-640x360}; spp=${4:-16}
rm -rf out/anim_moves/test/$id out/anim_moves/test/${id}_g
flock /tmp/cines_render.lock $S/bpyenv/bin/python -I scenes/anim_tests/render.py --blend out/anim_moves/blend/$id.blend --out out/anim_moves/test/$id --frames $fr --res $res --samples $spp 2>&1 | grep -E "RENDER done|rror"
python3 scenes/anim_moves/preview.py stills out/anim_moves/test/$id out/anim_moves/test/${id}_g > /dev/null
python3 - "$id" <<'PY'
import sys, os
from PIL import Image
d = f"out/anim_moves/test/{sys.argv[1]}_g"
ims = [Image.open(os.path.join(d, f)) for f in sorted(os.listdir(d))]
w, h = ims[0].size
s = Image.new("RGB", (w, (h + 4) * len(ims)))
for i, im in enumerate(ims):
    s.paste(im, (0, i * (h + 4)))
s.save(f"out/anim_moves/test/{sys.argv[1]}_sheet.jpg")
PY
