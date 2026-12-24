# hair.sh STAGE CAM...   the hair layer of finished pictures, one after another, each only when 5 GB are free
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; echo -10 > /proc/self/autogroup; st=$1; shift
for c in "$@"; do while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 5000 ]; do sleep 5; done
  timeout 900 $S/bpyenv/bin/python -I scenes/hair_layer.py -- $st $c 2>&1 | grep "^HAIR\|Error" ; done; echo HAIR END
