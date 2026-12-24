#!/bin/bash
# sheet.sh out.png img...   graded 2-up sheet of ray-cast previews
S=$WORK
out=$1; shift; G="curves=r='0/0.010 0.25/0.232 0.5/0.518 0.78/0.822 1/0.995':g='0/0.014 0.25/0.236 0.5/0.505 0.78/0.795 1/0.980':b='0/0.032 0.25/0.250 0.5/0.492 0.78/0.755 1/0.945',eq=saturation=1.16"
i=0; t=()
for f in "$@"; do ffmpeg -loglevel error -y -i $f -vf "$G,scale=800:-1:flags=neighbor,format=rgb24" $S/gmr/_t$i.png; t+=($S/gmr/_t$i.png); i=$((i+1)); done
$S/gfxenv/bin/python - $out "${t[@]}" <<'P'
import sys; from PIL import Image
o,*f=sys.argv[1:]; im=[Image.open(x) for x in f]; w,h=im[0].size; c=min(2,len(im)); r=(len(im)+c-1)//c
s=Image.new("RGB",(w*c,h*r)); [s.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(im)]; s.save(o)
P
