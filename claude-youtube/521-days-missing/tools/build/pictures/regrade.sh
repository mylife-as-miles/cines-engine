#!/bin/bash
# Crops and grades made on finished clips after review; the edit reads these copies. Run after tools/footage.py, the photo clips
# and tools/house_photos.py, from anywhere: bash tools/build/pictures/regrade.sh
source "$(dirname "$0")/../env.sh"; set -e; mkdir -p out/footage/r out/photos/r
E="-c:v libx264 -profile:v high -crf 12 -preset veryfast -aq-mode 3 -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart"
ff() { ffmpeg -nostdin -v error -y "$@"; }
Z='scale=1920:1080:flags=lanczos'
ff -i out/footage/v2-01-02c.mp4 -vf "crop=iw/1.13:ih/1.13:0:(ih-oh)*0.5,$Z" $E out/footage/r/v2-01-02c.mp4
ff -i out/footage/v2-06-06b.mp4 -vf "crop=iw/1.13:ih/1.13:0:(ih-oh)*0.5,$Z" $E out/footage/r/v2-06-06b.mp4
ff -ss 0.375 -i out/footage/v2-05-08k.mp4 -vf "crop=iw/1.46:ih/1.46:iw*0.0:ih*0.10,$Z" $E out/footage/r/v2-05-08.mp4
ff -i out/footage/v2-08-09d.mp4 -vf "gblur=sigma=1.3" $E out/footage/r/v2-08-09d.mp4
ff -ss 0.5 -i out/screens/v2-05-09g.mp4 -vf "eq=saturation=0.74:brightness=-0.015" $E out/screens/v2-05-09r.mp4
ff -i out/photos/v2-07-05p.mp4 -vf "eq=saturation=0.74:gamma=0.90:brightness=-0.02" $E out/photos/r/v2-07-05p.mp4
ff -i out/photos/v2-08-06p.mp4 -vf "eq=saturation=0.80:gamma=0.86:brightness=-0.03" $E out/photos/r/v2-08-06p.mp4
ff -i out/stages/desert_road/night_away_drive.mp4 -vf "trim=end_frame=30,setpts=2.2*(PTS-STARTPTS),minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,format=yuv420p" $E out/stages/desert_road/night_away_slow.mp4
