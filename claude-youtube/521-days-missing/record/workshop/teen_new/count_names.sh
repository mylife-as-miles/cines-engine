cd /home/user/cines-engine; S=$WORK
mapfile -t F < <(grep -v '\.\(png\|jpg\|jpeg\|mp4\|m4a\|wav\|mp3\|ttf\|otf\|npz\|glb\|blend\|gif\|webp\)$' $S/teen_new/all_files.txt)
nice -n 5 python3 -I $S/agents/facts/private_words.py "${F[@]}" > $S/teen_new/private_all.txt 2>&1
echo DONE > $S/teen_new/private_all.done
