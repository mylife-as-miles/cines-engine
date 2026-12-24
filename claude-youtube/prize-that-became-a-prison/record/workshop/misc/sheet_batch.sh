#!/bin/bash
# sheet_batch.sh out.jpg name:size:axis ...   (renders each prop alone, then tiles them 4 across)
OUT=$1; shift
cd "$(dirname "$0")"
names=()
for spec in "$@"; do
  IFS=: read n s a <<< "$spec"
  [ -f /home/user/cines-engine/claude-youtube/noir-kit/assets/props/$n.glb ] || { echo "missing $n"; continue; }
  bpyenv/bin/python -I sheet.py -- $n $s $a sheet_$n.png 2>&1 | grep -E "DIMS|Error"
  names+=("$n")
done
python3 - "$OUT" "${names[@]}" <<'PY'
import sys
from PIL import Image, ImageDraw
out, names = sys.argv[1], sys.argv[2:]
cols = 4; rows = (len(names) + cols - 1) // cols
b = Image.new('RGB', (cols * 480, rows * 360), (10, 10, 10))
for i, n in enumerate(names):
    im = Image.open(f'sheet_{n}.png').convert('RGB').resize((480, 360))
    ImageDraw.Draw(im).text((8, 8), n, fill=(230, 230, 230))
    b.paste(im, ((i % cols) * 480, (i // cols) * 360))
b.save(out, quality=90)
print(out, b.size)
PY
