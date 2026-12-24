"""How the lines sit in the wide camera: no render. The wall is x = -3.3, read along +y."""
import sys, math
R="/home/user/cines-engine/claude-youtube/521-days-missing/"
sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import words
W,H=1920,1080; f=28.5/36*W; az=math.radians(133.5); C=(2.40,-2.58,1.14); X0=-3.3
fw=(math.cos(az),math.sin(az)); rt=(math.sin(az),-math.cos(az))
def px(y,z,x=X0):
    d=(x-C[0],y-C[1],z-C[2]); Z=d[0]*fw[0]+d[1]*fw[1]; X=d[0]*rt[0]+d[1]*rt[1]
    return W/2+f*X/Z, H/2-f*d[2]/Z-0.034*W
def y_at(xp,x=X0):
    lo,hi=-2.5,2.4
    for _ in range(60):
        m=(lo+hi)/2
        if px(m,1.5,x)[0]<xp: lo=m
        else: hi=m
    return lo
for p in (0.03,0.04,0.05,0.06,0.39,0.40,0.41,0.42): print(f"x {p*100:.0f}% -> y {y_at(p*W):.3f}")
for t in ("NOVEMBER 1,","2026","NOVEMBER","FIRST"):
    print(t, "widths in capitals: tracking .035 %.3f, .02 %.3f, 0 %.3f, -.015 %.3f"%tuple(words.width(t,1.0,k) for k in (.035,.02,0,-.015)))
for name in words.word.GLYPHS:
    if name in "NOVEMBR1,206FIST": print(name, round(words.word.GLYPHS[name][0],3), end="; ")
print()
def report(rows, y0, ztop, tr, lead=1.42):
    z=ztop
    for i,r in enumerate(rows):
        t,s=r[0],r[1]; z = z-s if i==0 else z-(r[2] if len(r)>2 else s*lead)
        L,w=words.word.layout(t,tr)
        out=[]
        for c,x in L:
            a=words.word.GLYPHS[c][0]; ym=y0+(x+a/2)*s
            top=px(ym,z+s); bot=px(ym,z); out.append(f"{c}{bot[1]-top[1]:.0f}")
        a=px(y0,z+s); b=px(y0+w*s,z+s); c=px(y0,z); d=px(y0+w*s,z)
        print(f"  {t:12s} s {s:.3f} z {z:.2f}..{z+s:.2f} x {a[0]/W*100:.1f}..{b[0]/W*100:.1f}% top {a[1]/H*100:.1f}/{b[1]/H*100:.1f}% foot {c[1]/H*100:.1f}/{d[1]/H*100:.1f}% heights {' '.join(out)}")
if __name__=="__main__":
    for tr in (.035,0.0):
        for s in (.32,.36,.40):
            print("tracking",tr); report([("NOVEMBER 1,",s),("2026",s)],-0.90,2.42,tr)
    for tr in (.035,0.0):
        for s in (.36,.40):
            print("tracking",tr); report([("NOVEMBER",s),("FIRST",s)],-0.90,2.42,tr)
