#!/bin/bash
# Wake the lead session when a Codex critique request has gone unanswered for 40 minutes.
cd /home/user/cines-engine
SEEN=$WORK/req_seen.txt
touch "$SEEN"
B=origin/ccr-1ecbd2a4-3qp65v
P=claude-youtube/prize-that-became-a-prison/coordination
while true; do
  git fetch -q origin ccr-1ecbd2a4-3qp65v 2>/dev/null
  asked=$(git show $B:$P/codex.md 2>/dev/null | grep -oE "REQUEST C[0-9]+" | grep -oE "C[0-9]+" | sort -u)
  answered=$( (git show $B:$P/claude.md; git show $B:$P/lead.md) 2>/dev/null | grep -E "^### .*REPLY C[0-9]+" | grep -oE "C[0-9]+" | sort -u; cat "$SEEN.busy" 2>/dev/null)
  now=$(date +%s); due=""
  for id in $asked; do
    echo "$answered" | grep -qx "$id" && continue
    first=$(grep "^$id " "$SEEN" | awk '{print $2}')
    [ -z "$first" ] && { echo "$id $now" >> "$SEEN"; first=$now; }
    [ $((now - first)) -ge 2400 ] && due="$due $id"
  done
  [ -n "$due" ] && { echo "UNANSWERED 40 MIN:$due"; exit 0; }
  sleep 300
done
