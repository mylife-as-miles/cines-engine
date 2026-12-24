W='$WORK/lines/work/gfx3/'
def edit(f,pairs):
    a=open(W+f).read()
    for x,y in pairs:
        assert a.count(x)==1,(f,a.count(x),x[:90]); a=a.replace(x,y)
    open(W+f,'w').write(a)
