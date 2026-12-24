exec(open("m.py").read())
r = load("raw","wide"); g=load("graded","wide")
H,W=720,1280
for nm,f in (("mean", lambda a:a.mean(-1)),("luma",luma),("601",lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])):
    for k,a in (("raw",r),("graded",g)):
        A=f(a)
        print(nm,k,"BL",A[630:,:160].mean().round(2),"BR",A[630:,1120:].mean().round(2))
# right wall: where? try right edge region
L=luma(g)
for (x0,x1,y0,y1) in ((1180,1280,0,300),(1100,1280,0,280),(1140,1280,40,260),(1150,1280,0,720)):
    print("right", (x0,x1,y0,y1), stats(g,x0,x1,y0,y1))
