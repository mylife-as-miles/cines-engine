# release.sh SHOT: puts the joined clip into out/gfx3 (in one move), marks it done
G=$(cd $(dirname $0) && pwd); R=/home/user/cines-engine/claude-youtube/521-days-missing; s=$1
test -s $G/new/$s.mp4 && test -s $G/old/$s.mp4 || { echo "missing file"; exit 1; }
cp $G/new/$s.mp4 $R/out/gfx3/.$s.new.mp4 && mv -f $R/out/gfx3/.$s.new.mp4 $R/out/gfx3/$s.mp4 && touch $R/out/gfx3/.done_$s && rm -f $G/new/$s.mp4 && ls -la $R/out/gfx3/$s.mp4 $R/out/gfx3/.done_$s && date -u +%H:%M:%S
