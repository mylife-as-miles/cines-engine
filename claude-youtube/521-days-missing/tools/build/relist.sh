#!/bin/bash
# The edit list again: shot plan + overrides -> cut -> times -> the real voices' captions -> times.
# GFXPY=<gfx python> bash tools/build/relist.sh
source "$(dirname "$0")/env.sh"; set -o pipefail
"$GFXPY" tools/make_cut.py --plan design/shotplan_v2.json --overrides design/edit/overrides_v2.json --out design/edit/cut_v2.json --slates | tail -4 || exit 1
"$GFXPY" tools/assemble.py time --cut design/edit/cut_v2.json | tail -4 || exit 1
"$GFXPY" tools/voice_cards.py --apply design/edit/cut_v2.json | tail -3 || exit 1
"$GFXPY" tools/assemble.py time --cut design/edit/cut_v2.json | tail -4
