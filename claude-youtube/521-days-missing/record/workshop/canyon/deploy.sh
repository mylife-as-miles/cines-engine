#!/bin/bash
set -e
for f in canyon_river_geo.py canyon_river_mats.py canyon_river_set.py canyon_river.py; do
  cp $WORK/canyon/work/$f /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/.$f.tmp && mv /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/.$f.tmp /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/$f
done
echo deployed
