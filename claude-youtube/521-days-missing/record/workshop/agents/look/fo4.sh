#!/bin/bash
echo -11 > /proc/self/autogroup
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
export NUMBA_NUM_THREADS=1 FOOTAGE_SRC=$S/footage/in1:$S/footage/in2
t() { echo "$1: $($S/gfxenv/bin/python tools/footage.py try $1 ${4:-20} $S/agents/look/fo/$1_k.jpg "$2" 2>&1 | tail -1)"; }
t v2-08-03 '{"grade":{"like":"autumn","ev":-0.65,"out":-0.95,"pools":[{"xy":[0.45,0.58],"r":[0.42,0.42],"soft":1.4}],"shades":[{"xy":[0.701,0.507],"r":[0.034,0.065],"soft":1.3,"ev":-3.0,"to":{"xy":[0.708,0.511]}},{"xy":[0.712,0.57],"r":[0.042,0.2],"soft":1.1,"ev":-2.0,"to":{"xy":[0.719,0.574]}}],"sat":0.92,"out_sat":0.7,"hues":[{"at":355,"width":30,"sat":0.7,"ev":-0.35},{"at":48,"width":40,"sat":0.95}],"curve":[[0,0],[0.12,0.04],[0.3,0.16],[0.5,0.41],[0.75,0.76],[1,0.93]],"shade":[0.94,1.0,1.1],"light":[1.06,1.0,0.88]}}'
t v2-02-11b '{"grade":{"like":"tree","ev":-0.6,"out":-0.9,"pools":[{"xy":[0.62,0.45],"r":[0.42,0.62],"soft":1.4}],"shades":[{"xy":[0.1,0.75],"r":[0.24,0.5],"soft":1.3,"ev":-1.4}],"curve":[[0,0],[0.12,0.045],[0.3,0.16],[0.5,0.36],[0.75,0.62],[1,0.8]],"shade":[0.9,1.0,1.14],"light":[0.95,0.98,1.06]}}'
echo READY
