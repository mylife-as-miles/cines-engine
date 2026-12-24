cd /home/user/cines-engine/claude-youtube/521-days-missing
exec env LAYERS_DIR=$WORK/callroom/layF LAYERS_FOR=wide,listen $WORK/bpyenv/bin/python -I scenes/shoot.py -- call_room wide,listen,over,speaker,speaker_unlit out/stages/call_room/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080
