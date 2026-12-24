cd /home/user/cines-engine/claude-youtube/521-days-missing
exec env LAYERS_DIR=$WORK/callroom/layF $WORK/bpyenv/bin/python -I scenes/shoot.py -- call_room listen,over,speaker,speaker_unlit out/stages/call_room/final.png --res 1920x1080 --spp 96
