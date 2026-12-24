# six.sh SHOT t,t,t,t,t,t  -> out/gfx3/s_SHOT.png
cd /home/user/cines-engine/claude-youtube/521-days-missing; set -e; S=$WORK
timeout 115 $S/gfxenv/bin/python gfx3/render.py $1 --still $2 --size ${3:-960x540} --sub ${4:-3} 2>&1 | grep -v Fontc | grep -v still_ ; cd out/gfx3; rm -f q_${1}_*.png; i=0; for t in ${2//,/ }; do cp still_$1_$t.png q_${1}_$i.png; i=$((i+1)); done
ffmpeg -v error -y -i q_${1}_%d.png -vf tile=2x$(( (i+1)/2 )) -frames:v 1 s_$1.png; rm -f q_${1}_*.png still_$1_*.png
