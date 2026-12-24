#!/bin/bash
# usage: rd.sh name url [pattern]
D=$WORK/pages
n="$1"; u="$2"; p="${3:-hunt|dawn|gene|tim }"
curl -s -m 90 "https://r.jina.ai/$u" -o "$D/$n.md"
echo "######## $n ($(wc -c < "$D/$n.md") bytes) $u"
grep -m1 "^Title:" "$D/$n.md"; grep -m1 -E "^Published Time:" "$D/$n.md"; grep -m1 -E "^Warning:" "$D/$n.md"
grep -v -E "^\s*$|^\*   \[|^!\[|^\[!\[" "$D/$n.md" | grep -i -E "$p" | cut -c1-600 | head -${4:-25}
