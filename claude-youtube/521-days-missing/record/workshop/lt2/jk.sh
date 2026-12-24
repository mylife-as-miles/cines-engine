. $WORK/lt2/env.sh
cd $ROOT; (time timeout 1500 nice -n 10 $BPY -I $S/jk.py $S) 2>&1 | grep -v "^Info\|EGL" | tail; python3 -c "
from PIL import Image
S='$S/'
a=[Image.open(S+f'jk{i}.png').convert('RGB') for i in range(4)]
o=Image.new('RGB',(1040,700));o.paste(a[0],(0,0));o.paste(a[1],(480,0));o.paste(a[2].resize((520,278)),(0,410));o.paste(a[3].resize((520,278)),(520,410));o.save(S+'jk.png')"
