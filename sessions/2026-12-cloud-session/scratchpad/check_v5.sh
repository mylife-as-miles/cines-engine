#!/bin/bash
# Checks for cut v5 (the ward shot removed). Run from the production folder.
set -u
S=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad
V=out/cut/crownfall_runtime_v5.mp4
echo "== probe"
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,r_frame_rate:format=duration,size -of compact "$V"
echo "== cuts (expect 120 264 359 [502 668 788 908 = G4's own] 1063 1207 [1303 = G5's own] 1447 1543 1662 1720 1761 1932; flashes near 551/575/579)"
python3 $S/tools/cuts.py "$V" | tail -30
echo "== earshot measure"
~/leonxlnx/earshot/.venv/bin/earshot measure "$V" 2>&1 | grep -v -i "warn" | head -40
echo "== frames around the new cut G5 -> his face (1446/1447), G4 -> dawn (1062/1063), subtitle, title"
mkdir -p out/cut/v5chk
for f in 1060 1061 1062 1063 1064 1443 1444 1445 1446 1447 1448 1449 1873 1874 1875 1906 1931 1932 1933 1997; do
  ffmpeg -v error -y -i "$V" -vf "select=eq(n\,$f),scale=640:-1" -frames:v 1 out/cut/v5chk/f$f.png
done
python3 - <<'EOF'
from PIL import Image, ImageDraw
import glob, os
fs=sorted(glob.glob('out/cut/v5chk/f*.png'), key=lambda p:int(os.path.basename(p)[1:-4]))
W,H=640,272; cols=5; rows=(len(fs)+cols-1)//cols
sheet=Image.new('RGB',(W*cols,(H+22)*rows),(20,20,20)); d=ImageDraw.Draw(sheet)
for i,p in enumerate(fs):
    im=Image.open(p).convert('RGB').resize((W,H)); x,y=(i%cols)*W,(i//cols)*(H+22)
    sheet.paste(im,(x,y+22)); n=int(os.path.basename(p)[1:-4]); d.text((x+6,y+4),f'frame {n}  {n/24:.2f} s',fill=(230,230,230))
sheet.save('out/cut/v5_frames.jpg',quality=88); print('out/cut/v5_frames.jpg')
EOF
