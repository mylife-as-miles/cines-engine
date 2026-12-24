exec(open("$WORK/callroom/fit.py").read().split('if __name__')[0])
G=words.word.GLYPHS
def rep(rows,y0,ztop,tr,q,lead,off,space=None):
    """off: how far the front face stands off the wall (m). q: narrower than the master."""
    if space is not None: words.word.SPACE=space
    z=ztop; lo=1e9; X=[];Y=[]
    for i,(t,s) in enumerate(rows):
        z=z-s if i==0 else z-s*lead
        L,w=words.word.layout(t,tr); hs=[]
        for c,x in L:
            if c==",": continue
            ym=y0+(x+G[c][0]/2)*s*q; a=px(ym,z+s,X0+off); b=px(ym,z,X0+off); hs.append((c,b[1]-a[1]))
        for yy in (y0,y0+w*s*q):
            for zz in (z,z+s):
                p=px(yy,zz,X0+off); X.append(p[0]);Y.append(p[1])
        print(f"   {t:11s} s {s:.3f} wall y {y0:.2f}..{y0+w*s*q:.2f} z {z:.2f}..{z+s:.2f}  "+" ".join(f"{c}{h:.0f}" for c,h in hs), " x %.1f..%.1f%%"%(px(y0,z,X0+off)[0]/19.2,px(y0+w*s*q,z,X0+off)[0]/19.2)); lo=min(lo,min(h for c,h in hs))
    print("   box x %.1f..%.1f%%  y %.1f..%.1f%%  smallest %.0f px"%(min(X)/19.2,max(X)/19.2,min(Y)/10.8,max(Y)/10.8,lo))
for q,s,tr in ((1.0,.345,0.0),(.92,.38,0.0),(.88,.413,-.01),(.86,.425,-.01)):
    print("narrower",q,"tracking",tr)
    rep([("NOVEMBER 1,",s),("2026",s)],-0.97,2.47,tr,q,1.36,.28*s,.20)
    rep([("NOVEMBER",s),("FIRST",s)],-0.97,2.47,tr,q,1.36,.28*s,.20)
