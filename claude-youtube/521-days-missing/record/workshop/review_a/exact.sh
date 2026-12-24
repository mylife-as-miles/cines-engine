echo 8 > /proc/self/autogroup
F=out/preview/now/521_chapters_1_2.mp4; O=$1; shift
for spec in "$@"; do
  IFS=: read a n s <<< "$spec"
  t=$(awk -v a=$a 'BEGIN{printf "%.4f",(a-0.5)/24}'); d=$(awk -v n=$n 'BEGIN{printf "%.4f",n/24}')
  ffmpeg -v error -y -threads 2 -ss $t -t $d -i $F -an -vf "select='not(mod(n\,$s))'" -fps_mode passthrough -q:v 2 $O/ex/${a}_%02d.jpg
  echo "$spec done $(date +%T)"
done
