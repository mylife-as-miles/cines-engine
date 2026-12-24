#!/bin/bash
S=$WORK
for p in "$@"; do timeout 600 $S/hairwork/g.sh ${p/:/ } 7; rm -f /home/user/BeyondEngine/Projects/521-cast/hair/test/*.blend1; done; echo ALLDONE
