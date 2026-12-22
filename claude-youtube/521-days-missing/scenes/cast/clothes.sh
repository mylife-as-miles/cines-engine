#!/bin/sh
# Cut, sew, drape, finish and assemble one cast member in one film pose, from the editor's A-pose export to the .blend:
#
#   BPY=/path/to/blender-python sh clothes.sh <character> <pose>
#
# BPY is a Python with Blender (bpy) in it. The solver runs in the editor's own cloth environment. Needs
# $CAST_OUT/editor/<character>-a.glb (clothes_editor.cjs). Everything it writes stays in $CAST_OUT, outside Git.
set -e
cd "$(dirname "$0")"
cid=$1 pose=$2
: "${BPY:?set BPY to a Python that has bpy}"
BE=${CLOTH_BAKE:-/home/user/BeyondEngine/Runtimes/cloth-bake}
solve() { env PYTHONPATH="$BE/source:$BE/metal/src" nice -n 15 "$BE/venv/bin/python" -B "$@"; }
nice -n 12 "$BPY" -I cloth_body.py -- "$cid" "$pose"
case $cid in
  teen) nice -n 12 "$BPY" -I editor_clothes.py -- "$cid" "$pose"      # the editor's hoodie, jeans and boots
        solve carry_editor.py "$cid" "$pose" ;;
  deputy|mother) nice -n 12 "$BPY" -I editor_clothes.py -- "$cid" "$pose"      # the editor's boots
        solve make_clothes.py "$cid" "$pose" ;;
  *) solve make_clothes.py "$cid" "$pose" ;;
esac
solve finish.py "$cid" "$pose"
nice -n 12 "$BPY" -I assemble.py -- "$cid" "$pose"
