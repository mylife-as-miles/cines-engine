#!/bin/bash
# before | after, editor then stone, one row a shot
S=$WORK; R=$S/hairwork/r; C=$S/beyond/cast_sheet
sheet(){ c=$1; p=$2; shift 2; rows=(); for s in "$@"; do t=(); for l in editor stone; do for o in -old ""; do f=$R/$c-$p-$l-$s$o.png; w=after; [ -n "$o" ] && w=before
 if [ -f $f ]; then t+=( \( $f -resize 600x600 -gravity NorthWest -fill white -undercolor '#00000080' -pointsize 22 -annotate +12+10 " $c  $p  $s  $l  $w " \) ); else t+=( \( -size 600x600 xc:'#222' -fill '#888' -gravity Center -pointsize 20 -annotate 0 "$s $l $w: not rendered" \) ); fi; done; done
 convert "${t[@]}" +append $WORK/hairwork/row-$s.png; rows+=( $S/hairwork/row-$s.png ); done; convert "${rows[@]}" -append $C/hair-$c-$p.png; rm "${rows[@]}"; echo $C/hair-$c-$p.png; }
sheet "$@"
