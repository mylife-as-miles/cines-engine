exec(open("m.py").read())
g = load("graded","wide"); r = load("raw","wide")
print(g.shape, r.shape)
L = luma(g)
print("graded luma<=6 %", (L<=6.5).mean()*100, (L<=6).mean()*100, "max chan<=6", (g.max(-1)<=6).mean()*100, "mean chan<=6",(g.mean(-1)<=6).mean()*100)
H,W = L.shape
Lr = luma(r)
for nm,a in (("raw",Lr),("graded",L)):
    # bottom corner eighths: bottom-left 1/8 w x 1/8 h?
    h8,w8 = H//8, W//8
    print(nm, "BL", a[H-h8:, :w8].mean().round(1), "BR", a[H-h8:, W-w8:].mean().round(1))
    h4,w4=H//4,W//4
    print(nm, "BL quarter", a[H-h4:, :w4].mean().round(1), "BR quarter", a[H-h4:, W-w4:].mean().round(1))
