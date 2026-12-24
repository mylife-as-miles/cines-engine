from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
f=TTFont("gfx/fonts/archivo/Archivo[wdth,wght].ttf")
print({a.axisTag:(a.minValue,a.defaultValue,a.maxValue) for a in f["fvar"].axes})
f=instantiateVariableFont(f,{"wdth":84,"wght":800})
upm=f["head"].unitsPerEm; cap=f["OS/2"].sCapHeight; print(upm,cap)
gs=f.getGlyphSet(); cm=f.getBestCmap(); hm=f["hmtx"]
# removed overlaps?
out={}
for ch in "ABCEGHILNORST,026":
    p=DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(p)
    cs=[];cur=None
    for op,a in p.value:
        if op=="moveTo": cur=[a[0]]; 
        elif op=="lineTo": cur.append(a[0])
        elif op=="qCurveTo":
            assert a[-1] is not None
            p0=cur[-1]
            for c,e in decomposeQuadraticSegment(a):
                n=7
                for i in range(1,n+1):
                    t=i/n; cur.append(tuple((1-t)**2*p0[k]+2*t*(1-t)*c[k]+t*t*e[k] for k in (0,1)))
                p0=e
        elif op in("closePath","endPath"):
            pts=[]
            for q in cur:
                q=(round(q[0]/cap,4),round(q[1]/cap,4))
                if not pts or q!=pts[-1]: pts.append(q)
            if pts[0]==pts[-1]: pts.pop()
            cs.append(pts)
        else: raise SystemExit(op)
    out[ch]=(round(hm[cm[ord(ch)]][0]/cap,4),cs)
    print(ch,out[ch][0],[len(c) for c in cs])
print("space",hm["space"][0]/cap)
for w in ("ONTARIO, OREGON","THE ARTICLES","OCTOBER 2026"):
    print(w,sum(out[c][0] if c!=" " else hm["space"][0]/cap for c in w))
# kerning from GPOS
import json
json.dump(dict(space=round(hm["space"][0]/cap,4),g=out),open("$WORK/ext/outl.json","w"))
def kern(l,r):
    L,R=cm[ord(l)],cm[ord(r)]; t=f["GPOS"].table; v=0
    for lk in t.LookupList.Lookup:
        for st in lk.SubTable:
            if hasattr(st,"ExtSubTable"): st=st.ExtSubTable
            if st.LookupType!=2 or L not in st.Coverage.glyphs: continue
            if st.Format==1:
                for pv in st.PairSet[st.Coverage.glyphs.index(L)].PairValueRecord:
                    if pv.SecondGlyph==R: return (pv.Value1.XAdvance or 0)/cap
            else:
                c1=st.ClassDef1.classDefs.get(L,0); c2=st.ClassDef2.classDefs.get(R,0)
                va=st.Class1Record[c1].Class2Record[c2].Value1; 
                if va and getattr(va,"XAdvance",0): return va.XAdvance/cap
    return v
for w in ("ONTARIO,","OREGON","THE","ARTICLES","OCTOBER","2026"): print(w,[round(kern(a,b),3) for a,b in zip(w,w[1:])])
