set -e
# solid 200,100,50 at 64x64
python3 - <<'PY'
import sys
open('p.rgb','wb').write(bytes([200,100,50])*64*64)
PY
dec() { ffmpeg -v error -i "$1" -frames:v 1 -f rawvideo -pix_fmt rgb24 - | python3 -c "import sys;d=sys.stdin.buffer.read();n=len(d)//3;print([round(sum(d[i::3])/n,1) for i in range(3)])"; }
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 64x64 -i p.rgb -c:v libx264 -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 a.mp4
echo -n "current: "; dec a.mp4
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 64x64 -i p.rgb -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 b.mp4
echo -n "fixed: "; dec b.mp4
# untagged 601 (canvas-like)
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 64x64 -i p.rgb -c:v libx264 -crf 14 -pix_fmt yuv420p c.mp4
echo -n "untagged601 decoded: "; dec c.mp4
for x in c.mp4 b.mp4; do ffprobe -v error -show_entries stream=color_space,color_range,color_primaries,color_transfer -of compact $x; done
# carry untagged through re-encode with in=auto
ffmpeg -v error -y -i c.mp4 -vf scale=in_color_matrix=auto:out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 d.mp4
echo -n "untagged via in=auto -> 709: "; dec d.mp4
ffmpeg -v error -y -i c.mp4 -vf scale=in_color_matrix=bt601:out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 e.mp4
echo -n "untagged via in=bt601 -> 709: "; dec e.mp4
# a correct 709 file through in=auto -> must be untouched
ffmpeg -v error -y -i b.mp4 -vf scale=in_color_matrix=auto:out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 f.mp4
echo -n "709 via in=auto -> 709: "; dec f.mp4
# untagged via default chain format=yuv420p, tagged (current assemble path)
ffmpeg -v error -y -i c.mp4 -vf format=yuv420p -c:v libx264 -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 g.mp4
echo -n "untagged passthrough tagged 709: "; dec g.mp4
