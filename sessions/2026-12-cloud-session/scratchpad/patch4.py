import py_compile, os
p='tools/previs/previs.py'; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, (s.count(a), a[:90])
    s=s.replace(a,b)
# the hulls cast no shadow (they fill the sky: their shadow volumes cost seconds a frame in software GL)
rep('''    hull = Boxes("hullA", cen, siz, hx(P["ship"]), shadow=True).ob''','''    hull = Boxes("hullA", cen, siz, hx(P["ship"]), shadow=False).ob''')
rep('''    cty, fl, _ = dawn_world(P, pale=0.38, with_pillar=False)
    Boxes("army", army_blocks(), SOLDIER, hx(P["black"]), shadow=True)''','''    cty, fl, _ = dawn_world(P, pale=0.38, with_pillar=False)
    Boxes("army", army_blocks(), SOLDIER, hx(P["black"]), shadow=False)      # 21,600 men: no shadows here, for speed''')
tmp=p+'.new'; open(tmp,'w').write(s); py_compile.compile(tmp, doraise=True); os.replace(tmp,p); print('patched 4')
