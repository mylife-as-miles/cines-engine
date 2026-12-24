# takes for the graphics' sounds, one after another, gently
cd /home/user/cines-engine/claude-youtube/521-days-missing; echo 8 > /proc/self/autogroup 2>/dev/null
CLI=/home/user/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli; M=/home/user/0xshug0/audio.cpp/models/Stable-Audio-3-Small-SFX-GGUF; O=out/audio/foley_try
one() { f=$O/$1_$2.wav; [ -s $f ] && return; t=$(date +%s); $CLI --task gen --family stable_audio --model $M --backend cpu --threads 2 --duration-seconds $3 --seed $2 --num-inference-steps 8 --guidance-scale 1.0 --text "$4" --out $O/.part.wav >/dev/null 2>$O/.err && mv $O/.part.wav $f && echo "$1 $2 ok $(( $(date +%s)-t )) s" || echo "$1 $2 FAILED $(tail -c 200 $O/.err)"; }
for s in 1 2; do
one paperturn 910$s 4 "one large sheet of heavy paper turned over once on a wooden table, a single slow page turn, close microphone, dry"
one paperpass 920$s 4 "a big sheet of thick paper swept once past the microphone, one soft paper flap, close, dry"
one papersettle 930$s 4 "a sheet of heavy paper laid flat on a table and smoothed by a hand, soft paper rustle, close, dry"
one pencil 940$s 4 "a soft pencil drawing one long line on thick paper, a single quiet scratch, close microphone, dry"
one under 950$s 8 "deep under the surface of a river, muffled low rumble of moving water, a few slow bubbles rising close to the ears"
one tile 960$s 3 "one glazed ceramic tile laid down gently on a wooden board, one soft clack, close, dry"
one thread 970$s 3 "a thin cotton thread pulled tight and snapped once, a tiny soft pluck, close, dry"
one snow 980$s 4 "dry autumn leaves brushed softly by a light breeze, close, quiet"
done; echo END
