import sys; sys.path.insert(0,'$WORK')
from lib import *
raw=load('raw/evidence_table/pair.png'); yr=Y(raw)
J=json.load(open(R+'raw/evidence_table/pair.corners.json'))
H=H_of(J['pages'][0]['corners'])
print('left edge of document_left: raw luma at mm outside (0.5,1,2,3,5,10) by station y_mm')
for ym in np.arange(5,297,15):
    vals=[samp(yr,mm2px(H,-d,ym)) for d in (0.5,1,2,3,5,10)]
    p=mm2px(H,0,ym)
    print(f' y {ym:5.0f}mm px({p[0]:.0f},{p[1]:.0f}):',np.round(vals,1))
