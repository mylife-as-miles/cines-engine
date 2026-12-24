#!/bin/bash
echo -11 > /proc/self/autogroup
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
export NUMBA_NUM_THREADS=1 FOOTAGE_SRC=$S/footage/in1:$S/footage/in2
t() { echo "$1: $($S/gfxenv/bin/python tools/footage.py try $1 ${4:-20} $S/agents/look/fo/$1_m.jpg "$2" 2>&1 | tail -1)"; }
t v2-08-03 '{"grade":{"like":"autumn","ev":-0.55,"out":-0.95,"pools":[{"xy":[0.45,0.58],"r":[0.42,0.42],"soft":1.4}],"shades":[{"xy":[0.712,0.55],"r":[0.042,0.2],"soft":1.1,"ev":-2.4,"to":{"xy":[0.719,0.554]}}],"sat":0.92,"out_sat":0.7,"hues":[{"at":355,"width":30,"sat":0.7,"ev":-0.35},{"at":48,"width":40,"sat":0.95}],"curve":[[0,0],[0.12,0.04],[0.3,0.16],[0.5,0.41],[0.75,0.76],[1,0.93]],"shade":[0.94,1.0,1.1],"light":[1.06,1.0,0.88]}}'
t v2-03-02b '{"grade":{"like":"autumn","ev":-0.12,"out":-1.45,"pools":[{"xy":[0.48,0.58],"r":[0.27,0.4],"soft":1.5}],"sat":0.85,"out_sat":0.6,"curve":[[0,0],[0.12,0.035],[0.3,0.15],[0.5,0.4],[0.75,0.74],[1,0.92]],"shade":[0.92,1.0,1.14],"light":[1.02,1.0,0.94]}}'
echo READY
